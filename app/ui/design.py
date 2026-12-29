from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer


THEME_PALETTES = {
    "light": {
        "canvas": "#f3f4f4", "paper": "#ffffff", "ink": "#182527", "muted": "#536165",
        "line": "#d5dadb", "selection": "#d7ebe7", "accent": "#096b60", "on_accent": "#ffffff",
        "hover": "#e6eceb", "active": "#07584e", "danger": "#ae3539", "quiet": "#869190",
        "running": "#2459a6", "done": "#006a51",
    },
    "dark": {
        "canvas": "#191d1f", "paper": "#222729", "ink": "#f1f4f4", "muted": "#b2bec1",
        "line": "#3e4649", "selection": "#234942", "accent": "#77dbc4", "on_accent": "#112922",
        "hover": "#30393b", "active": "#9ae5d2", "danger": "#ff9797", "quiet": "#788686",
        "running": "#97c9ff", "done": "#77dbc4",
    },
}

DESIGN_TOKENS = {
    "control": {
        "min_height": 30, "combo_min_width": 175, "combo_popup_item_height": 19,
        "combo_popup_padding": 6, "model_download_min_width": 96,
    },
    "radius": 6,
    "gap": 8,
    "inset": 18,
}

_PATHS = {
    "wave": "M2 10v4 M6 6v12 M10 2v20 M14 8v8 M18 5v14 M22 10v4",
    "minus": "M5 12h14",
    "back": "M12 5l-9 7 9 7z M21 5l-9 7 9 7z",
    "forward": "M3 5l9 7-9 7z M12 5l9 7-9 7z",
    "add": "M12 5v14 M5 12h14",
    "up": "M5 15l7-7 7 7",
    "down": "M5 9l7 7 7-7",
    "right": "M9 5l7 7-7 7",
    "trash": "M3 6h18 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7",
    "folder": "M2 18V5h7l3 3h8v3 M2 19l3-8h17l-3 8z",
    "play": "M7 4l12 8-12 8z",
    "pause": "M8 5v14 M16 5v14",
    "stop": "M5 5h14v14H5z",
    "save": "M4 3h12l4 4v14H4z M8 3v6h7V3 M8 21v-8h8v8",
    "reset": "M3 5v6h6 M3 11a9 9 0 1 1 2 7",
}


def icon(name: str, colors: dict[str, str]) -> QIcon:
    result = QIcon()
    for mode, color in ((QIcon.Mode.Normal, colors["accent"] if name == "wave" else colors["ink"]),
                        (QIcon.Mode.Disabled, colors["quiet"])):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            f'<path d="{_PATHS[name]}" stroke="{color}" stroke-width="2" fill="none" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>'
        )
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        QSvgRenderer(svg.encode()).render(painter)
        painter.end()
        result.addPixmap(pixmap, mode)
    return result


def stylesheet(colors: dict[str, str]) -> str:
    return """
    QMainWindow, QWidget#appRoot, QDialog, QMessageBox, QMenuBar { background: %(canvas)s; color: %(ink)s; }
    QLabel, QCheckBox, QMenuBar, QGroupBox { color: %(ink)s; font-size: 13px; }
    QMenu, QFrame#comboPopupFrame { background: %(paper)s; color: %(ink)s; border: 1px solid %(line)s; padding: 4px; }
    QMenu::item, QMenuBar::item { padding: 5px 12px; }
    QMenu::item:selected, QMenuBar::item:selected { background: %(selection)s; }
    QLabel#appTitle { font-size: 18px; font-weight: 650; }
    QLabel#timeLabel, QLabel#transcriptLabel, QLabel#progressLabel, QLabel#modelDownloadStatus,
    QLabel[role="settingsLabel"] { color: %(muted)s; }
    QLabel#timeLabel { font-family: Menlo, monospace; font-size: 12px; }
    QLabel#dropOverlay { background: %(selection)s; color: %(ink)s; border: 2px dashed %(accent)s; font-size: 20px; }
    QGroupBox { border: none; margin-top: 24px; font-size: 15px; font-weight: 650; }
    QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0; }
    QPushButton, QComboBox, QDoubleSpinBox, QLineEdit {
        background: %(paper)s; color: %(ink)s; border: 1px solid %(line)s;
        border-radius: %(radius)dpx; min-height: %(min_height)dpx; padding: 0 10px; font-size: 13px;
    }
    QPushButton { font-weight: 500; }
    QPushButton[role="plain"] { background: transparent; border-color: transparent; }
    QPushButton:enabled:hover, QComboBox:enabled:hover { background: %(hover)s; }
    QPushButton:enabled:pressed { background: %(selection)s; }
    QPushButton[role="primary"]:enabled { background: %(accent)s; color: %(on_accent)s; border-color: %(accent)s; }
    QPushButton[role="primary"]:enabled:hover { background: %(active)s; }
    QPushButton[role="danger"]:enabled { color: %(danger)s; border-color: %(danger)s; }
    QPushButton:disabled, QComboBox:disabled { color: %(quiet)s; background: transparent; }
    QPushButton#iconButton { padding: 0; }
    QComboBox { padding-right: 32px; }
    QComboBox::drop-down { border: none; width: 28px; }
    QComboBox::down-arrow { image: none; }
    QCheckBox { spacing: 7px; }
    QTableWidget, QListWidget, QPlainTextEdit, QComboBox QAbstractItemView {
        color: %(ink)s; background: %(paper)s; border: 1px solid %(line)s; border-radius: %(radius)dpx;
        selection-background-color: %(selection)s; selection-color: %(ink)s;
    }
    QTableWidget { gridline-color: transparent; padding: 1px; }
    QTableWidget::item { padding: 3px 6px; border: none; }
    QTableWidget::item:selected, QListWidget::item:hover { background: %(selection)s; color: %(ink)s; }
    QHeaderView::section {
        background: %(paper)s; color: %(muted)s; border: none; border-bottom: 1px solid %(line)s;
        padding: 7px 6px; font-size: 12px; font-weight: 600;
    }
    QHeaderView::section:hover { background: %(hover)s; }
    QListWidget::item { padding: 5px 8px; }
    QListWidget#comboPopupList { padding: 6px; border: none; }
    QPlainTextEdit#logPanel { font-family: Menlo, monospace; font-size: 12px; padding: 6px; }
    QPlainTextEdit#transcriptEditor { font-size: 16px; padding: 14px; }
    QPushButton:focus, QComboBox:focus, QPlainTextEdit:focus, QTableWidget:focus,
    QDoubleSpinBox:focus, QLineEdit:focus { border-color: %(accent)s; }
    QSlider::groove:horizontal { height: 4px; background: %(line)s; }
    QSlider::sub-page:horizontal { background: %(accent)s; }
    QSlider::handle:horizontal { width: 12px; margin: -4px 0; background: %(accent)s; border-radius: 6px; }
    QSlider::handle:horizontal:disabled { background: %(quiet)s; }
    QProgressBar { max-height: 4px; border: none; border-radius: 2px; background: %(line)s; color: transparent; }
    QProgressBar::chunk { background: %(accent)s; border-radius: 2px; }
    QSplitter::handle { background: %(line)s; }
    QSplitter::handle:vertical { background: transparent; }
    """ % {**colors, **DESIGN_TOKENS, **DESIGN_TOKENS["control"]}
