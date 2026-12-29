import sys
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from unittest.mock import patch

from app.core.transcriber import EngineExitError, Transcriber, TranscriptionCancelled, TranscriptionOptions
from app.i18n import current_language, set_language


_previous_language = None


def setUpModule():
    # Error and warning texts are asserted in English: pin the UI language.
    global _previous_language
    _previous_language = current_language()
    set_language("en")


def tearDownModule():
    set_language(_previous_language)


class TranscriberOutputPathTests(unittest.TestCase):
    def test_output_file_appends_extension_to_dotted_stem(self):
        out_base = Path("/tmp/Roberto.Benigni.Pietro-Un.Uomo.Nel.Vento.2025.WEB-DL.1080p.ITA.H264")

        self.assertEqual(
            Transcriber._output_file(out_base, "txt"),
            Path("/tmp/Roberto.Benigni.Pietro-Un.Uomo.Nel.Vento.2025.WEB-DL.1080p.ITA.H264.txt"),
        )

    def test_timestamp_file_appends_csv_to_dotted_stem(self):
        out_base = Path("/tmp/movie.1080p.ITA.H264")

        self.assertEqual(
            Transcriber._output_file(out_base, ".csv"),
            Path("/tmp/movie.1080p.ITA.H264.csv"),
        )

    def test_format_timestamp_ms(self):
        self.assertEqual(Transcriber._format_timestamp_ms("7453060"), "02:04:13.060")

    def test_timestamped_text_lines_from_csv(self):
        with TemporaryDirectory() as tmp:
            timestamp_file = Path(tmp) / "movie.csv"
            timestamp_file.write_text(
                'start,end,text\n'
                '30000,33000," [Music]"\n'
                '148000,152000," Buona sera, buona sera a tutti."\n',
                encoding="utf-8",
            )

            self.assertEqual(
                Transcriber._timestamped_text_lines(timestamp_file),
                [
                    "[00:00:30.000 - 00:00:33.000] [Music]",
                    "[00:02:28.000 - 00:02:32.000] Buona sera, buona sera a tutti.",
                ],
            )

    def test_write_timestamped_text_file_overwrites_plain_txt(self):
        with TemporaryDirectory() as tmp:
            timestamp_file = Path(tmp) / "movie.csv"
            output_file = Path(tmp) / "movie.txt"
            timestamp_file.write_text('start,end,text\n1000,2500," Hello."\n', encoding="utf-8")
            output_file.write_text("Hello.\n", encoding="utf-8")

            Transcriber._write_timestamped_text_file(timestamp_file, output_file)

            self.assertEqual(output_file.read_text(encoding="utf-8"), "[00:00:01.000 - 00:00:02.500] Hello.\n")


class ProcessTests(unittest.TestCase):
    def setUp(self):
        self.runner = object.__new__(Transcriber)
        self.runner._cancel_requested = False
        self.runner._current_process = None

    def test_invalid_utf8_does_not_interrupt_output(self):
        cmd = [sys.executable, "-B", "-c", "import os; os.write(1, bytes([255, 10, 65]))"]
        self.assertEqual(self.runner._run("test", cmd), ["\ufffd", "A"])

    def test_cancel_before_start_is_not_lost(self):
        self.runner.cancel()
        with self.assertRaises(TranscriptionCancelled):
            self.runner.transcribe(TranscriptionOptions(Path("input"), Path("model"), "auto", "txt"))

    def test_reader_failure_reaps_process(self):
        cmd = [sys.executable, "-B", "-c", "import time; print(1, flush=True); time.sleep(10)"]
        processes = []

        def observe(line):
            if line == "[test] 1":
                processes.append(self.runner._current_process)
                raise ValueError("reader")

        with self.assertRaises(ValueError):
            self.runner._run("test", cmd, observe)
        self.assertIsNotNone(processes[0].returncode)
        self.assertIsNone(self.runner._current_process)


class AccelerationTests(unittest.TestCase):
    def setUp(self):
        self.runner = object.__new__(Transcriber)
        self.runner._cancel_requested = False
        self.runner.ffmpeg_path = Path("ffmpeg")
        self.runner.whisper_path = Path("whisper-cli")
        self.options = TranscriptionOptions(Path("clip"), Path("model"), "en", "txt", use_gpu=True)

    def test_gpu_failure_reuses_wav_and_discards_partial_output(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp) / "result"
            partial = base.with_suffix(".txt")
            calls = []

            def run(label, command, *args, **kwargs):
                calls.append(command)
                if label == "WHISPER":
                    if "--no-gpu" not in command:
                        partial.write_text("partial")
                        raise EngineExitError("exit")
                    self.assertFalse(partial.exists())
                    partial.write_text("complete")
                return []

            with patch.object(self.runner, "_run", run):
                self.runner._decode(self.options, Path(tmp) / "audio.wav", base, None)
            self.assertEqual(len(calls), 3)
            self.assertNotIn("--no-gpu", calls[1])
            self.assertIn("--no-gpu", calls[2])
            self.assertEqual(partial.read_text(), "complete")

    def test_cpu_failure_and_cancel_do_not_retry(self):
        for gpu, error in [(False, EngineExitError), (True, TranscriptionCancelled)]:
            self.options.use_gpu = gpu
            with patch.object(self.runner, "_run", side_effect=[[], error()]) as run:
                with self.assertRaises(error):
                    self.runner._decode(self.options, Path("audio.wav"), Path("out"), None)
                self.assertEqual(run.call_count, 2)


