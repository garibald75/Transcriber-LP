from __future__ import annotations

import subprocess
from pathlib import Path

from .paths import bundled_bin


def probe_duration(path: Path) -> float | None:
    """Return a media file's duration in seconds, or None if it can't be read."""
    ffprobe_path = bundled_bin("ffprobe")
    if not ffprobe_path.exists():
        return None
    mode = ffprobe_path.stat().st_mode
    ffprobe_path.chmod(mode | 0o111)
    try:
        result = subprocess.run(
            [
                str(ffprobe_path),
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    try:
        return float(result.stdout.strip())
    except ValueError:
        return None
