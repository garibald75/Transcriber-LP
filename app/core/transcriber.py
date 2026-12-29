from __future__ import annotations

import csv
import os
import shutil
import signal
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .command_builder import (
    DEFAULT_ENTROPY_THRESHOLD,
    DEFAULT_LOGPROB_THRESHOLD,
    DEFAULT_NO_SPEECH_THRESHOLD,
    METAL_AVAILABLE,
    build_ffmpeg_command,
    build_whisper_command,
)
from .engine_manager import whisper_cli_path
from .progress import DecodeProgress, FileProgress, SEGMENT_LINE, audio_duration
from .paths import bundled_bin, outputs_dir, temp_dir
from app.i18n import _

# A run of this many (or more) consecutive segments with the same normalized
# text is treated as a probable repetition loop rather than coincidental
# short/legitimate repeats ("Sì. Sì. Sì."). Validated against a real ~84min
# recording with a known-bad run (many minutes of one repeated phrase): this
# threshold caught it, and produced zero false positives on the same
# recording's clean segments elsewhere.
REPETITION_THRESHOLD = 3

@dataclass
class TranscriptionOptions:
    input_file: Path
    model_file: Path
    language: str
    output_format: str
    task: str = "transcribe"
    target_language: str = "as_source"
    save_timestamps: bool = False
    output_name: str | None = None
    output_dir: str | None = None
    disable_context: bool = True
    entropy_threshold: float = DEFAULT_ENTROPY_THRESHOLD
    logprob_threshold: float = DEFAULT_LOGPROB_THRESHOLD
    no_speech_threshold: float = DEFAULT_NO_SPEECH_THRESHOLD
    use_gpu: bool = METAL_AVAILABLE


class EngineExitError(RuntimeError):
    pass


class TranscriptionCancelled(RuntimeError):
    pass


