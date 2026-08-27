from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


def render_ico(svg_path: Path, ico_path: Path, size: int = 256) -> None:
    app = QGuiApplication.instance() or QGuiApplication([])
    _ = app

    renderer = QSvgRenderer(str(svg_path))
    if not renderer.isValid():
        raise SystemExit(f"Invalid SVG: {svg_path}")

    image = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.render(painter)
    painter.end()

    if not image.save(str(ico_path), "ICO"):
        raise SystemExit(f"Failed to write {ico_path}")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: render_windows_icon.py ICON.svg OUTPUT.ico")
    render_ico(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()
