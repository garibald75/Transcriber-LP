import ast
import os
import string
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from app import i18n
from app.i18n import N_, _, current_language, normalize_language, set_language
from app.i18n_it import IT_TRANSLATIONS
from app.ui.restart import restart_command

CI_LINUX = os.environ.get("GITHUB_ACTIONS") == "true" and sys.platform.startswith("linux")

APP_DIR = Path(__file__).resolve().parent.parent / "app"
TRANSLATION_FUNCTIONS = {"_", "N_"}


def _translation_calls():
    """Yield (location, first-argument node) for every _()/N_() call in app/."""
    for path in sorted(APP_DIR.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in TRANSLATION_FUNCTIONS
                and node.args
            ):
                location = f"{path.relative_to(APP_DIR.parent)}:{node.lineno}"
                yield location, node.args[0]


def _source_strings():
    strings = {}
    for location, arg in _translation_calls():
        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
            strings.setdefault(arg.value, location)
    return strings


def _placeholders(text):
    return {field for _literal, field, _spec, _conv in string.Formatter().parse(text) if field is not None}


class TranslationCatalogTests(unittest.TestCase):
    def test_every_source_string_has_an_italian_translation(self):
        missing = [f"{loc}: {text!r}" for text, loc in _source_strings().items() if text not in IT_TRANSLATIONS]
        self.assertEqual(missing, [], "Strings passed to _() without an Italian translation")

    def test_placeholders_match_between_source_and_translation(self):
        mismatched = []
        for text, location in _source_strings().items():
            if text not in IT_TRANSLATIONS:
                continue
            if _placeholders(text) != _placeholders(IT_TRANSLATIONS[text]):
                mismatched.append(f"{location}: {text!r}")
        self.assertEqual(mismatched, [])

    def test_no_orphan_italian_entries(self):
        used = set(_source_strings())
        orphans = sorted(key for key in IT_TRANSLATIONS if key not in used)
        self.assertEqual(orphans, [], "Italian entries no longer used in the code")

    def test_no_fstrings_passed_to_translation(self):
        offenders = [loc for loc, arg in _translation_calls() if isinstance(arg, ast.JoinedStr)]
        self.assertEqual(offenders, [], "Use placeholders and .format() after _(), not f-strings inside _()")

    def test_translations_are_non_empty(self):
        empty = [key for key, value in IT_TRANSLATIONS.items() if not value.strip()]
        self.assertEqual(empty, [])


class TranslateFunctionTests(unittest.TestCase):
    def setUp(self):
        self._previous = current_language()

    def tearDown(self):
        set_language(self._previous)

    def test_default_language_is_italian(self):
        self.assertEqual(i18n.DEFAULT_LANGUAGE, "it")
        self.assertEqual(set_language(None), "it")

    def test_italian_returns_translation(self):
        set_language("it")
        self.assertEqual(_("Settings"), "Impostazioni")
        self.assertEqual(_("Transcribe selected"), "Trascrivi selezionato")

    def test_english_returns_source(self):
        set_language("en")
        self.assertEqual(_("Settings"), "Settings")
        self.assertEqual(_("Transcribe selected"), "Transcribe selected")

    def test_unknown_string_falls_back_to_source(self):
        set_language("it")
        self.assertEqual(_("A string nobody translated"), "A string nobody translated")

    def test_format_after_translation(self):
        set_language("it")
        self.assertEqual(
            _("Whisper engine updated to {version}.").format(version="v1.8.0"),
            "Motore Whisper aggiornato a v1.8.0.",
        )
        set_language("en")
        self.assertEqual(
            _("Whisper engine updated to {version}.").format(version="v1.8.0"),
            "Whisper engine updated to v1.8.0.",
        )

    def test_n_marker_does_not_translate(self):
        set_language("it")
        self.assertEqual(N_("Done"), "Done")

    def test_invalid_values_fall_back_to_italian(self):
        for value in ("", "fr", "EN-us", None, 3, ["en"], "  "):
            self.assertEqual(normalize_language(value), "it", value)
            self.assertEqual(set_language(value), "it")
            self.assertEqual(current_language(), "it")
        self.assertEqual(normalize_language(" EN "), "en")

    def test_language_labels_are_fixed(self):
        self.assertEqual(i18n.LANGUAGE_LABELS, {"it": "Italiano", "en": "English"})


