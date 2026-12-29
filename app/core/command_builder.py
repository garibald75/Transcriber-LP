from __future__ import annotations

import platform
import sys
from pathlib import Path


METAL_AVAILABLE = sys.platform == "darwin" and platform.machine().lower() in {"arm64", "aarch64"}


def build_ffmpeg_command(input_file: Path, wav_path: Path, executable: Path | str = "ffmpeg") -> list[str]:
    return [
        str(executable),
        "-hide_banner",
        "-y",
        "-i",
        str(input_file),
        "-vn",
        "-ar",
        "16000",
        "-ac",
        "1",
        "-c:a",
        "pcm_s16le",
        str(wav_path),
    ]


# whisper-cli's own built-in defaults for the decoder-fallback thresholds
# (shown by `whisper-cli --help`); used as the advanced-settings defaults so
# leaving them untouched reproduces whisper-cli's normal behavior exactly.
DEFAULT_ENTROPY_THRESHOLD = 2.40
DEFAULT_LOGPROB_THRESHOLD = -1.00
DEFAULT_NO_SPEECH_THRESHOLD = 0.60


def build_whisper_command(
    model_file: Path,
    wav_path: Path,
    out_base: Path,
    output_format: str,
    source_language: str | None,
    target_language: str | None,
    save_timestamps: bool = False,
    executable: Path | str = "whisper-cli",
    disable_context: bool = True,
    entropy_threshold: float = DEFAULT_ENTROPY_THRESHOLD,
    logprob_threshold: float = DEFAULT_LOGPROB_THRESHOLD,
    no_speech_threshold: float = DEFAULT_NO_SPEECH_THRESHOLD,
    use_gpu: bool = False,
) -> list[str]:
    fmt_flag = {
        "txt": ["-otxt"],
        "srt": ["-osrt"],
        "vtt": ["-ovtt"],
    }.get(output_format, ["-otxt"])

    source_language = str(source_language or "auto").strip().lower()
    target_language = str(target_language or "as_source").strip().lower()
    task = "translate" if target_language in ("english", "en") else "transcribe"

    command = [
        str(executable),
        "-m",
        str(model_file),
        "-f",
        str(wav_path),
        "-of",
        str(out_base),
        "--print-progress",
        *([] if use_gpu else ["--no-gpu"]),
        # -mc 0: do not condition each segment's decoding on the previous
        # segment's transcribed text. Without this, a degenerate/repeated
        # segment (e.g. from noise or silence) gets fed back in as context for
        # the next one, reinforcing itself into a repetition loop that can run
        # for the rest of the file instead of recovering. -mc -1 restores
        # whisper-cli's own default (full context), for advanced users who
        # want maximum cross-segment continuity and accept the loop risk.
        "-mc",
        "0" if disable_context else "-1",
        "-et",
        str(entropy_threshold),
        "-lpt",
        str(logprob_threshold),
        "-nth",
        str(no_speech_threshold),
        *fmt_flag,
    ]

    if source_language:
        command.extend(["-l", source_language])

    if task == "translate":
        command.append("-tr")

    if save_timestamps:
        command.append("-ocsv")

    return command