class Transcriber:
    def __init__(self) -> None:
        self.ffmpeg_path = self._ensure_executable(bundled_bin("ffmpeg"))
        # Prefer a downloaded/updated engine if installed, else the bundled one.
        self.whisper_path = self._ensure_executable(whisper_cli_path())
        self._current_process: subprocess.Popen | None = None
        self._cancel_requested = False
        # Set by transcribe() after each run, so callers can check it right
        # after the call without changing transcribe()'s return type.
        self.last_loop_warnings: list[str] = []

    @staticmethod
    def _ensure_executable(path: Path) -> Path:
        if not path.exists():
            raise FileNotFoundError(_("Missing bundled binary: {path}").format(path=path))
        mode = path.stat().st_mode
        path.chmod(mode | 0o111)
        return path

    def cancel(self, log_cb=None) -> None:
        self._cancel_requested = True
        proc = self._current_process
        if proc and proc.poll() is None:
            self._terminate_process_group(proc, log_cb, "current")

    def transcribe(self, options: TranscriptionOptions, log_cb=None, progress_cb=None) -> Path:
        if self._cancel_requested:
            raise TranscriptionCancelled()
        input_file = Path(options.input_file)
        self._validate_file(input_file, _("Input file"))
        self._validate_file(Path(options.model_file), _("Model file"))

        out_dir = Path(options.output_dir) if options.output_dir else outputs_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = options.output_name or input_file.stem
        with tempfile.TemporaryDirectory(dir=temp_dir()) as work:
            base = Path(work) / "result"
            self._decode(options, Path(work) / "audio.wav", base, log_cb, progress_cb)
            if self._cancel_requested:
                raise TranscriptionCancelled()
            extensions = [options.output_format]
            if options.save_timestamps:
                extensions.append("csv")
            output_file = self._publish(base, out_dir / stem, extensions)
        if options.save_timestamps:
            if options.output_format == "txt":
                self._log(log_cb, _("Timestamped text saved: {path}").format(path=output_file))
            self._log(log_cb, _("Timestamp sidecar saved: {path}").format(path=output_file.with_suffix(".csv")))
        self._log(log_cb, f"=== TRANSCRIBER END OK === {output_file}")
        return output_file

    def _decode(self, options: TranscriptionOptions, wav_path: Path, out_base: Path, log_cb, progress_cb=None) -> None:
        input_file = Path(options.input_file)
        self._log(log_cb, "=== TRANSCRIBER START ===")
        self._log_debug(log_cb, input_file, options, wav_path, out_base.parent, out_base)

        if progress_cb:
            progress_cb(FileProgress("convert"))
        self._run(
            "FFMPEG",
            build_ffmpeg_command(input_file, wav_path, executable=self.ffmpeg_path),
            log_cb,
            env=os.environ.copy(),
        )

        try:
            whisper_lines = self._recognize(options, wav_path, out_base, options.use_gpu, log_cb, progress_cb)
        except EngineExitError:
            if not options.use_gpu or self._cancel_requested:
                raise
            self._log(log_cb, _("Metal attempt failed. Retrying on CPU."))
            for ext in (options.output_format, "csv"):
                self._output_file(out_base, ext).unlink(missing_ok=True)
            whisper_lines = self._recognize(options, wav_path, out_base, False, log_cb, progress_cb)

        output_file = self._output_file(out_base, options.output_format)
        self._verify_output_file(output_file)
        if options.save_timestamps:
            timestamp_file = self._output_file(out_base, "csv")
            self._verify_output_file(timestamp_file)
            if options.output_format == "txt":
                self._write_timestamped_text_file(timestamp_file, output_file)

        loop_warnings = self.detect_repetition_loops(whisper_lines)
        self.last_loop_warnings = loop_warnings
        if loop_warnings:
            self._log(log_cb, "=== POSSIBLE TRANSCRIPTION LOOPS DETECTED ===")
            for warning in loop_warnings:
                self._log(log_cb, f"⚠ {warning}")
            if options.output_format == "txt":
                # srt/vtt have a strict cue-block structure; appending free
                # text there could break downstream parsers, so only the txt
                # output gets the warning inline. srt/vtt users still see it
                # in the log above.
                self._append_loop_warnings(output_file, loop_warnings)

    def _recognize(
        self, options: TranscriptionOptions, wav_path: Path, out_base: Path,
        use_gpu: bool, log_cb, progress_cb,
    ) -> list[str]:
        whisper_cmd = build_whisper_command(
            Path(options.model_file),
            wav_path,
            out_base,
            options.output_format,
            options.language,
            options.target_language,
            save_timestamps=options.save_timestamps,
            executable=self.whisper_path,
            use_gpu=use_gpu,
            disable_context=options.disable_context,
            entropy_threshold=options.entropy_threshold,
            logprob_threshold=options.logprob_threshold,
            no_speech_threshold=options.no_speech_threshold,
        )

        env = self._build_environment(self.whisper_path.parent)
        observer = None
        if progress_cb:
            progress_cb(FileProgress("load" if use_gpu else "load_cpu"))
            observer = DecodeProgress(audio_duration(wav_path), progress_cb).observe
        return self._run("WHISPER", whisper_cmd, log_cb, env=env, on_line=observer)

    @classmethod
    def _publish(cls, base: Path, destination: Path, extensions: list[str]) -> Path:
        attempt = 0
        while True:
            candidate = destination if not attempt else Path(f"{destination}_{attempt:02d}")
            created = []
            try:
                for extension in extensions:
                    target = cls._output_file(candidate, extension)
                    with cls._output_file(base, extension).open("rb") as source, target.open("xb") as output:
                        created.append(target)
                        shutil.copyfileobj(source, output)
                return created[0]
            except OSError as exc:
                for path in created:
                    path.unlink(missing_ok=True)
                if not isinstance(exc, FileExistsError):
                    raise
                attempt += 1

    @staticmethod
    def detect_repetition_loops(lines: list[str]) -> list[str]:
        """Scan whisper-cli's streamed segment lines for runs of consecutive,
        near-identical segments -- the signature of a decoder stuck repeating
        itself instead of transcribing real speech (see REPETITION_THRESHOLD).
        Returns one human-readable warning per run found, empty if none.
        """
        segments: list[tuple[str, str, str]] = []
        for line in lines:
            match = SEGMENT_LINE.match(line.strip())
            if match:
                start, end, text = match.groups()
                segments.append((start, end, text.strip().lower()))

        warnings: list[str] = []
        run_start = 0
        for i in range(1, len(segments) + 1):
            same = (
                i < len(segments)
                and segments[i][2] == segments[run_start][2]
                and segments[run_start][2]
            )
            if not same:
                run_len = i - run_start
                if run_len >= REPETITION_THRESHOLD:
                    t0 = segments[run_start][0]
                    t1 = segments[i - 1][1]
                    sample = segments[run_start][2]
                    if len(sample) > 70:
                        sample = sample[:70] + "..."
                    warnings.append(
                        _('segment repeated {count}x from {start} to {end}: "{sample}"').format(
                            count=run_len, start=t0, end=t1, sample=sample
                        )
                    )
                run_start = i
        return warnings

    @staticmethod
    def _append_loop_warnings(output_file: Path, warnings: list[str]) -> None:
        try:
            existing = output_file.read_text(encoding="utf-8")
        except OSError:
            return
        block = ["", "", "---"]
        block.extend(
            _(
                "⚠ Transcriber-LP: possible transcription loop(s) detected. The decoder may\n"
                "have repeated itself instead of transcribing real speech in these ranges --\n"
                "please double-check them against the source audio:"
            ).splitlines()
        )
        block.extend(f"  - {warning}" for warning in warnings)
        block.append("---")
        output_file.write_text(existing + "\n".join(block) + "\n", encoding="utf-8")

    def _validate_file(self, path: Path, label: str) -> None:
        if not path.exists():
            raise FileNotFoundError(_("{label} not found: {path}").format(label=label, path=path))

    @staticmethod
    def _build_environment(lib_dir: Path | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("WHISPER_NO_METAL", None)
        # Ensure a downloaded engine finds its sibling dylibs even if its rpath
        # differs from the bundled layout.
        if lib_dir is not None:
            existing = env.get("DYLD_FALLBACK_LIBRARY_PATH", "")
            env["DYLD_FALLBACK_LIBRARY_PATH"] = (
                f"{lib_dir}:{existing}" if existing else str(lib_dir)
            )
        return env

    @staticmethod
    def _verify_output_file(output_file: Path) -> None:
        if not output_file.exists():
            raise FileNotFoundError(_("Expected output not found: {path}").format(path=output_file))

    @staticmethod
    def _output_file(out_base: Path, extension: str) -> Path:
        return Path(f"{out_base}.{extension.lstrip('.')}")

    @classmethod
    def _write_timestamped_text_file(cls, timestamp_file: Path, output_file: Path) -> None:
        output_file.write_text(
            "\n".join(cls._timestamped_text_lines(timestamp_file)) + "\n",
            encoding="utf-8",
        )

    @classmethod
    def _timestamped_text_lines(cls, timestamp_file: Path) -> list[str]:
        with timestamp_file.open(newline="", encoding="utf-8") as handle:
            rows = csv.DictReader(handle)
            return [
                f"[{cls._format_timestamp_ms(row['start'])} - {cls._format_timestamp_ms(row['end'])}] "
                f"{row['text'].strip()}"
                for row in rows
                if row.get("start") and row.get("end") and row.get("text")
            ]

    @staticmethod
    def _format_timestamp_ms(value: str | int) -> str:
        total_ms = int(value)
        hours, remainder = divmod(total_ms, 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        seconds, milliseconds = divmod(remainder, 1_000)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"

    @staticmethod
    def _log(log_cb, message: str) -> None:
        if log_cb:
            log_cb(message)

    def _log_debug(
        self,
        log_cb,
        input_file: Path,
        options: TranscriptionOptions,
        wav_path: Path,
        out_dir: Path,
        out_base: Path,
    ) -> None:
        self._log(log_cb, f"CWD: {Path.cwd()}")
        self._log(log_cb, f"Input exists: {input_file.exists()} -> {input_file}")
        self._log(log_cb, f"Model exists: {Path(options.model_file).exists()} -> {options.model_file}")
        self._log(log_cb, f"ffmpeg: {self.ffmpeg_path}")
        self._log(log_cb, f"whisper-cli: {self.whisper_path}")
        self._log(log_cb, f"temp dir: {temp_dir()}")
        self._log(log_cb, f"outputs dir: {out_dir}")
        self._log(log_cb, f"wav path: {wav_path}")
        self._log(log_cb, f"out base: {out_base}")

    def _run(self, label: str, cmd: list[str], log_cb=None, env=None, on_line=None) -> list[str]:
        if self._cancel_requested:
            raise TranscriptionCancelled()

        self._log(log_cb, f"=== {label} COMMAND ===")
        self._log(log_cb, " ".join(cmd))

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env,
            start_new_session=os.name != "nt",
        )
        self._current_process = process

        output_lines: list[str] = []

        try:
            if self._cancel_requested:
                raise TranscriptionCancelled()
            if process.stdout is not None:
                for line in process.stdout:
                    line = line.rstrip()
                    if on_line:
                        on_line(line)
                    output_lines.append(line)
                    self._log(log_cb, f"[{label}] {line}")
                    if self._cancel_requested:
                        raise TranscriptionCancelled()

            rc = process.wait()
            self._log(log_cb, f"=== {label} EXIT CODE === {rc}")

            if self._cancel_requested:
                raise TranscriptionCancelled()

            if rc != 0:
                raise EngineExitError(
                    _("{label} failed with exit code {code}").format(label=label, code=rc) + "\n"
                    f"CMD: {' '.join(cmd)}\n"
                    f"OUTPUT:\n" + "\n".join(output_lines[-300:])
                )
        finally:
            try:
                if process.poll() is None:
                    self._terminate_process_group(process, None, label)
            finally:
                self._current_process = None
                if process.stdout is not None:
                    process.stdout.close()

        return output_lines

    def _terminate_process_group(self, process: subprocess.Popen, log_cb, label: str) -> None:
        try:
            self._log(log_cb, _("Stopping {label} process...").format(label=label))
            if os.name != "nt":
                os.killpg(process.pid, signal.SIGTERM)
            else:
                process.terminate()
        except Exception as exc:
            self._log(log_cb, _("Graceful stop failed: {error}").format(error=exc))
        try:
            process.wait(timeout=3)
        except Exception:
            try:
                self._log(log_cb, _("Force killing {label} process...").format(label=label))
                if os.name != "nt":
                    os.killpg(process.pid, signal.SIGKILL)
                else:
                    process.kill()
                process.wait()
            except Exception as exc:
                self._log(log_cb, _("Force kill failed: {error}").format(error=exc))