class OutputProtectionTests(unittest.TestCase):
    def simulate(self, root, name, timestamps=False, fail=False):
        transcriber = object.__new__(Transcriber)
        transcriber._cancel_requested = False
        transcriber.ffmpeg_path = Path("ffmpeg")
        transcriber.whisper_path = Path("whisper-cli")
        source = root / "input.mp4"
        source.touch()
        options = TranscriptionOptions(source, source, "auto", "txt", output_dir=str(root),
                                       output_name=name, save_timestamps=timestamps)

        def run(label, command, *args, **kwargs):
            if label == "FFMPEG":
                Path(command[-1]).touch()
            else:
                base = command[command.index("-of") + 1]
                Path(base + ".txt").write_text("new")
                if fail:
                    raise RuntimeError("interrupted")
                if timestamps:
                    Path(base + ".csv").write_text("start,end,text\n0,1000,new\n")
            return []

        with patch("app.core.transcriber.temp_dir", return_value=root), patch.object(transcriber, "_run", run):
            return transcriber.transcribe(options)

    def test_existing_transcript_and_repeated_names(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "clip_01.txt"
            original.write_text("original")
            a = self.simulate(root, "clip_01")
            b = self.simulate(root, "clip_01")
            self.assertEqual(original.read_text(), "original")
            self.assertNotEqual(a, b)
            self.assertEqual(a.read_text(), "new")
            self.assertEqual(b.read_text(), "new")

    def test_existing_sidecar_moves_both_outputs(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = root / "clip.v2.csv"
            original.write_text("original")
            output = self.simulate(root, "clip.v2", True)
            self.assertEqual(original.read_text(), "original")
            self.assertTrue(output.with_suffix(".csv").exists())
            self.assertFalse((root / "clip.v2.txt").exists())
            self.assertFalse(list(root.glob("*.wav")))

    def test_failure_leaves_no_partial_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(RuntimeError):
                self.simulate(root, "clip", fail=True)
            self.assertEqual([p.name for p in root.iterdir()], ["input.mp4"])


class RepetitionLoopDetectionTests(unittest.TestCase):
    def test_detects_run_at_or_above_threshold(self):
        lines = [
            "[00:00:01.000 --> 00:00:02.000]   ciao come stai",
            "[00:00:02.000 --> 00:00:03.000]   delle macchie",
            "[00:00:03.000 --> 00:00:04.000]   delle macchie",
            "[00:00:04.000 --> 00:00:05.000]   delle macchie",
            "[00:00:05.000 --> 00:00:06.000]   tutto ok ora",
        ]

        warnings = Transcriber.detect_repetition_loops(lines)

        self.assertEqual(len(warnings), 1)
        self.assertIn("repeated 3x", warnings[0])
        self.assertIn("00:00:02.000", warnings[0])
        self.assertIn("00:00:05.000", warnings[0])
        self.assertIn("delle macchie", warnings[0])

    def test_ignores_runs_below_threshold(self):
        lines = [
            "[00:00:01.000 --> 00:00:02.000]   sì",
            "[00:00:02.000 --> 00:00:03.000]   sì",
            "[00:00:03.000 --> 00:00:04.000]   ok andiamo avanti",
        ]

        self.assertEqual(Transcriber.detect_repetition_loops(lines), [])

    def test_ignores_non_segment_log_lines_and_case(self):
        lines = [
            "=== WHISPER COMMAND ===",
            "[00:00:01.000 --> 00:00:02.000]   Delle Macchie",
            "[00:00:02.000 --> 00:00:03.000]   delle macchie",
            "[00:00:03.000 --> 00:00:04.000]   DELLE MACCHIE",
            "whisper_print_timings: total time = 123.00 ms",
        ]

        warnings = Transcriber.detect_repetition_loops(lines)

        self.assertEqual(len(warnings), 1)
        self.assertIn("repeated 3x", warnings[0])

    def test_two_separate_runs_produce_two_warnings(self):
        lines = [
            "[00:00:01.000 --> 00:00:02.000]   uno",
            "[00:00:02.000 --> 00:00:03.000]   uno",
            "[00:00:03.000 --> 00:00:04.000]   uno",
            "[00:00:04.000 --> 00:00:05.000]   normale",
            "[00:00:05.000 --> 00:00:06.000]   due",
            "[00:00:06.000 --> 00:00:07.000]   due",
            "[00:00:07.000 --> 00:00:08.000]   due",
        ]

        self.assertEqual(len(Transcriber.detect_repetition_loops(lines)), 2)


if __name__ == "__main__":
    unittest.main()