class SavedLanguageTests(unittest.TestCase):
    def setUp(self):
        from PySide6.QtCore import QSettings

        self._previous = current_language()
        self._tmp = tempfile.TemporaryDirectory()
        ini = str(Path(self._tmp.name) / "settings.ini")
        self._settings_factory = lambda: QSettings(ini, QSettings.Format.IniFormat)
        self._patch = mock.patch.object(i18n, "_settings", self._settings_factory)
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        self._tmp.cleanup()
        set_language(self._previous)

    def test_missing_setting_defaults_to_italian(self):
        self.assertEqual(i18n.load_saved_language(), "it")
        self.assertEqual(i18n.init_language_from_settings(), "it")

    def test_saved_language_is_loaded(self):
        i18n.save_language("en")
        self.assertEqual(self._settings_factory().value(i18n.SETTINGS_KEY), "en")
        self.assertEqual(i18n.init_language_from_settings(), "en")
        self.assertEqual(current_language(), "en")

    def test_invalid_saved_value_falls_back_to_italian(self):
        settings = self._settings_factory()
        settings.setValue(i18n.SETTINGS_KEY, "klingon")
        settings.sync()
        self.assertEqual(i18n.init_language_from_settings(), "it")


class RestartCommandTests(unittest.TestCase):
    def test_macos_bundle_is_reopened_with_open(self):
        command = restart_command(
            frozen=True,
            executable="/Applications/Transcriber-LP.app/Contents/MacOS/Transcriber-LP",
            argv=["/Applications/Transcriber-LP.app/Contents/MacOS/Transcriber-LP", "-psn_0_12345"],
            platform="darwin",
        )
        self.assertEqual(command, ["/usr/bin/open", "-n", "/Applications/Transcriber-LP.app"])

    def test_macos_bundle_forwards_arguments(self):
        command = restart_command(
            frozen=True,
            executable="/Applications/Transcriber-LP.app/Contents/MacOS/Transcriber-LP",
            argv=["Transcriber-LP", "--flag"],
            platform="darwin",
        )
        self.assertEqual(command, ["/usr/bin/open", "-n", "/Applications/Transcriber-LP.app", "--args", "--flag"])

    def test_frozen_windows_relaunches_executable(self):
        exe = "C:\\Program Files\\Transcriber-LP\\Transcriber-LP.exe"
        command = restart_command(frozen=True, executable=exe, argv=[exe, "--x"], platform="win32")
        self.assertEqual(command, [str(Path(exe)), "--x"])

    def test_development_module_launch(self):
        command = restart_command(
            frozen=False, executable="/venv/bin/python", argv=["/repo/app/main.py", "--x"], main_module="app.main"
        )
        self.assertEqual(command, ["/venv/bin/python", "-m", "app.main", "--x"])

    def test_development_script_launch(self):
        with tempfile.NamedTemporaryFile(suffix=".py") as script:
            command = restart_command(
                frozen=False, executable="/venv/bin/python", argv=[script.name], main_module=""
            )
            self.assertEqual(command, ["/venv/bin/python", str(Path(script.name).resolve())])

    def test_unknown_launch_returns_none(self):
        self.assertIsNone(
            restart_command(frozen=False, executable="/venv/bin/python", argv=["-c"], main_module="")
        )
        self.assertIsNone(restart_command(frozen=True, executable="", argv=[], platform="darwin"))


