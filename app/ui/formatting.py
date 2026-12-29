from __future__ import annotations

from pathlib import Path


def _format_bytes(value):
    size = float(value or 0)
    units = ["B", "KiB", "MiB", "GiB"]
    for unit in units:
        if size < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024


def _format_milliseconds(value: int) -> str:
    total_seconds = max(0, int(value / 1000))
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return f"{minutes:02d}:{seconds:02d}"


def _count_stems(paths: list[Path]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for path in paths:
        counts[path.stem] = counts.get(path.stem, 0) + 1
    return counts


def _batch_output_name(path: Path, index: int, stem_counts: dict[str, int]) -> str | None:
    if stem_counts.get(path.stem, 0) <= 1:
        return None
    return f"{path.stem}_{index + 1:02d}"
