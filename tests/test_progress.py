import unittest

from app.core.progress import DecodeProgress, FileProgress


class DecodeProgressTests(unittest.TestCase):
    def test_native_and_segment_updates_share_a_monotone_estimate(self):
        seen = []
        times = iter([100, 103, 110])
        tracker = DecodeProgress(80, seen.append, clock=lambda: next(times))
        tracker.observe("[00:00:00.000 --> 00:00:08.000] hello")
        tracker.observe("whisper_print_progress_callback: progress =  25%")
        tracker.observe("progress = 20%")
        tracker.observe("progress = 25%")
        tracker.observe("progress = 100%")
        self.assertEqual(seen, [
            FileProgress("decode", 10), FileProgress("decode", 25, 15), FileProgress("decode", 99, 1)
        ])

    def test_unknown_duration_still_uses_engine_updates(self):
        seen = []
        tracker = DecodeProgress(0, seen.append)
        tracker.observe("[00:00:00.000 --> 00:00:03.000] progress = 90%")
        tracker.observe("progress = 180%")
        tracker.observe("progress = 42%")
        self.assertEqual(seen, [FileProgress("decode", 42)])
