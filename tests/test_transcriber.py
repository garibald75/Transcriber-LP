import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from app.core.transcriber import Transcriber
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
