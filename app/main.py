from __future__ import annotations

import sys

from PySide6.QtCore import QLibraryInfo, QTranslator
from PySide6.QtWidgets import QApplication

from app.i18n import init_language_from_settings
from app.ui.main_window import MainWindow
from app.version import APP_VERSION


def install_qt_translations(app: QApplication, language: str) -> None:
    """Load Qt's own translations (standard dialog buttons such as Cancel/OK,
    the macOS application menu) for non-English UIs. Silently skipped if the
    translation files are not available."""
    if language == "en":
        return
    translator = QTranslator(app)
    directory = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if translator.load(f"qtbase_{language}", directory):
        app.installTranslator(translator)


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Transcriber-LP")
    app.setApplicationVersion(APP_VERSION)
    # The UI language must be set before any window is built: it is read once
    # here and only changes on the next launch.
    language = init_language_from_settings()
    install_qt_translations(app, language)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
