from __future__ import annotations

import traceback
from threading import Event
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, Signal

from app.core import engine_manager
from app.core.downloads import DownloadCancelled
from app.core.media_probe import probe_duration
from app.core.transcriber import Transcriber, TranscriptionCancelled, TranscriptionOptions
from app.i18n import _


class WorkerSignals(QObject):
    log = Signal(str)
    error = Signal(str)
    finished = Signal(object)
    progress = Signal(object, object)
    file_progress = Signal(object)
    cancelled = Signal()
    item_started = Signal(int, object)
    item_finished = Signal(int, object)
    item_failed = Signal(int, str)
    batch_finished = Signal(object)


class BaseWorker(QRunnable):
    def __init__(self) -> None:
        super().__init__()
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            self.execute()
        except Exception as exc:
            self._handle_error(exc)

    def execute(self) -> None:
        raise NotImplementedError

    def _handle_error(self, exc: Exception) -> None:
        if isinstance(exc, (TranscriptionCancelled, DownloadCancelled)):
            self.signals.cancelled.emit()
            return
        tb = traceback.format_exc()
        self.signals.log.emit("=== WORKER TRACEBACK ===")
        self.signals.log.emit(tb)
        self.signals.error.emit(f"{exc}\n\n{tb}")


class TranscribeWorker(BaseWorker):
    def __init__(self, options: TranscriptionOptions) -> None:
        super().__init__()
        self.options = options
        self.transcriber = Transcriber()

    def cancel(self) -> None:
        self.transcriber.cancel(log_cb=self.signals.log.emit)

    def execute(self) -> None:
        self.signals.log.emit("=== TRANSCRIBE WORKER START ===")
        self.signals.log.emit(f"Input: {self.options.input_file}")
        self.signals.log.emit(f"Model: {self.options.model_file}")
        self.signals.log.emit(f"Language: {self.options.language}")
        self.signals.log.emit(f"Output format: {self.options.output_format}")
        output = self.transcriber.transcribe(
            self.options, log_cb=self.signals.log.emit, progress_cb=self.signals.file_progress.emit
        )
        self.signals.log.emit(f"=== TRANSCRIBE WORKER END OK === {output}")
        self.signals.finished.emit((output, self.transcriber.last_loop_warnings))


class BatchTranscribeWorker(BaseWorker):
    def __init__(self, options_list: list[TranscriptionOptions]) -> None:
        super().__init__()
        self.options_list = options_list
        self.transcriber = Transcriber()
        self.cancel_requested = False

    def cancel(self) -> None:
        self.cancel_requested = True
        self.transcriber.cancel(log_cb=self.signals.log.emit)

    def execute(self) -> None:
        results = []
        total = len(self.options_list)
        self.signals.log.emit(f"=== BATCH TRANSCRIBE START === {total} item(s)")

        for index, options in enumerate(self.options_list):
            if self.cancel_requested:
                self.signals.cancelled.emit()
                return

            self.signals.item_started.emit(index, options.input_file)
            self.signals.log.emit(f"=== BATCH ITEM {index + 1}/{total} START ===")
            self.signals.log.emit(f"Input: {options.input_file}")

            try:
                output = self.transcriber.transcribe(
                    options, log_cb=self.signals.log.emit, progress_cb=self.signals.file_progress.emit
                )
            except TranscriptionCancelled:
                self.signals.cancelled.emit()
                return
            except Exception as exc:
                message = str(exc)
                self.signals.item_failed.emit(index, message)
                self.signals.log.emit(f"=== BATCH ITEM {index + 1}/{total} FAILED === {message}")
                results.append({"input": options.input_file, "output": None, "error": message})
                continue

            loop_warnings = self.transcriber.last_loop_warnings
            self.signals.item_finished.emit(index, (output, loop_warnings))
            self.signals.log.emit(f"=== BATCH ITEM {index + 1}/{total} END OK === {output}")
            results.append({"input": options.input_file, "output": output, "error": None, "loop_warnings": loop_warnings})

        self.signals.log.emit("=== BATCH TRANSCRIBE END ===")
        self.signals.batch_finished.emit(results)


class EngineUpdateCheckWorker(BaseWorker):
    """Check GitHub for a newer Whisper engine. Emits the release info or None."""

    def execute(self) -> None:
        try:
            info = engine_manager.update_available()
        except Exception as exc:
            self.signals.log.emit(_("Engine update check skipped: {error}").format(error=exc))
            self.signals.error.emit(_("Could not check for engine updates."))
            return
        self.signals.finished.emit(info)


class EngineUpdateWorker(BaseWorker):
    """Download and install a newer Whisper engine."""

    def __init__(self, info: dict) -> None:
        super().__init__()
        self.info = info

    def execute(self) -> None:
        version = self.info.get("version")
        self.signals.log.emit(f"=== ENGINE UPDATE START === {version}")
        installed = engine_manager.download_and_install(
            self.info, progress_cb=self.signals.progress.emit
        )
        self.signals.log.emit(f"=== ENGINE UPDATE END OK === {installed}")
        self.signals.finished.emit(installed)


class ModelUpdateCheckWorker(BaseWorker):
    """Check whether any installed model has a newer checksummed version."""

    def __init__(self, manager) -> None:
        super().__init__()
        self.manager = manager

    def execute(self) -> None:
        try:
            updates = self.manager.check_model_updates()
        except Exception as exc:
            self.signals.log.emit(_("Model update check skipped: {error}").format(error=exc))
            self.signals.error.emit(_("Could not check for model updates."))
            return
        self.signals.finished.emit(updates)


class ModelTransferWorker(BaseWorker):
    def __init__(self, manager) -> None:
        super().__init__()
        self.manager = manager
        self.stop = Event()

    def cancel(self) -> None:
        self.stop.set()

    def transfer(self, key, definition=None):
        return self.manager.download_model(
            key, progress_cb=self.signals.progress.emit, definition=definition, cancelled=self.stop.is_set
        )


class ModelUpdateWorker(ModelTransferWorker):
    """Re-download the given models (fresh manifest definitions) with verification."""

    def __init__(self, manager, models: list) -> None:
        super().__init__(manager)
        self.models = models

    def execute(self) -> None:
        for model in self.models:
            self.signals.log.emit(f"=== MODEL UPDATE START === {model.label} ({model.filename})")
            self.transfer(model.key, model)
            self.signals.log.emit(f"=== MODEL UPDATE END OK === {model.label}")
        self.signals.finished.emit([m.key for m in self.models])


class DownloadModelWorker(ModelTransferWorker):
    def __init__(self, model_key: str, manager) -> None:
        super().__init__(manager)
        self.model_key = model_key

    def execute(self) -> None:
        self.signals.log.emit(f"=== DOWNLOAD MODEL START === {self.model_key}")
        path = self.transfer(self.model_key)
        self.signals.log.emit(f"=== DOWNLOAD MODEL END OK === {path}")
        self.signals.finished.emit(path)


class DurationSignals(QObject):
    finished = Signal(str, object)


class DurationProbeWorker(QRunnable):
    """Reads a media file's duration off the UI thread via ffprobe."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path
        self.signals = DurationSignals()

    def run(self) -> None:
        duration = probe_duration(self.path)
        self.signals.finished.emit(str(self.path), duration)