@unittest.skipIf(
    CI_LINUX,
    "UI smoke tests require a stable Qt desktop runtime; Linux CI covers non-GUI tests.",
)
class MainWindowLanguageSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication

        cls.app = QApplication.instance() or QApplication(sys.argv)

    def setUp(self):
        self._previous = current_language()

    def tearDown(self):
        set_language(self._previous)

    def _build(self, language):
        from app.ui.main_window import MainWindow

        set_language(language)
        with mock.patch("app.ui.main_window.QTimer.singleShot"):
            window = MainWindow()
        self.addCleanup(window.close)
        return window

    def _language_menu_actions(self, window):
        for menu_action in window.menuBar().actions():
            menu = menu_action.menu()
            if menu is None:
                continue
            for action in menu.actions():
                if action.menu() is not None and action.menu().actions() and set(
                    a.text() for a in action.menu().actions()
                ) == {"Italiano", "English"}:
                    return menu_action.text(), action.text(), action.menu().actions()
        return None

    def test_builds_in_italian(self):
        from app.ui.help_text import MANUAL_IT

        window = self._build("it")
        self.assertEqual(window.transcribe_btn.text(), "Trascrivi")
        self.assertEqual(window.progress_label.text(), "Pronto")
        self.assertEqual(window.source_language_combo.itemText(0), "Rilevamento automatico")
        self.assertEqual(window.source_language_combo.itemData(0), "auto")
        self.assertEqual([window.output_combo.itemText(i) for i in range(3)], ["txt", "srt", "vtt"])
        found = self._language_menu_actions(window)
        self.assertIsNotNone(found)
        settings_title, language_title, actions = found
        self.assertEqual((settings_title, language_title), ("Impostazioni", "Lingua"))
        self.assertEqual([a.text() for a in actions], ["Italiano", "English"])
        self.assertTrue(all(a.isCheckable() for a in actions))
        self.assertEqual([a.isChecked() for a in actions], [True, False])
        self.assertTrue(window.language_actions.isExclusive())
        self.assertIn("Coda", MANUAL_IT)
        window.show_model_settings()
        window._ensure_advanced_settings_dialog()

    def test_builds_in_english(self):
        window = self._build("en")
        self.assertEqual(window.transcribe_btn.text(), "Transcribe")
        self.assertEqual(window.progress_label.text(), "Ready")
        self.assertEqual(window.source_language_combo.itemText(0), "Auto-detect")
        self.assertEqual(window.source_language_combo.itemData(0), "auto")
        found = self._language_menu_actions(window)
        self.assertIsNotNone(found)
        settings_title, language_title, actions = found
        self.assertEqual((settings_title, language_title), ("Settings", "Language"))
        self.assertEqual([a.text() for a in actions], ["Italiano", "English"])
        self.assertEqual([a.isChecked() for a in actions], [False, True])
        window.show_model_settings()
        window._ensure_advanced_settings_dialog()

    def test_queue_status_label_translated_but_status_key_unchanged(self):
        window = self._build("it")
        window.batch_items = [
            {"path": Path("/tmp/a.mp4"), "status": "done", "output": None, "error": None},
            {"path": Path("/tmp/b.mp4"), "status": "failed", "output": None, "error": None},
        ]
        window.refresh_batch_list()
        self.assertEqual(window.batch_list.item(0, 3).text(), "Completato")
        self.assertEqual(window.batch_list.item(1, 3).text(), "Non riuscito")
        self.assertEqual(window.batch_items[0]["status"], "done")
        # "Clear done" works on the internal key, not on the visible label.
        window.clear_done_items()
        self.assertEqual([item["status"] for item in window.batch_items], ["failed"])

    def test_choose_language_saves_setting(self):
        from PySide6.QtCore import QSettings

        window = self._build("it")
        with tempfile.TemporaryDirectory() as tmp:
            window.settings = QSettings(str(Path(tmp) / "s.ini"), QSettings.Format.IniFormat)
            prompts = []
            window._prompt_language_restart = lambda: prompts.append(True) or False
            window.restart_application = lambda: self.fail("must not restart when 'Later' is chosen")

            window.choose_language("en")
            self.assertEqual(window.settings.value(i18n.SETTINGS_KEY), "en")
            self.assertEqual(prompts, [True])
            self.assertTrue(window.language_action_by_code["en"].isChecked())
            # The running UI keeps its language until restart.
            self.assertEqual(current_language(), "it")

            # Choosing the language already in use again needs no restart.
            window.choose_language("it")
            self.assertEqual(window.settings.value(i18n.SETTINGS_KEY), "it")
            self.assertEqual(prompts, [True])


if __name__ == "__main__":
    unittest.main()
