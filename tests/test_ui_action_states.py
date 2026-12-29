import os
import sys
import time
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

CI_LINUX = os.environ.get("GITHUB_ACTIONS") == "true" and sys.platform.startswith("linux")

if not CI_LINUX:
    from PySide6.QtWidgets import QApplication, QMessageBox

    from app.ui.main_window import MainWindow

from app.i18n import current_language, set_language


@unittest.skipIf(
    CI_LINUX,
    "UI smoke tests require a stable Qt desktop runtime; Linux CI covers non-GUI tests.",
)
class UiActionStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(sys.argv)

    def setUp(self):
        # UI texts are asserted in English: pin the language before building.
        self._previous_language = current_language()
        set_language("en")
        with patch("app.ui.main_window.QTimer.singleShot"):
            self.window = MainWindow()
        self.window.model_combo.clear()
        self.window.sync_action_controls()

    def tearDown(self):
        self.window.current_worker = None
        self.window.close()
        set_language(self._previous_language)

    def test_metal_default_toggle_and_reset(self):
        from PySide6.QtCore import QSettings

        with TemporaryDirectory() as tmp, patch("app.ui.main_window.METAL_AVAILABLE", True):
            self.window.settings = QSettings(str(Path(tmp) / "prefs.ini"), QSettings.Format.IniFormat)
            self.window._ensure_advanced_settings_dialog()
            self.assertTrue(self.window._advanced_transcription_kwargs()["use_gpu"])
            self.window.metal_checkbox.setChecked(False)
            self.assertFalse(self.window._advanced_transcription_kwargs()["use_gpu"])
            self.window._reset_advanced_settings()
            self.assertTrue(self.window._advanced_transcription_kwargs()["use_gpu"])
            self.window.settings.sync()

    def test_transcribe_requires_file_and_model(self):
        self.assertFalse(self.window.transcribe_btn.isEnabled())

        self._load_queue(1)
        self.window.sync_action_controls()
        self.assertFalse(self.window.transcribe_btn.isEnabled())

        self.window.model_combo.addItem("Medium", "medium")
        self.window.sync_action_controls()
        self.assertTrue(self.window.transcribe_btn.isEnabled())

    def test_empty_workspace_disables_unavailable_actions(self):
        self.assertFalse(self.window.transcribe_btn.isEnabled())
        self.assertFalse(self.window.batch_transcribe_btn.isEnabled())
        self.assertFalse(self.window.stop_btn.isEnabled())
        self.assertFalse(self.window.retrieve_batch_btn.isEnabled())
        self.assertFalse(self.window.save_transcript_btn.isEnabled())
        self.assertFalse(self.window.play_pause_btn.isEnabled())
        self.assertFalse(self.window.media_stop_btn.isEnabled())
        self.assertFalse(self.window.media_slider.isEnabled())

    def test_main_stop_only_enables_for_transcription_workers(self):
        self._load_queue(1)
        self.window.model_combo.addItem("Medium", "medium")
        self.window.current_worker = object()

        self.window.current_mode = "download"
        self.window.sync_action_controls()
        self.assertFalse(self.window.stop_btn.isEnabled())

        self.window.current_mode = "single"
        self.window.sync_action_controls()
        self.assertTrue(self.window.stop_btn.isEnabled())

        self.window.current_mode = "batch"
        self.window.sync_action_controls()
        self.assertTrue(self.window.stop_btn.isEnabled())

        self.window.current_worker = None
        self.window.current_mode = None
        self.window.sync_action_controls()
        self.assertFalse(self.window.stop_btn.isEnabled())

    def test_close_waits_for_stop_and_download_cannot_replace_worker(self):
        w = self.window
        worker = Mock()
        w.current_worker = worker
        w.current_mode = "single"
        try:
            w._ensure_model_settings_dialog()
            self.assertFalse(w.download_base_btn.isEnabled())
            w.download_model("base")
            self.assertIs(w.current_worker, worker)
            with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No):
                self.assertFalse(w.close())
                worker.cancel.assert_not_called()
            with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
                self.assertFalse(w.close())
                worker.cancel.assert_called_once()
            with patch("app.ui.main_window.QTimer.singleShot") as schedule:
                w.on_transcription_cancelled()
                schedule.assert_called_once_with(0, w.close)
        finally:
            w.current_worker = None

    def test_review_layout_and_theme_changes_preserve_selection(self):
        w = self.window
        self._load_queue(2)
        w._select_queue_row(1)
        w.batch_items[0]["status"] = "failed"
        w.resize(1280, 680)
        w.show()
        self.app.processEvents()
        self.assertTrue(w.video_widget.isHidden())
        self.assertTrue(w.log.isHidden())
        for theme in ("light", "dark"):
            w.set_theme(theme, persist=False)
            self.assertEqual(w.batch_list.currentRow(), 1)
            self.assertGreater(w.transcript_editor.height(), 250)
            self.assertEqual(w.batch_list.horizontalScrollBar().maximum(), 0)
            for button in (w.move_up_btn, w.move_down_btn, w.remove_batch_btn, w.clear_batch_btn):
                self.assertTrue(button.accessibleName())
                self.assertFalse(button.icon().isNull())
        w._set_video_visible(True)
        self.assertFalse(w.video_widget.isHidden())
        w._set_video_visible(False)
        w.log_toggle.click()
        self.assertTrue(w.log.isVisible())
        self.assertTrue(w.log_auto_scroll_checkbox.isVisible())

    def test_queue_progress_does_not_change_selection(self):
        self._load_queue(2)
        self.window._select_queue_row(0)
        self.window.batch_index_map = [1]
        self.window.batch_total = 1
        self.window.on_batch_item_started(0, Path("file1.mp4"))
        self.assertEqual(self.window.batch_list.currentRow(), 0)
        self.assertEqual(self.window.batch_items[1]["status"], "running")

    def test_first_popup_uses_active_palette(self):
        from app.ui.design import THEME_PALETTES

        for theme in ("dark", "light"):
            self.window.set_theme(theme, persist=False)
            for combo in self.window.styled_combos:
                combo._ensure_popup_frame()
                self.assertEqual(combo._popup_delegate.text, THEME_PALETTES[theme]["ink"])
                self.assertEqual(combo._popup_delegate.check, THEME_PALETTES[theme]["accent"])

    def test_queue_and_single_file_progress(self):
        from app.core.progress import FileProgress

        w = self.window
        self._load_queue(3)
        w.current_mode = "batch"
        w.batch_total = 3
        w.batch_completed = 1
        w.on_batch_item_started(1, Path("clip.wav"))
        w.on_file_progress(FileProgress("decode", 25, 90))
        self.assertEqual((w.progress.value(), w.progress.maximum()), (125, 300))
        for value in ("clip.wav", "2/3", "25%", "01:30"):
            self.assertIn(value, w.progress_label.text())
        w.on_file_progress(FileProgress("load_cpu"))
        self.assertEqual(w.progress.value(), 100)
        self.assertNotIn("01:30", w.progress_label.text())
        w.current_mode = "single"
        w.on_file_progress(FileProgress("decode", 40))
        self.assertEqual((w.progress.value(), w.progress.maximum()), (40, 100))

    def test_disabled_action_buttons_use_inactive_cursors(self):
        self.assertEqual(self.window.transcribe_btn.cursor().shape(), self.window.stop_btn.cursor().shape())
        self.assertEqual(self.window.transcribe_btn.cursor().shape().name, "ArrowCursor")

    def test_engine_switch_requires_confirmation_and_idle_workspace(self):
        w = self.window
        with patch("app.ui.main_window.engine_manager.active_engine_dir", return_value=Path("v2")), \
                patch("app.ui.main_window.engine_manager.use_bundled_engine") as restore, \
                patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No) as ask:
            w._sync_engine_action()
            self.assertTrue(w.bundled_engine_action.isEnabled())
            w.select_bundled_engine()
            restore.assert_not_called()
            ask.return_value = QMessageBox.StandardButton.Yes
            w.select_bundled_engine()
            restore.assert_called_once()
            w.current_worker = object()
            w.sync_action_controls()
            self.assertFalse(w.bundled_engine_action.isEnabled())

    def test_model_pause_handles_both_transfer_modes(self):
        w = self.window
        w._ensure_model_settings_dialog()
        self.assertFalse(w.pause_download_btn.isEnabled())
        for mode in ("download", "modeldl"):
            w.current_mode = mode
            w.current_worker = Mock()
            w.sync_action_controls()
            self.assertTrue(w.pause_download_btn.isEnabled())
            self.assertFalse(w.stop_btn.isEnabled())
            w.pause_download_btn.click()
            w.current_worker.cancel.assert_called_once()
            self.assertFalse(w.pause_download_btn.isEnabled())
            w.on_download_paused()
            self.assertTrue(w.download_base_btn.isEnabled())
            self.assertIsNone(w.current_worker)
            self.assertEqual(w.model_download_status_label.text(), "Download paused")

    def test_manual_update_checks_report_in_footer_without_dialogs(self):
        w = self.window
        with patch.object(QMessageBox, "information") as dialog, patch(
            "app.ui.main_window.engine_manager.installed_engine_version", return_value="v1.2.3"
        ):
            for language, theme, models, engine in (
                ("en", "light", "Your installed models are up to date.", "Whisper engine is up to date (v1.2.3)."),
                ("it", "dark", "I modelli installati sono aggiornati.", "Il motore Whisper è aggiornato (v1.2.3)."),
            ):
                set_language(language)
                w.set_theme(theme, persist=False)
                w.on_model_check_finished([], manual=True)
                self.assertEqual(w.progress_label.text(), models)
                w.on_engine_check_finished(None, manual=True)
                self.assertEqual(w.progress_label.text(), engine)
                dialog.assert_not_called()

    def test_background_or_late_update_checks_preserve_task_status(self):
        w = self.window
        with patch.object(QMessageBox, "information") as dialog:
            for manual in (False, True):
                w.current_worker = Mock() if manual else None
                w.progress_label.setText("Transcribing")
                w.log.clear()
                w.on_model_check_finished([], manual=manual)
                w.on_engine_check_finished(None, manual=manual)
                self.assertEqual(w.progress_label.text(), "Transcribing")
                self.assertIn("Your installed models are up to date.", w.log.toPlainText())
                self.assertIn("Whisper engine is up to date", w.log.toPlainText())
                dialog.assert_not_called()

    def test_model_update_accepts_large_byte_counts(self):
        from app.ui.workers import WorkerSignals

        signals = WorkerSignals()
        signals.progress.connect(self.window.on_model_update_progress)
        signals.progress.emit(3_000_000_000, 4_000_000_000)
        self.assertEqual(self.window.progress.value(), 75)

    def test_download_progress_updates_settings_dialog_only(self):
        self.window.show_model_settings()
        main_status = self.window.progress_label.text()
        self.window.active_download_model_key = "base"
        self.window.download_started_at = time.monotonic()

        self.window.on_download_progress(50, 100)

        self.assertEqual(self.window.progress_label.text(), main_status)
        self.assertEqual(self.window.model_download_progress.value(), 50)
        self.assertIn("Downloading Base", self.window.model_download_status_label.text())

    def _load_queue(self, count):
        self.window.batch_items = [
            {"path": Path(f"file{i}.mp4"), "duration_s": 1, "status": "queued", "output": None, "error": None}
            for i in range(count)
        ]
        self.window.refresh_batch_list()

    def _queue_names(self):
        return [Path(item["path"]).name for item in self.window.batch_items]

    def test_transcribe_button_label_follows_selection(self):
        self.assertEqual(self.window.transcribe_btn.text(), "Transcribe")

        self._load_queue(2)
        self.assertEqual(self.window.transcribe_btn.text(), "Transcribe selected")

        self.window._confirm_reset_queue = lambda: True
        self.window.clear_batch_queue()
        self.assertEqual(self.window.transcribe_btn.text(), "Transcribe")

    def test_removing_selection_switches_source_and_clearing_disables_start(self):
        self._load_queue(2)
        self.window.model_combo.addItem("Medium", "medium")
        self.window._select_queue_row(0)
        self.window.remove_selected_batch_item()
        self.assertEqual(self.window.selected_file, Path("file1.mp4"))
        self.assertTrue(self.window.transcribe_btn.isEnabled())
        self.window._confirm_reset_queue = lambda: True
        self.window.clear_batch_queue()
        self.assertIsNone(self.window.selected_file)
        self.assertFalse(self.window.transcribe_btn.isEnabled())
        self.assertFalse(self.window.media_loaded)

    def test_clear_done_keeps_surviving_selection(self):
        self._load_queue(3)
        self.window._select_queue_row(1)
        self.window.batch_items[0]["status"] = "done"
        self.window.clear_done_items()
        self.assertEqual(self.window.batch_list.currentRow(), 0)
        self.assertEqual(self.window.selected_file, Path("file1.mp4"))

    def test_queue_reorder_moves_items_and_selection(self):
        self._load_queue(3)
        self.window.batch_list.setCurrentCell(0, 0)
        self.window.sync_action_controls()
        self.assertFalse(self.window.move_up_btn.isEnabled())
        self.assertTrue(self.window.move_down_btn.isEnabled())

        self.window.move_selected_queue_item(1)
        self.assertEqual(self._queue_names(), ["file1.mp4", "file0.mp4", "file2.mp4"])
        self.assertEqual(self.window.batch_list.currentRow(), 1)
        self.assertTrue(self.window.move_up_btn.isEnabled())

        self.window.move_selected_queue_item(-1)
        self.assertEqual(self._queue_names(), ["file0.mp4", "file1.mp4", "file2.mp4"])
        self.assertEqual(self.window.batch_list.currentRow(), 0)

    def test_queue_drop_reorder_uses_insertion_index(self):
        self._load_queue(3)
        # Drop row 0 at the end of the table (insertion index == row count).
        self.window.batch_list.setCurrentCell(0, 0)
        self.window.move_queue_row(0, 3)
        self.assertEqual(self._queue_names(), ["file1.mp4", "file2.mp4", "file0.mp4"])

    def test_queue_reorder_clears_header_sort(self):
        self._load_queue(2)
        self.window.queue_sort = (0, False)
        self.window.batch_list.setCurrentCell(0, 0)
        self.window.move_selected_queue_item(1)
        self.assertIsNone(self.window.queue_sort)

    def test_queue_reorder_blocked_while_busy(self):
        self._load_queue(2)
        self.window.batch_list.setCurrentCell(0, 0)
        self.window.current_worker = object()
        self.window.current_mode = "batch"
        self.window.sync_action_controls()
        self.assertFalse(self.window.move_up_btn.isEnabled())
        self.assertFalse(self.window.move_down_btn.isEnabled())

        self.window.move_selected_queue_item(1)
        self.assertEqual(self._queue_names(), ["file0.mp4", "file1.mp4"])

    def test_editor_cancel_save_and_discard(self):
        with TemporaryDirectory() as tmp:
            first = Path(tmp) / "first.txt"
            second = Path(tmp) / "second.txt"
            first.write_text("first")
            second.write_text("second")
            w = self.window
            self.assertTrue(w.load_transcript(first))
            w.transcript_editor.insertPlainText("edited ")
            try:
                self.assertTrue(w.save_transcript_btn.isEnabled())
                with patch.object(QMessageBox, "warning", return_value=QMessageBox.StandardButton.Cancel):
                    self.assertFalse(w.load_transcript(second))
                    self.assertFalse(w.close())
                    self.assertEqual(w.current_transcript_path, first)
                    self.assertEqual(w.transcript_editor.toPlainText(), "edited first")
                with patch.object(QMessageBox, "warning", return_value=QMessageBox.StandardButton.Save):
                    self.assertTrue(w.load_transcript(first))
                self.assertEqual(first.read_text(), "edited first")
                self.assertEqual(w.transcript_editor.toPlainText(), first.read_text())
                self.assertFalse(w.save_transcript_btn.isEnabled())
                w.transcript_editor.insertPlainText("extra ")
                with patch.object(QMessageBox, "warning", return_value=QMessageBox.StandardButton.Discard):
                    self.assertTrue(w.load_transcript(second))
                self.assertEqual(first.read_text(), "edited first")
                self.assertEqual(w.transcript_editor.toPlainText(), "second")
            finally:
                w.transcript_editor.document().setModified(False)

    def test_save_failure_keeps_editor(self):
        w = self.window
        with TemporaryDirectory() as tmp:
            w.current_transcript_path = Path(tmp) / "missing" / "first.txt"
            w.transcript_editor.setEnabled(True)
            w.transcript_editor.insertPlainText("edited")
            try:
                with patch.object(QMessageBox, "warning", return_value=QMessageBox.StandardButton.Save), \
                     patch.object(QMessageBox, "critical"):
                    self.assertFalse(w._confirm_editor_change())
                    self.assertTrue(w.transcript_editor.document().isModified())
            finally:
                w.transcript_editor.document().setModified(False)

    def test_reset_workspace_clears_state(self):
        self._load_queue(2)
        self.window._confirm_reset = lambda: True
        self.window.selected_file = Path("/tmp/file0.mp4")
        self.window.current_transcript_path = Path("/tmp/out.txt")
        self.window.transcript_editor.setEnabled(True)
        self.window.transcript_editor.setPlainText("some transcript")
        self.window.transcript_label.setText("/tmp/out.txt")

        self.window.reset_workspace()

        self.assertEqual(self.window.batch_items, [])
        self.assertEqual(self.window.batch_list.rowCount(), 0)
        self.assertIsNone(self.window.selected_file)
        self.assertIsNone(self.window.current_transcript_path)
        self.assertEqual(self.window.transcript_editor.toPlainText(), "")
        self.assertFalse(self.window.transcript_editor.isEnabled())
        self.assertEqual(self.window.transcript_label.text(), "No transcript loaded")
        self.assertEqual(self.window.progress_label.text(), "Ready")
        self.assertEqual(self.window.transcribe_btn.text(), "Transcribe")

    def test_reset_workspace_respects_cancel_and_busy(self):
        self._load_queue(1)
        self.window._confirm_reset = lambda: False
        self.window.reset_workspace()
        self.assertEqual(len(self.window.batch_items), 1)

        self.window._confirm_reset = lambda: True
        self.window.current_worker = object()
        self.window.reset_workspace()
        self.assertEqual(len(self.window.batch_items), 1)

    def test_missing_model_prompt_can_start_default_download(self):
        actions = []
        self.window.model_combo.clear()
        self.window._prompt_model_download = lambda: "download"
        self.window.show_model_settings = lambda: actions.append("settings")
        self.window.download_model = lambda key: actions.append(("download", key))

        self.window.ensure_default_model_available(force=True)

        self.assertEqual(actions, ["settings", ("download", "base")])
        self.assertEqual("No model installed", self.window.progress_label.text())


if __name__ == "__main__":
    unittest.main()
