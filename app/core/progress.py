from __future__ import annotations

import re
import time
import wave
from dataclasses import dataclass
from pathlib import Path

SEGMENT_LINE = re.compile(r"^\[(\d+:\d\d:\d\d\.\d+) --> (\d+:\d\d:\d\d\.\d+)\]\s*(.*)$")
_PROGRESS = re.compile(r"^(?:\w+:\s*)?progress\s*=\s*(\d{1,3})%", re.IGNORECASE)


@dataclass(frozen=True)
class FileProgress:
    phase: str
    percent: int = 0
    seconds_left: int | None = None


def audio_duration(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as audio:
            return audio.getnframes() / audio.getframerate()
    except (OSError, EOFError, wave.Error, ZeroDivisionError):
        return 0


class DecodeProgress:
    def __init__(self, duration: float, emit, clock=time.monotonic):
        self.duration = duration
        self.emit = emit
        self.clock = clock
        self.anchor = None
        self.percent = 0

    def observe(self, line: str) -> None:
        match = _PROGRESS.match(line.strip())
        if match:
            percent = int(match.group(1))
        else:
            segment = SEGMENT_LINE.match(line.strip())
            if not segment or not self.duration:
                return
            h, m, s = segment.group(2).split(":")
            end = int(h) * 3600 + int(m) * 60 + float(s)
            percent = int(100 * min(1, end / self.duration))

        if percent > 100:
            return
        # The decoder can report 100 before it writes the output files.
        percent = min(percent, 99)
        if percent <= self.percent:
            return
        self.percent = percent
        now = self.clock()
        eta = None
        if self.anchor is None:
            self.anchor = now, percent
        else:
            start, initial = self.anchor
            elapsed = now - start
            if elapsed >= 1:
                eta = max(1, round(elapsed * (100 - percent) / (percent - initial)))
        self.emit(FileProgress("decode", percent, eta))
