from __future__ import annotations
import time

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QEvent, QItemSelectionModel, QObject, QPoint, QSettings, Qt, QThreadPool, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QDesktopServices, QDrag, QPainter, QPalette, QPen
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QProgressBar,
    QSizePolicy,
    QSlider,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QStyle,
    QStyleOptionButton,
    QStyledItemDelegate,
    QStyleOptionViewItem,
)
from PySide6.QtCore import QIODevice, QSaveFile, QUrl

from app.core.command_builder import (
    DEFAULT_ENTROPY_THRESHOLD,
    DEFAULT_LOGPROB_THRESHOLD,
    DEFAULT_NO_SPEECH_THRESHOLD,
)
from app.core.model_manager import DEFAULT_DOWNLOAD_MODEL_KEY, MODEL_DEFS, ModelManager
from app.core.notices import THIRD_PARTY_NOTICE_TEXT
from app.core.paths import outputs_dir
from app.core.transcriber import TranscriptionOptions
from app.ui.widgets import DropArea, file_date
from app.core import engine_manager
from app.i18n import (
    LANGUAGE_LABELS,
    SETTINGS_KEY as LANGUAGE_SETTINGS_KEY,
    SUPPORTED_LANGUAGES,
    N_,
    _,
    current_language,
    normalize_language,
)
from app.ui.help_text import manual_text
from app.ui.restart import launch_detached, restart_command
from app.ui.workers import (
    BatchTranscribeWorker,
    DownloadModelWorker,
    DurationProbeWorker,
    EngineUpdateCheckWorker,
    EngineUpdateWorker,
    ModelUpdateCheckWorker,
    ModelUpdateWorker,
    TranscribeWorker,
)
from app.version import APP_VERSION


THEME_PALETTES = {
    "light": {
        "app_bg": "#f4f7fb",
        "root_text": "#172635",
        "menu_bg": "#f4f7fb",
        "menu_text": "#243545",
        "menu_hover": "#e3edf5",
        "menu_panel": "#ffffff",
        "menu_border": "#d2dde7",
        "title": "#102131",
        "muted": "#647789",
        "label": "#263949",
        "status_text": "#526678",
        "status_bg": "#ffffff",
        "status_border": "#d7e1ea",
        "section_title": "#142536",
        "drop_text": "#0d5d67",
        "drop_bg": "#edf8fb",
        "drop_border": "#86b7c5",
        "drop_hover_bg": "#e1f5f6",
        "drop_hover_border": "#0aa37f",
        "group_text": "#142536",
        "group_bg": "#ffffff",
        "group_border": "#d8e2eb",
        "group_title_bg": "#f4f7fb",
        "field_label": "#627486",
        "button_text": "#203140",
        "button_bg": "#edf3f8",
        "button_border": "#cddbe5",
        "button_hover_bg": "#e3edf5",
        "button_hover_border": "#b8cbd8",
        "button_pressed_bg": "#d9e7ef",
        "button_disabled_text": "#98a7b4",
        "button_disabled_bg": "#edf1f4",
        "button_disabled_border": "#dbe3ea",
        "primary_text": "#06251e",
        "primary_bg": "#1cc79a",
        "primary_border": "#18b58c",
        "primary_hover_bg": "#27d9aa",
        "danger_text": "#fff7f8",
        "danger_bg": "#c83d55",
        "danger_border": "#b9344b",
        "danger_hover_bg": "#d84f66",
        "secondary_bg": "#f7fafc",
        "secondary_border": "#cddbe5",
        "input_text": "#142536",
        "input_bg": "#ffffff",
        "input_border": "#ccd9e4",
        "input_hover_border": "#8fb0c4",
        "input_hover_bg": "#fbfdff",
        "arrow": "#0aa37f",
        "list_text": "#263949",
        "list_bg": "#ffffff",
        "list_border": "#d7e1ea",
        "list_hover_bg": "#c8eadf",
        "list_hover_text": "#102131",
        "selection_bg": "#d9f4ec",
        "selection_text": "#102131",
        "progress_bg": "#e2eaf1",
        "progress_chunk": "#1cc79a",
        "splitter": "#d5e0e9",
        "scrollbar": "#c4d2dd",
    },
    "dark": {
        "app_bg": "#0d151f",
        "root_text": "#e8f1f8",
        "menu_bg": "#0d151f",
        "menu_text": "#d9e8f1",
        "menu_hover": "#1b2a37",
        "menu_panel": "#121d27",
        "menu_border": "#253847",
        "title": "#f6fbff",
        "muted": "#89a2b2",
        "label": "#dce9f1",
        "status_text": "#93aabb",
        "status_bg": "#111c26",
        "status_border": "#223240",
        "section_title": "#f6fbff",
        "drop_text": "#dffaf5",
        "drop_bg": "#101c27",
        "drop_border": "#3a6070",
        "drop_hover_bg": "#122535",
        "drop_hover_border": "#64f0cf",
        "group_text": "#f2f7fb",
        "group_bg": "#111c26",
        "group_border": "#223443",
        "group_title_bg": "#0d151f",
        "field_label": "#91a7b6",
        "button_text": "#e8f1f8",
        "button_bg": "#182737",
        "button_border": "#314758",
        "button_hover_bg": "#213547",
        "button_hover_border": "#45667a",
        "button_pressed_bg": "#10202d",
        "button_disabled_text": "#647987",
        "button_disabled_bg": "#111922",
        "button_disabled_border": "#1f2a34",
        "primary_text": "#05201d",
        "primary_bg": "#72f2d3",
        "primary_border": "#72f2d3",
        "primary_hover_bg": "#8dffe3",
        "danger_text": "#ffe9ec",
        "danger_bg": "#4b202a",
        "danger_border": "#6f3441",
        "danger_hover_bg": "#682938",
        "secondary_bg": "#142331",
        "secondary_border": "#2e4557",
        "input_text": "#eff8fd",
        "input_bg": "#0c1721",
        "input_border": "#2d4354",
        "input_hover_border": "#4f788d",
        "input_hover_bg": "#101f2c",
        "arrow": "#72f2d3",
        "list_text": "#dbe9f1",
        "list_bg": "#081019",
        "list_border": "#223443",
        "list_hover_bg": "#243f51",
        "list_hover_text": "#ffffff",
        "selection_bg": "#1f3d4c",
        "selection_text": "#ffffff",
        "progress_bg": "#162431",
        "progress_chunk": "#72f2d3",
        "splitter": "#182532",
        "scrollbar": "#2f4656",
    },
}

DESIGN_TOKENS = {
    "radius": {
        "control": 8,
        "menu": 8,
    },
    "control": {
        "min_height": 32,
        "horizontal_padding": 12,
        "combo_arrow_width": 36,
        "combo_min_width": 190,
        "combo_popup_item_height": 32,
        "combo_popup_padding": 8,
        "settings_label_height": 15,
        "model_download_min_width": 96,
    },
}


# Glyph + palette colour key shown next to each queued file. The "done" glyph is
# the completion checkmark; finished items stay in the queue rather than
# being removed.
QUEUE_STATUS_DISPLAY = {
    "queued": ("○", "muted"),
    "running": ("▶", "arrow"),
    "done": ("✓", "primary_bg"),
    "failed": ("✗", "danger_bg"),
    "cancelled": ("⊘", "muted"),
}
# Internal status key -> English source label. Only the label is translated,
# at display time (see _queue_status_label); logic always uses the keys.
QUEUE_STATUS_LABEL = {
    "queued": N_("Queued"),
    "running": N_("Transcribing"),
    "done": N_("Done"),
    "failed": N_("Failed"),
    "cancelled": N_("Cancelled"),
}

# Internal model source value (from ModelManager) -> English source label.
MODEL_SOURCE_LABEL = {
    "downloaded": N_("downloaded"),
    "bundled": N_("bundled"),
}


def _queue_status_label(status: str, default: str | None = None) -> str:
    label = QUEUE_STATUS_LABEL.get(status)
    if label is None:
        return status if default is None else default
    return _(label)


def _model_source_label(source: str) -> str:
    label = MODEL_SOURCE_LABEL.get(source)
    return _(label) if label is not None else source


class ComboPopupHoverFilter(QObject):
    def __init__(self, view) -> None:
        super().__init__(view)
        self.view = view

    def eventFilter(self, watched, event) -> bool:
        if event.type() == QEvent.Type.MouseMove:
            position = event.position().toPoint() if hasattr(event, "position") else event.pos()
            index = self.view.indexAt(position)
            if index.isValid():
                self.view.setCurrentIndex(index)
                selection_model = self.view.selectionModel()
                if selection_model is not None:
                    selection_model.select(
                        index,
                        QItemSelectionModel.SelectionFlag.ClearAndSelect
                        | QItemSelectionModel.SelectionFlag.Rows,
                    )
                self.view.viewport().update()
        return super().eventFilter(watched, event)


class ComboItemDelegate(QStyledItemDelegate):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.hover_bg = "#243f51"
        self.hover_text = "#ffffff"
        self.text = "#142536"

    def set_colors(self, *, hover_bg: str, hover_text: str, text: str) -> None:
        self.hover_bg = hover_bg
        self.hover_text = hover_text
        self.text = text

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        is_hovered = bool(
            opt.state
            & (QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_Selected)
        )

        if is_hovered:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(self.hover_bg))
            painter.drawRoundedRect(opt.rect.adjusted(2, 1, -2, -1), 6, 6)
            painter.restore()
            opt.palette.setColor(QPalette.ColorRole.Text, QColor(self.hover_text))
            opt.palette.setColor(QPalette.ColorRole.HighlightedText, QColor(self.hover_text))
            opt.state &= ~QStyle.StateFlag.State_MouseOver
            opt.state &= ~QStyle.StateFlag.State_Selected
        else:
            opt.palette.setColor(QPalette.ColorRole.Text, QColor(self.text))

        super().paint(painter, opt, index)


class ComboPopupListDelegate(QStyledItemDelegate):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.hover_bg = "#c8eadf"
        self.hover_text = "#102131"
        self.text = "#142536"
        self.check = "#0aa37f"

    def set_colors(self, *, hover_bg: str, hover_text: str, text: str, check: str) -> None:
        self.hover_bg = hover_bg
        self.hover_text = hover_text
        self.text = text
        self.check = check

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        is_hovered = bool(opt.state & QStyle.StateFlag.State_MouseOver)
        is_current = bool(index.data(Qt.ItemDataRole.UserRole + 1))

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        item_rect = opt.rect.adjusted(4, 3, -4, -3)
        if is_hovered:
            painter.setBrush(QColor(self.hover_bg))
            painter.drawRoundedRect(item_rect, 8, 8)

        painter.setPen(QColor(self.hover_text if is_hovered else self.text))
        text_rect = opt.rect.adjusted(16, 0, -44, 0)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, opt.text)

        if is_current:
            center_y = opt.rect.center().y()
            start_x = opt.rect.right() - 28
            painter.setPen(
                QPen(
                    QColor(self.check),
                    2,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin,
                )
            )
            painter.drawLine(start_x, center_y, start_x + 5, center_y + 5)
            painter.drawLine(start_x + 5, center_y + 5, start_x + 14, center_y - 5)

        painter.restore()

    def sizeHint(self, option: QStyleOptionViewItem, index):
        size = super().sizeHint(option, index)
        size.setHeight(DESIGN_TOKENS["control"]["combo_popup_item_height"] + 14)
        return size


class DesignComboBox(QComboBox):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.empty_click_handler = None
        self._popup_frame = None
        self._popup_list = None
        self._popup_delegate = None
        self._popup_open = False

    def mousePressEvent(self, event) -> None:
        if self.currentData() is None and self.empty_click_handler is not None:
            self.empty_click_handler()
            return
        super().mousePressEvent(event)

    def showPopup(self) -> None:
        if self.currentData() is None and self.empty_click_handler is not None:
            self.empty_click_handler()
            return
        if self.count() == 0:
            return

        frame = self._ensure_popup_frame()
        popup_list = self._popup_list
        popup_list.clear()
        current_index = self.currentIndex()
        for row in range(self.count()):
            item = QListWidgetItem(self.itemText(row))
            item.setData(Qt.ItemDataRole.UserRole, row)
            item.setData(Qt.ItemDataRole.UserRole + 1, row == current_index)
            popup_list.addItem(item)
        popup_list.clearSelection()
        item_height = DESIGN_TOKENS["control"]["combo_popup_item_height"] + 14
        visible_rows = min(self.count(), self.maxVisibleItems())
        popup_height = max(1, visible_rows) * item_height + DESIGN_TOKENS["control"]["combo_popup_padding"] * 2

        width = max(self.width(), self.minimumWidth())
        below_left = self.mapToGlobal(self.rect().bottomLeft())
        above_left = self.mapToGlobal(self.rect().topLeft())
        screen = self.screen()
        avail = screen.availableGeometry() if screen is not None else None

        if avail is not None:
            # Never taller than the screen, and flip above the combo when there is
            # not enough room below — otherwise the popup gets clipped off-screen.
            popup_height = min(popup_height, avail.height() - 16)
            space_below = avail.bottom() - below_left.y()
            space_above = above_left.y() - avail.top()
            if popup_height <= space_below or space_below >= space_above:
                pos_y = min(below_left.y(), avail.bottom() - popup_height)
            else:
                pos_y = max(avail.top(), above_left.y() - popup_height)
            pos_x = max(avail.left(), min(below_left.x(), avail.right() - width))
        else:
            pos_x, pos_y = below_left.x(), below_left.y()

        frame.resize(width, popup_height)
        frame.setStyleSheet(self.window().styleSheet())
        frame.move(pos_x, pos_y)
        frame.show()
        frame.raise_()
        self._popup_open = True
        self.update()

    def hidePopup(self) -> None:
        if self._popup_frame is not None:
            self._popup_frame.hide()
        self._popup_open = False
        self.update()
        super().hidePopup()

    def eventFilter(self, watched, event) -> bool:
        if watched is self._popup_frame and event.type() == QEvent.Type.Hide:
            self._popup_open = False
            self.update()
        return super().eventFilter(watched, event)

    def _ensure_popup_frame(self) -> QFrame:
        if self._popup_frame is not None and self._popup_list is not None:
            return self._popup_frame

        frame = QFrame(self.window(), Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        frame.setObjectName("comboPopupFrame")
        frame.setFrameShape(QFrame.Shape.NoFrame)
        frame.setLineWidth(0)
        frame.setMidLineWidth(0)
        frame.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        frame.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        frame.installEventFilter(self)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        popup_list = QListWidget(frame)
        popup_list.setObjectName("comboPopupList")
        popup_list.setFrameShape(QFrame.Shape.NoFrame)
        popup_list.setLineWidth(0)
        popup_list.setMidLineWidth(0)
        popup_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        popup_list.setMouseTracking(True)
        popup_list.viewport().setMouseTracking(True)
        popup_list.viewport().setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        popup_list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        popup_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        popup_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        popup_delegate = ComboPopupListDelegate(popup_list)
        popup_list.setItemDelegate(popup_delegate)
        popup_list.itemClicked.connect(self._select_popup_item)
        layout.addWidget(popup_list)

        self._popup_frame = frame
        self._popup_list = popup_list
        self._popup_delegate = popup_delegate
        return frame

    def _select_popup_item(self, item: QListWidgetItem) -> None:
        row = item.data(Qt.ItemDataRole.UserRole)
        if row is not None:
            self.setCurrentIndex(int(row))
        self.hidePopup()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)

        color = QColor(str(self.property("chevronColor") or "#1cc79a"))
        rect = self.rect()
        center_y = rect.center().y()
        start_x = rect.right() - 24

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(color, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        if self._popup_open:
            painter.drawLine(start_x, center_y + 2, start_x + 5, center_y - 3)
            painter.drawLine(start_x + 5, center_y - 3, start_x + 10, center_y + 2)
        else:
            painter.drawLine(start_x, center_y - 2, start_x + 5, center_y + 3)
            painter.drawLine(start_x + 5, center_y + 3, start_x + 10, center_y - 2)


class XCheckBox(QCheckBox):
    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self.isChecked():
            return

        option = QStyleOptionButton()
        self.initStyleOption(option)
        indicator = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, option, self)
        margin = 4

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(Qt.GlobalColor.black, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(
            indicator.left() + margin,
            indicator.top() + margin,
            indicator.right() - margin,
            indicator.bottom() - margin,
        )
        painter.drawLine(
            indicator.right() - margin,
            indicator.top() + margin,
            indicator.left() + margin,
            indicator.bottom() - margin,
        )


class QueueTable(QTableWidget):
    """Queue table whose rows can be reordered by dragging.

    Only drags that start inside the table are treated as row moves; external
    file drags are ignored so they keep bubbling up to the surrounding
    DropArea panel, which stays the single drop target for adding files.
    """

    def __init__(self, rows: int, columns: int, parent=None) -> None:
        super().__init__(rows, columns, parent)
        self.row_move_handler = None
        self._drag_source_row = -1
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDragDropOverwriteMode(False)
        self.setDropIndicatorShown(True)

    def dragEnterEvent(self, event) -> None:
        if event.source() is self:
            super().dragEnterEvent(event)
        else:
            event.ignore()

    def dragMoveEvent(self, event) -> None:
        if event.source() is self:
            super().dragMoveEvent(event)
        else:
            event.ignore()

    def startDrag(self, supportedActions) -> None:
        # Run the drag ourselves instead of delegating to
        # QAbstractItemView.startDrag(): its private implementation removes the
        # dragged row whenever QDrag.exec() reports back a MoveAction, and on
        # macOS that report doesn't reliably match the CopyAction dropEvent()
        # requests — so the row could still vanish even though the drop handler
        # never asked for a move. Never calling into that base implementation
        # means the removal code path can never run. The dragged row is also
        # captured here (rather than read from currentRow() in dropEvent) so a
        # selection change mid-drag can't cause the wrong row to be moved.
        row = self.currentRow()
        if row < 0:
            return
        indexes = self.selectedIndexes()
        if not indexes:
            return
        mime_data = self.model().mimeData(indexes)
        if mime_data is None:
            return
        self._drag_source_row = row
        first_rect = self.visualRect(self.model().index(row, 0))
        last_rect = self.visualRect(self.model().index(row, self.columnCount() - 1))
        row_rect = first_rect.united(last_rect)
        drag = QDrag(self)
        drag.setMimeData(mime_data)
        if row_rect.isValid():
            drag.setPixmap(self.viewport().grab(row_rect))
            drag.setHotSpot(QPoint(row_rect.width() // 2, row_rect.height() // 2))
        drag.exec(Qt.DropAction.CopyAction)

    def dropEvent(self, event) -> None:
        if event.source() is not self:
            event.ignore()
            return
        source = self._drag_source_row if self._drag_source_row >= 0 else self.currentRow()
        index = self.indexAt(event.position().toPoint())
        if index.isValid():
            target = index.row()
            if self.dropIndicatorPosition() == QAbstractItemView.DropIndicatorPosition.BelowItem:
                target += 1
        else:
            # Dropped on the empty area below the rows: move to the end.
            target = self.rowCount()
        event.setDropAction(Qt.DropAction.CopyAction)
        event.accept()
        self._drag_source_row = -1
        if self.row_move_handler is not None:
            # Defer the reorder until the drag machinery has fully unwound, so
            # the table is never mutated in the middle of Qt's own drop handling.
            handler = self.row_move_handler
            QTimer.singleShot(0, lambda: handler(source, target))


class QueueItemPreviewDialog(QDialog):
    """File details plus a self-contained media player for one queue item.

    Uses its own QMediaPlayer/QVideoWidget rather than the main window's
    preview panel, so opening this dialog never disturbs playback already in
    progress in the main window.
    """

    PLAYBACK_RATES = [1.0, 1.25, 1.5, 1.75, 2.0]

    def __init__(self, parent, title: str, detail_lines: list[str], media_path: Path | None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(520)
        self.media_player: QMediaPlayer | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        info_label = QLabel("\n".join(detail_lines))
        info_label.setWordWrap(True)
        info_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(info_label)

        can_preview = media_path is not None and media_path.exists()
        if can_preview:
            self.video_widget = QVideoWidget()
            self.video_widget.setMinimumHeight(220)
            self.video_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            layout.addWidget(self.video_widget, stretch=1)

            controls_row = QHBoxLayout()
            controls_row.setSpacing(8)

            self.rewind_btn = QPushButton()
            self.rewind_btn.setProperty("role", "secondary")
            self.rewind_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaSeekBackward))
            self.rewind_btn.setToolTip(_("Rewind 10 seconds."))
            self.rewind_btn.clicked.connect(lambda: self._seek_relative(-10000))
            controls_row.addWidget(self.rewind_btn)

            self.play_pause_btn = QPushButton(_("Play"))
            self.play_pause_btn.setProperty("role", "secondary")
            self.play_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
            self.play_pause_btn.clicked.connect(self._toggle_playback)
            controls_row.addWidget(self.play_pause_btn)

            self.forward_btn = QPushButton()
            self.forward_btn.setProperty("role", "secondary")
            self.forward_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaSeekForward))
            self.forward_btn.setToolTip(_("Fast-forward 10 seconds."))
            self.forward_btn.clicked.connect(lambda: self._seek_relative(10000))
            controls_row.addWidget(self.forward_btn)

            self.position_label = QLabel("00:00")
            self.position_label.setObjectName("timeLabel")
            controls_row.addWidget(self.position_label)

            self.media_slider = QSlider(Qt.Orientation.Horizontal)
            self.media_slider.setRange(0, 0)
            self.media_slider.sliderMoved.connect(self._seek_absolute)
            self.media_slider.setToolTip(_("Jump to a specific point in the media."))
            controls_row.addWidget(self.media_slider, stretch=1)

            self.duration_label = QLabel("00:00")
            self.duration_label.setObjectName("timeLabel")
            controls_row.addWidget(self.duration_label)

            self.speed_combo = QComboBox()
            for rate in self.PLAYBACK_RATES:
                self.speed_combo.addItem(f"{rate:g}x", rate)
            self.speed_combo.setToolTip(_("Playback speed."))
            self.speed_combo.currentIndexChanged.connect(self._on_speed_changed)
            controls_row.addWidget(self.speed_combo)

            layout.addLayout(controls_row)

            self.audio_output = QAudioOutput(self)
            self.media_player = QMediaPlayer(self)
            self.media_player.setAudioOutput(self.audio_output)
            self.media_player.setVideoOutput(self.video_widget)
            self.media_player.durationChanged.connect(self._on_duration_changed)
            self.media_player.positionChanged.connect(self._on_position_changed)
            self.media_player.playbackStateChanged.connect(self._on_playback_state_changed)
            self.media_player.errorOccurred.connect(self._on_media_error)
            self.media_player.setSource(QUrl.fromLocalFile(str(media_path)))
        elif media_path is not None:
            missing_label = QLabel(_("File not found: preview unavailable."))
            missing_label.setWordWrap(True)
            layout.addWidget(missing_label)

        button_row = QHBoxLayout()
        button_row.addStretch(1)
        close_btn = QPushButton(_("Close"))
        close_btn.setProperty("role", "primary")
        close_btn.clicked.connect(self.accept)
        button_row.addWidget(close_btn)
        layout.addLayout(button_row)

    def _toggle_playback(self) -> None:
        if self.media_player is None:
            return
        if self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.media_player.pause()
        else:
            self.media_player.play()

    def _seek_relative(self, offset_ms: int) -> None:
        if self.media_player is None:
            return
        new_position = max(0, min(self.media_player.duration(), self.media_player.position() + offset_ms))
        self.media_player.setPosition(new_position)

    def _seek_absolute(self, position: int) -> None:
        if self.media_player is not None:
            self.media_player.setPosition(position)

    def _on_speed_changed(self, index: int) -> None:
        if self.media_player is not None:
            self.media_player.setPlaybackRate(self.speed_combo.itemData(index))

    def _on_duration_changed(self, duration: int) -> None:
        self.media_slider.setRange(0, max(0, duration))
        self.duration_label.setText(_format_milliseconds(duration))

    def _on_position_changed(self, position: int) -> None:
        if not self.media_slider.isSliderDown():
            self.media_slider.setValue(position)
        self.position_label.setText(_format_milliseconds(position))

    def _on_playback_state_changed(self, state) -> None:
        is_playing = state == QMediaPlayer.PlaybackState.PlayingState
        self.play_pause_btn.setText(_("Pause") if is_playing else _("Play"))
        icon = QStyle.StandardPixmap.SP_MediaPause if is_playing else QStyle.StandardPixmap.SP_MediaPlay
        self.play_pause_btn.setIcon(self.style().standardIcon(icon))

    def _on_media_error(self, error, message: str) -> None:
        if error == QMediaPlayer.Error.NoError or not message:
            return
        self.position_label.setToolTip(message)

    def closeEvent(self, event) -> None:
        if self.media_player is not None:
            self.media_player.stop()
        super().closeEvent(event)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"Transcriber-LP {APP_VERSION}")
        # Keep the window within a full-HD height (≤1050) so it fits on 1080p displays.
        self.resize(1320, 900)
        self.thread_pool = QThreadPool.globalInstance()
        self.model_manager = ModelManager()
        self.selected_file: Path | None = None
        self.batch_items: list[dict[str, object]] = []
        self._duration_probes_inflight: set[str] = set()
        self.current_worker = None
        self.current_mode: str | None = None
        self._close_after_stop = False
        self.current_single_index: int | None = None
        self.batch_index_map: list[int] = []
        # Active queue sort: (column index, descending) or None for insertion order.
        self.queue_sort: tuple[int, bool] | None = None
        self.batch_total = 0
        self.batch_completed = 0
        self.last_batch_output_dir: Path | None = None
        self.current_transcript_path: Path | None = None
        self.media_loaded = False
        self.download_started_at = 0.0
        self.active_download_model_key: str | None = None
        self.auto_model_prompted = False
        self.engine_update_prompted = False
        self._engine_check_worker = None
        self.model_update_prompted = False
        self._model_check_worker = None
        self.download_buttons: list[QPushButton] = []
        self.model_settings_dialog: QDialog | None = None
        self.advanced_settings_dialog: QDialog | None = None
        self.model_settings_list: QListWidget | None = None
        self.model_download_progress: QProgressBar | None = None
        self.model_download_status_label: QLabel | None = None
        self.settings = QSettings("Transcriber-LP", "Transcriber-LP")
        saved_theme = self.settings.value("appearance/theme", "light")
        self.theme_name = saved_theme if saved_theme in THEME_PALETTES else "light"
        self.log_auto_scroll = self._settings_bool("log/auto_scroll", True)

        self._build_ui()
        self.refresh_models()
        QTimer.singleShot(0, self.ensure_default_model_available)
        # Check for a newer Whisper engine and model updates shortly after
        # startup, in the background, so they never block launch.
        QTimer.singleShot(2500, self.check_engine_updates)
        QTimer.singleShot(4000, self.check_model_updates)

    def _build_ui(self) -> None:
        menu_bar = self.menuBar()
        view_menu = menu_bar.addMenu(_("View"))
        theme_menu = view_menu.addMenu(_("Theme"))
        self.theme_actions = QActionGroup(self)
        self.theme_actions.setExclusive(True)

        self.light_theme_action = QAction(_("Light"), self)
        self.light_theme_action.setCheckable(True)
        self.light_theme_action.triggered.connect(lambda: self.set_theme("light"))
        self.theme_actions.addAction(self.light_theme_action)
        theme_menu.addAction(self.light_theme_action)

        self.dark_theme_action = QAction(_("Dark"), self)
        self.dark_theme_action.setCheckable(True)
        self.dark_theme_action.triggered.connect(lambda: self.set_theme("dark"))
        self.theme_actions.addAction(self.dark_theme_action)
        theme_menu.addAction(self.dark_theme_action)

        settings_menu = menu_bar.addMenu(_("Settings"))
        model_settings_action = QAction(_("Model downloads..."), self)
        model_settings_action.triggered.connect(self.show_model_settings)
        settings_menu.addAction(model_settings_action)
        engine_update_action = QAction(_("Check for Whisper engine updates..."), self)
        engine_update_action.triggered.connect(lambda: self.check_engine_updates(manual=True))
        settings_menu.addAction(engine_update_action)
        model_update_action = QAction(_("Check for model updates..."), self)
        model_update_action.triggered.connect(lambda: self.check_model_updates(manual=True))
        settings_menu.addAction(model_update_action)
        settings_menu.addSeparator()
        advanced_settings_action = QAction(_("Advanced transcription settings..."), self)
        advanced_settings_action.triggered.connect(self.show_advanced_settings)
        settings_menu.addAction(advanced_settings_action)
        settings_menu.addSeparator()
        language_menu = settings_menu.addMenu(_("Language"))
        self.language_actions = QActionGroup(self)
        self.language_actions.setExclusive(True)
        self.language_action_by_code: dict[str, QAction] = {}
        for code in SUPPORTED_LANGUAGES:
            # "Italiano" / "English" stay the same in every UI language.
            language_action = QAction(LANGUAGE_LABELS[code], self)
            language_action.setCheckable(True)
            language_action.setChecked(code == current_language())
            language_action.triggered.connect(
                lambda _checked=False, code=code: self.choose_language(code)
            )
            self.language_actions.addAction(language_action)
            language_menu.addAction(language_action)
            self.language_action_by_code[code] = language_action

        help_menu = menu_bar.addMenu(_("Help"))
        help_action = QAction(_("Show manual"), self)
        help_action.triggered.connect(self.show_help)
        help_menu.addAction(help_action)
        security_action = QAction(_("macOS security & permissions..."), self)
        security_action.triggered.connect(self.show_security_help)
        help_menu.addAction(security_action)
        licenses_action = QAction(_("Open-source licenses"), self)
        licenses_action.triggered.connect(self.show_open_source_notices)
        help_menu.addAction(licenses_action)
        about_action = QAction(_("About Transcriber-LP {version}").format(version=APP_VERSION), self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        # Pin the macOS menu roles. Qt otherwise guesses them from the action
        # text, so a translated label could change which items move into the
        # application menu. These match what the English labels always got.
        for menu_action in (
            self.light_theme_action,
            self.dark_theme_action,
            model_settings_action,
            engine_update_action,
            model_update_action,
            advanced_settings_action,
            *self.language_action_by_code.values(),
            help_action,
            security_action,
            licenses_action,
        ):
            menu_action.setMenuRole(QAction.MenuRole.NoRole)
        about_action.setMenuRole(QAction.MenuRole.AboutRole)

        central = QWidget()
        central.setObjectName("appRoot")
        root = QVBoxLayout(central)
        root.setContentsMargins(22, 10, 22, 16)
        root.setSpacing(6)

        header = QWidget()
        header.setObjectName("header")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(4)

        title = QLabel("Transcriber-LP")
        title.setObjectName("appTitle")
        header_layout.addWidget(title)
        root.addWidget(header)

        splitter = QSplitter()
        splitter.setObjectName("mainSplitter")
        splitter.setChildrenCollapsible(False)
        root.addWidget(splitter, stretch=1)
        self.setCentralWidget(central)

        # The whole left panel is the drop target — drag files anywhere over it.
        left = DropArea(self.enqueue_paths)
        left.setMinimumWidth(360)
        left.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 14, 0)
        left_layout.setSpacing(6)

        self.browse_btn = QPushButton(_("Add or Drop files here"))
        self.browse_btn.setObjectName("browseButton")
        self.browse_btn.setProperty("role", "secondary")
        self.browse_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        self.browse_btn.clicked.connect(self.browse_file)
        self.browse_btn.setToolTip(_("Add one or more media files to the queue: pick them, or drag and drop them anywhere on this panel."))
        left_layout.addWidget(self.browse_btn)

        batch_box = QGroupBox(_("Queue"))
        batch_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        batch_layout = QVBoxLayout(batch_box)
        batch_layout.setContentsMargins(16, 16, 16, 12)
        batch_layout.setSpacing(6)

        self.batch_list = QueueTable(0, 4)
        self.batch_list.setObjectName("queueTable")
        self.batch_list.row_move_handler = self.move_queue_row
        self.batch_list.setHorizontalHeaderLabels([_("File"), _("Duration"), _("Date"), _("Status")])
        self.batch_list.setMinimumHeight(64)
        self.batch_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.batch_list.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.batch_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.batch_list.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.batch_list.setShowGrid(False)
        self.batch_list.setWordWrap(False)
        self.batch_list.verticalHeader().setVisible(False)
        header = self.batch_list.horizontalHeader()
        header.setHighlightSections(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionsClickable(True)
        header.sectionClicked.connect(self.on_queue_header_clicked)
        self.batch_list.currentCellChanged.connect(self.on_batch_selection_changed)
        self.batch_list.itemDoubleClicked.connect(lambda _item: self.retrieve_batch_output())
        self.batch_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.batch_list.customContextMenuRequested.connect(self.show_queue_context_menu)
        self.batch_list.setToolTip(
            _(
                "Loaded media files. Click a column header to sort, or drag rows to reorder. "
                "Completed files stay here with a ✓ checkmark."
            )
        )
        batch_layout.addWidget(self.batch_list, stretch=1)

        batch_row_one = QHBoxLayout()
        batch_row_one.setSpacing(8)
        self.remove_batch_btn = QPushButton(_("Remove"))
        self.remove_batch_btn.setProperty("role", "secondary")
        self.remove_batch_btn.clicked.connect(self.remove_selected_batch_item)
        self.remove_batch_btn.setEnabled(False)
        self.remove_batch_btn.setToolTip(_("Remove the selected item from the queue."))
        batch_row_one.addWidget(self.remove_batch_btn)

        self.move_up_btn = QPushButton()
        self.move_up_btn.setObjectName("iconButton")
        self.move_up_btn.setProperty("role", "secondary")
        self.move_up_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowUp))
        self.move_up_btn.clicked.connect(lambda: self.move_selected_queue_item(-1))
        self.move_up_btn.setEnabled(False)
        self.move_up_btn.setFixedWidth(42)
        self.move_up_btn.setToolTip(_("Move the selected file up in the queue. You can also drag rows to reorder."))
        batch_row_one.addWidget(self.move_up_btn)

        self.move_down_btn = QPushButton()
        self.move_down_btn.setObjectName("iconButton")
        self.move_down_btn.setProperty("role", "secondary")
        self.move_down_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown))
        self.move_down_btn.clicked.connect(lambda: self.move_selected_queue_item(1))
        self.move_down_btn.setEnabled(False)
        self.move_down_btn.setFixedWidth(42)
        self.move_down_btn.setToolTip(_("Move the selected file down in the queue. You can also drag rows to reorder."))
        batch_row_one.addWidget(self.move_down_btn)

        batch_row_one.addStretch(1)

        self.clear_done_btn = QPushButton()
        self.clear_done_btn.setObjectName("iconButton")
        self.clear_done_btn.setProperty("role", "secondary")
        self.clear_done_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        self.clear_done_btn.clicked.connect(self.clear_done_items)
        self.clear_done_btn.setEnabled(False)
        self.clear_done_btn.setFixedWidth(42)
        self.clear_done_btn.setToolTip(_("Clear done — remove completed (✓) files from the queue."))
        batch_row_one.addWidget(self.clear_done_btn)

        self.clear_batch_btn = QPushButton()
        self.clear_batch_btn.setObjectName("iconButton")
        self.clear_batch_btn.setProperty("role", "secondary")
        self.clear_batch_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        self.clear_batch_btn.clicked.connect(self.clear_batch_queue)
        self.clear_batch_btn.setEnabled(False)
        self.clear_batch_btn.setFixedWidth(42)
        self.clear_batch_btn.setToolTip(_("Reset queue — remove every file from the queue (asks for confirmation)."))
        batch_row_one.addWidget(self.clear_batch_btn)
        batch_layout.addLayout(batch_row_one)

        batch_row_two = QHBoxLayout()
        batch_row_two.setSpacing(8)
        self.batch_transcribe_btn = QPushButton(_("Transcribe queue"))
        self.batch_transcribe_btn.setProperty("role", "primary")
        self.batch_transcribe_btn.clicked.connect(self.start_batch_transcription)
        self.batch_transcribe_btn.setEnabled(False)
        self.batch_transcribe_btn.setToolTip(_("Transcribe every not-yet-done file in the queue sequentially."))
        batch_row_two.addWidget(self.batch_transcribe_btn)

        self.retrieve_batch_btn = QPushButton(_("Retrieve output"))
        self.retrieve_batch_btn.setProperty("role", "secondary")
        self.retrieve_batch_btn.clicked.connect(self.retrieve_batch_output)
        self.retrieve_batch_btn.setEnabled(False)
        self.retrieve_batch_btn.setToolTip(_("Open the selected completed output in the transcript editor."))
        batch_row_two.addWidget(self.retrieve_batch_btn)
        batch_layout.addLayout(batch_row_two)

        left_layout.addWidget(batch_box, stretch=2)

        settings_box = QGroupBox(_("⚙ Settings"))
        settings_layout = QVBoxLayout(settings_box)
        settings_layout.setContentsMargins(16, 16, 16, 12)
        settings_layout.setSpacing(8)

        def settings_label(text: str) -> QLabel:
            label = QLabel(text)
            label.setProperty("role", "settingsLabel")
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            label.setMinimumHeight(DESIGN_TOKENS["control"]["settings_label_height"])
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            return label

        def add_settings_row(text: str, field: QWidget) -> None:
            field_group = QWidget()
            field_group.setObjectName("settingsFieldGroup")
            field_group_layout = QVBoxLayout(field_group)
            field_group_layout.setContentsMargins(0, 0, 0, 0)
            field_group_layout.setSpacing(4)
            field_group_layout.addWidget(settings_label(text))
            field_group_layout.addWidget(field)
            settings_layout.addWidget(field_group)

        self.output_combo = DesignComboBox()
        self.output_combo.addItems(["txt", "srt", "vtt"])
        self.output_combo.setToolTip(_("Choose the output subtitle/text format for the transcription."))
        add_settings_row(_("Output format"), self.output_combo)
        self.save_timestamps_checkbox = XCheckBox(_("Timestamped output"))
        self.save_timestamps_checkbox.setMinimumHeight(DESIGN_TOKENS["control"]["min_height"])
        self.save_timestamps_checkbox.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.save_timestamps_checkbox.setChecked(self._settings_bool("export/save_timestamps", False))
        self.save_timestamps_checkbox.setToolTip(
            _("For TXT, add timecodes to each transcript line. SRT and VTT already include timecodes. Also saves a CSV sidecar.")
        )
        self.save_timestamps_checkbox.toggled.connect(
            lambda enabled: self.settings.setValue("export/save_timestamps", enabled)
        )
        add_settings_row(_("Timestamp output"), self.save_timestamps_checkbox)

        self.model_combo = DesignComboBox()
        self.model_combo.empty_click_handler = self.show_model_settings
        self.model_combo.setToolTip(_("Current transcription model. If none is installed, click to open model downloads."))
        self.source_language_combo = DesignComboBox()
        self.source_language_combo.addItem(_("Auto-detect"), "auto")
        self.source_language_combo.addItem(_("Italian"), "it")
        self.source_language_combo.addItem(_("English"), "en")
        self.source_language_combo.addItem(_("Spanish"), "es")
        self.source_language_combo.addItem(_("Portuguese"), "pt")
        self.source_language_combo.addItem(_("French"), "fr")
        self.source_language_combo.addItem(_("German"), "de")
        self.source_language_combo.setToolTip(_("Force the source language for transcription, or use auto-detection."))
        self.target_language_combo = DesignComboBox()
        self.target_language_combo.addItem(_("Keep original language"), "as_source")
        self.target_language_combo.addItem(_("Translate to English"), "english")
        self.target_language_combo.setToolTip(_("Choose whether to keep the original language or translate the transcript into English."))
        self.styled_combos = []
        for combo in (
            self.output_combo,
            self.model_combo,
            self.source_language_combo,
            self.target_language_combo,
        ):
            self._configure_combo(combo)

        add_settings_row(_("Current Model"), self.model_combo)
        add_settings_row(_("Source language"), self.source_language_combo)
        add_settings_row(_("Translation target"), self.target_language_combo)

        left_layout.addWidget(settings_box)

        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        self.transcribe_btn = QPushButton(_("Transcribe"))
        self.transcribe_btn.setProperty("role", "primary")
        self.transcribe_btn.clicked.connect(self.start_transcription)
        self.transcribe_btn.setToolTip(_("Start the transcription process for the selected file."))
        button_row.addWidget(self.transcribe_btn)

        self.stop_btn = QPushButton(_("Stop"))
        self.stop_btn.setProperty("role", "danger")
        self.stop_btn.clicked.connect(self.stop_transcription)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setToolTip(_("Cancel the currently running transcription."))
        button_row.addWidget(self.stop_btn)

        self.open_output_btn = QPushButton(_("Open outputs"))
        self.open_output_btn.setProperty("role", "secondary")
        self.open_output_btn.clicked.connect(self.open_outputs)
        self.open_output_btn.setToolTip(_("Open the folder where transcription outputs are saved."))
        button_row.addWidget(self.open_output_btn)

        self.reset_btn = QPushButton(_("Reset"))
        self.reset_btn.setProperty("role", "secondary")
        self.reset_btn.clicked.connect(self.reset_workspace)
        self.reset_btn.setToolTip(
            _(
                "Start a new session: clear the queue, media preview, transcript editor and progress. "
                "Output files already saved on disk are not affected."
            )
        )
        button_row.addWidget(self.reset_btn)
        left_layout.addLayout(button_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.setToolTip(_("Shows the current progress of downloads or transcription."))
        left_layout.addWidget(self.progress)

        self.progress_label = QLabel(_("Ready"))
        self.progress_label.setObjectName("progressLabel")
        self.progress_label.setWordWrap(True)
        self.progress_label.setToolTip(_("Current status of the application."))
        left_layout.addWidget(self.progress_label)

        right = QWidget()
        right.setMinimumWidth(520)
        right.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(14, 0, 0, 0)
        right_layout.setSpacing(6)

        review_splitter = QSplitter(Qt.Orientation.Vertical)
        review_splitter.setObjectName("reviewSplitter")
        review_splitter.setChildrenCollapsible(False)
        right_layout.addWidget(review_splitter, stretch=1)

        media_box = QGroupBox(_("Media Preview"))
        media_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        media_layout = QVBoxLayout(media_box)
        media_layout.setContentsMargins(16, 20, 16, 14)
        media_layout.setSpacing(8)
        self.video_widget = QVideoWidget()
        self.video_widget.setObjectName("videoPreview")
        self.video_widget.setMinimumHeight(70)
        self.video_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        media_layout.addWidget(self.video_widget, stretch=1)

        player_row = QHBoxLayout()
        player_row.setSpacing(8)
        self.play_pause_btn = QPushButton(_("Play"))
        self.play_pause_btn.setProperty("role", "secondary")
        self.play_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.play_pause_btn.setEnabled(False)
        self.play_pause_btn.clicked.connect(self.toggle_playback)
        self.play_pause_btn.setToolTip(_("Play or pause the selected source media."))
        player_row.addWidget(self.play_pause_btn)

        self.media_stop_btn = QPushButton(_("Stop"))
        self.media_stop_btn.setProperty("role", "secondary")
        self.media_stop_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        self.media_stop_btn.setEnabled(False)
        self.media_stop_btn.clicked.connect(self.stop_media)
        self.media_stop_btn.setToolTip(_("Stop media playback."))
        player_row.addWidget(self.media_stop_btn)

        self.position_label = QLabel("00:00")
        self.position_label.setObjectName("timeLabel")
        player_row.addWidget(self.position_label)

        self.media_slider = QSlider(Qt.Orientation.Horizontal)
        self.media_slider.setEnabled(False)
        self.media_slider.setRange(0, 0)
        self.media_slider.sliderMoved.connect(self.seek_media)
        self.media_slider.setToolTip(_("Seek through the selected source media."))
        player_row.addWidget(self.media_slider, stretch=1)

        self.duration_label = QLabel("00:00")
        self.duration_label.setObjectName("timeLabel")
        player_row.addWidget(self.duration_label)
        media_layout.addLayout(player_row)
        review_splitter.addWidget(media_box)

        self.audio_output = QAudioOutput(self)
        self.media_player = QMediaPlayer(self)
        self.media_player.setAudioOutput(self.audio_output)
        self.media_player.setVideoOutput(self.video_widget)
        self.media_player.durationChanged.connect(self.on_media_duration_changed)
        self.media_player.positionChanged.connect(self.on_media_position_changed)
        self.media_player.playbackStateChanged.connect(self.on_playback_state_changed)
        self.media_player.errorOccurred.connect(self.on_media_error)

        editor_box = QGroupBox(_("Transcript Editor"))
        editor_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        editor_layout = QVBoxLayout(editor_box)
        editor_layout.setContentsMargins(16, 20, 16, 14)
        editor_layout.setSpacing(8)
        editor_header = QHBoxLayout()
        editor_header.setContentsMargins(0, 0, 0, 0)
        self.transcript_label = QLabel(_("No transcript loaded"))
        self.transcript_label.setObjectName("transcriptLabel")
        self.transcript_label.setWordWrap(True)
        editor_header.addWidget(self.transcript_label, stretch=1)

        self.open_transcript_btn = QPushButton(_("Open transcript"))
        self.open_transcript_btn.setProperty("role", "secondary")
        self.open_transcript_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogOpenButton))
        self.open_transcript_btn.clicked.connect(self.open_transcript_file)
        self.open_transcript_btn.setToolTip(_("Open an existing transcript file for quick corrections."))
        editor_header.addWidget(self.open_transcript_btn)

        self.save_transcript_btn = QPushButton(_("Save changes"))
        self.save_transcript_btn.setProperty("role", "primary")
        self.save_transcript_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.save_transcript_btn.setEnabled(False)
        self.save_transcript_btn.clicked.connect(self.save_transcript)
        self.save_transcript_btn.setToolTip(_("Save the corrected transcript back to the loaded file."))
        editor_header.addWidget(self.save_transcript_btn)
        editor_layout.addLayout(editor_header)

        self.transcript_editor = QPlainTextEdit()
        self.transcript_editor.setObjectName("transcriptEditor")
        self.transcript_editor.setPlaceholderText(_("Completed transcripts open here for quick correction."))
        self.transcript_editor.setEnabled(False)
        self.transcript_editor.setMinimumHeight(60)
        self.transcript_editor.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.transcript_editor.setToolTip(_("Edit the generated txt, srt, or vtt transcript."))
        self.transcript_editor.document().modificationChanged.connect(self._editor_changed)
        editor_layout.addWidget(self.transcript_editor, stretch=1)
        review_splitter.addWidget(editor_box)

        log_panel = QWidget()
        log_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        log_panel_layout = QVBoxLayout(log_panel)
        log_panel_layout.setContentsMargins(0, 0, 0, 0)
        log_panel_layout.setSpacing(8)
        log_header = QHBoxLayout()
        log_header.setContentsMargins(0, 0, 0, 0)
        log_title = QLabel(_("Log"))
        log_title.setObjectName("sectionTitle")
        log_header.addWidget(log_title)
        log_header.addStretch()
        self.log_auto_scroll_checkbox = XCheckBox(_("Auto-scroll"))
        self.log_auto_scroll_checkbox.setChecked(self.log_auto_scroll)
        self.log_auto_scroll_checkbox.setToolTip(_("Keep the log pinned to the newest line."))
        self.log_auto_scroll_checkbox.toggled.connect(self.set_log_auto_scroll)
        log_header.addWidget(self.log_auto_scroll_checkbox)
        log_panel_layout.addLayout(log_header)
        self.log = QPlainTextEdit()
        self.log.setObjectName("logPanel")
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(54)
        self.log.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.log.setToolTip(_("Detailed log output from transcription and downloads."))
        log_panel_layout.addWidget(self.log, stretch=1)
        review_splitter.addWidget(log_panel)
        review_splitter.setSizes([320, 230, 130])
        review_splitter.setStretchFactor(0, 5)
        review_splitter.setStretchFactor(1, 3)
        review_splitter.setStretchFactor(2, 2)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([540, 780])
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        self.set_theme(self.theme_name, persist=False)
        self.sync_action_controls()

    def enqueue_paths(self, paths) -> list[Path]:
        """Add one or more media files to the queue and select the first new one.

        Used by drag-and-drop and the "Add or Drop files here" picker so every
        loaded file lives in a single queue and stays there with a status glyph.
        """
        known_paths = {str(item["path"]) for item in self.batch_items}
        added: list[Path] = []
        for raw in paths:
            path = Path(raw)
            if str(path) in known_paths:
                continue
            self.batch_items.append(
                {"path": path, "status": "queued", "output": None, "error": None, "display_name": None, "duration_s": None}
            )
            known_paths.add(str(path))
            added.append(path)

        self.refresh_batch_list()
        if added:
            first_new = str(added[0])
            for row, item in enumerate(self.batch_items):
                if str(item["path"]) == first_new:
                    self._select_queue_row(row)
                    break
            self.append_log(_("Added {count} file(s) to the queue.").format(count=len(added)))
        elif paths:
            self.append_log(_("File(s) already in the queue."))
        return added

    def _select_queue_row(self, row: int) -> None:
        if not (0 <= row < len(self.batch_items)):
            return
        self.batch_list.blockSignals(True)
        self.batch_list.setCurrentCell(row, 0)
        self.batch_list.blockSignals(False)
        self.on_batch_selection_changed()

    def browse_file(self) -> None:
        file_paths, _selected_filter = QFileDialog.getOpenFileNames(
            self,
            _("Pick media files"),
            str(Path.home()),
            "{media} (*.mp4 *.mov *.mkv *.avi *.mp3 *.wav *.m4a *.aac *.flac);;{all} (*.*)".format(
                media=_("Media files"), all=_("All files")
            ),
        )
        if file_paths:
            self.enqueue_paths([Path(p) for p in file_paths])

    def show_queue_context_menu(self, pos) -> None:
        row = self.batch_list.rowAt(pos.y())
        if not (0 <= row < len(self.batch_items)):
            return
        self._select_queue_row(row)
        can_reorder = self.current_worker is None and len(self.batch_items) > 1
        menu = QMenu(self.batch_list)
        move_up_action = menu.addAction(_("Move up"))
        move_up_action.setEnabled(can_reorder and row > 0)
        move_down_action = menu.addAction(_("Move down"))
        move_down_action.setEnabled(can_reorder and row < len(self.batch_items) - 1)
        menu.addSeparator()
        rename_action = menu.addAction(_("Rename..."))
        info_action = menu.addAction(_("File info"))
        menu.addSeparator()
        reset_queue_action = menu.addAction(_("Reset queue"))
        reset_queue_action.setEnabled(self.current_worker is None and bool(self.batch_items))
        chosen = menu.exec(self.batch_list.viewport().mapToGlobal(pos))
        if chosen is info_action:
            self.show_file_info(row)
        elif chosen is move_up_action:
            self.move_selected_queue_item(-1)
        elif chosen is move_down_action:
            self.move_selected_queue_item(1)
        elif chosen is rename_action:
            self.rename_queue_item(row)
        elif chosen is reset_queue_action:
            self.clear_batch_queue()

    def show_file_info(self, row: int) -> None:
        if not (0 <= row < len(self.batch_items)):
            return
        item = self.batch_items[row]
        path = Path(item["path"])
        display_name = item.get("display_name") or path.name
        status_label = _queue_status_label(str(item.get("status") or "queued"), "—")
        lines = [_("Name: {name}").format(name=display_name)]
        if item.get("display_name"):
            lines.append(_("Original file name: {name}").format(name=path.name))
        lines.append(_("Path: {path}").format(path=path))
        lines.append(_("Status: {status}").format(status=status_label))
        ts = self._queue_timestamp(item)
        if ts:
            lines.append(_("Date: {date}").format(date=datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M')))
        duration = item.get("duration_s")
        if duration:
            lines.append(_("Duration: {duration}").format(duration=_format_milliseconds(int(duration * 1000))))
        try:
            size = path.stat().st_size
            lines.append(_("Size: {size}").format(size=_format_bytes(size)))
        except OSError:
            lines.append(_("Size: file not found"))
        if item.get("output"):
            lines.append(_("Output: {name}").format(name=Path(item['output']).name))
        if item.get("error"):
            lines.append(_("Error: {error}").format(error=item['error']))
        media_path = path if path.exists() else None
        dialog = QueueItemPreviewDialog(
            self, _("File info — {name}").format(name=display_name), lines, media_path
        )
        dialog.exec()

    def rename_queue_item(self, row: int) -> None:
        if not (0 <= row < len(self.batch_items)):
            return
        item = self.batch_items[row]
        path = Path(item["path"])
        current_name = item.get("display_name") or path.name
        new_name, ok = QInputDialog.getText(
            self, _("Rename file"), _("Name shown in the queue:"), text=current_name
        )
        if not ok:
            return
        new_name = new_name.strip()
        item["display_name"] = new_name if new_name and new_name != path.name else None
        self.refresh_batch_list()
        self.append_log(
            _("Renamed in queue: {old} → {new}").format(old=path.name, new=item['display_name'] or path.name)
        )

    def move_queue_row(self, source: int, target: int) -> None:
        """Move a queue item from row `source` to insertion index `target`.

        Blocked while any worker runs, because in-flight batch progress relies
        on stable row <-> batch_items indices.
        """
        if self.current_worker is not None:
            return
        count = len(self.batch_items)
        if not (0 <= source < count):
            return
        if source < target:
            target -= 1
        target = max(0, min(target, count - 1))
        if target == source:
            return
        item = self.batch_items.pop(source)
        self.batch_items.insert(target, item)
        # Manual order replaces any active header sort.
        self.queue_sort = None
        self.batch_list.horizontalHeader().setSortIndicatorShown(False)
        self.refresh_batch_list()
        self._select_queue_row(target)
        self.append_log(
            _("Moved in queue: {name} → position {position}").format(name=Path(item['path']).name, position=target + 1)
        )

    def move_selected_queue_item(self, delta: int) -> None:
        row = self.batch_list.currentRow()
        if not (0 <= row < len(self.batch_items)):
            return
        target = row + delta
        if not (0 <= target < len(self.batch_items)):
            return
        # move_queue_row expects an insertion index, so moving down inserts
        # after the row below.
        self.move_queue_row(row, target if delta < 0 else target + 1)

    def remove_selected_batch_item(self) -> None:
        row = self.batch_list.currentRow()
        if row < 0 or row >= len(self.batch_items):
            return
        removed = self.batch_items.pop(row)
        self.refresh_batch_list()
        self.append_log(_("Removed from queue: {path}").format(path=removed['path']))

    def clear_done_items(self) -> None:
        before = len(self.batch_items)
        self.batch_items = [item for item in self.batch_items if item.get("status") != "done"]
        removed = before - len(self.batch_items)
        self.refresh_batch_list()
        self.append_log(_("Cleared {count} completed item(s) from the queue.").format(count=removed))

    def clear_batch_queue(self) -> None:
        if self.current_worker is not None or not self.batch_items:
            return
        if not self._confirm_reset_queue():
            self.append_log(_("Queue reset cancelled."))
            return
        self.batch_items.clear()
        self.queue_sort = None
        self.batch_list.horizontalHeader().setSortIndicatorShown(False)
        self.refresh_batch_list()
        self.append_log(_("Queue reset."))

    def _confirm_reset_queue(self) -> bool:
        confirm = QMessageBox(self)
        confirm.setIcon(QMessageBox.Icon.Question)
        confirm.setWindowTitle(_("Reset queue?"))
        confirm.setText(_("Remove every file from the transcription queue."))
        confirm.setInformativeText(_("Output files already saved on disk are not affected.\n\nContinue?"))
        reset_button = confirm.addButton(_("Reset queue"), QMessageBox.ButtonRole.AcceptRole)
        confirm.addButton(QMessageBox.StandardButton.Cancel)
        confirm.setDefaultButton(QMessageBox.StandardButton.Cancel)
        _fit_message_box_buttons(confirm)
        confirm.exec()
        return confirm.clickedButton() is reset_button

    def reset_workspace(self) -> None:
        """Return the UI to a fresh-session state: empty queue, no media, no transcript."""
        if self.current_worker is not None:
            return
        has_content = (
            bool(self.batch_items)
            or self.current_transcript_path is not None
            or bool(self.transcript_editor.toPlainText())
        )
        if has_content and not self._confirm_reset():
            self.append_log(_("Workspace reset cancelled."))
            return

        if not self._confirm_editor_change():
            return
        self._clear_media()

        self.batch_items.clear()
        self.queue_sort = None
        self.batch_list.horizontalHeader().setSortIndicatorShown(False)
        self.batch_index_map = []
        self.batch_total = 0
        self.batch_completed = 0
        self.current_single_index = None
        self.selected_file = None

        self.current_transcript_path = None
        self.transcript_editor.clear()
        self.transcript_editor.document().setModified(False)
        self.transcript_editor.setEnabled(False)
        self.transcript_label.setToolTip("")
        self.transcript_label.setText(_("No transcript loaded"))

        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress_label.setText(_("Ready"))
        self.refresh_batch_list()
        self.append_log(_("Workspace reset for a new session."))

    def _confirm_reset(self) -> bool:
        confirm = QMessageBox(self)
        confirm.setIcon(QMessageBox.Icon.Question)
        confirm.setWindowTitle(_("Reset workspace?"))
        confirm.setText(_("Reset clears the queue, the media preview and the transcript editor."))
        confirm.setInformativeText(_("Output files already saved on disk are not affected.\n\nContinue?"))
        reset_button = confirm.addButton(_("Reset"), QMessageBox.ButtonRole.AcceptRole)
        confirm.addButton(QMessageBox.StandardButton.Cancel)
        confirm.setDefaultButton(QMessageBox.StandardButton.Cancel)
        _fit_message_box_buttons(confirm)
        confirm.exec()
        return confirm.clickedButton() is reset_button

    def refresh_batch_list(self) -> None:
        current_row = self.batch_list.currentRow()
        colors = THEME_PALETTES[self.theme_name]
        text_color = QColor(colors["list_text"])
        self.batch_list.blockSignals(True)
        self.batch_list.setRowCount(len(self.batch_items))
        for row, item in enumerate(self.batch_items):
            path = Path(item["path"])
            display_name = item.get("display_name") or path.name
            status = str(item.get("status") or "queued")
            glyph, color_key = QUEUE_STATUS_DISPLAY.get(status, QUEUE_STATUS_DISPLAY["queued"])
            row_color = QColor(colors.get(color_key, colors["list_text"]))
            output = item.get("output")
            suffix = f"  →  {Path(output).name}" if output else ""
            status_label = _queue_status_label(status)
            tooltip = f"{status_label} — {path}"
            if item.get("error"):
                tooltip += f"\n{item['error']}"

            if item.get("duration_s") is None and str(path) not in self._duration_probes_inflight:
                self._start_duration_probe(path)

            file_cell = self._queue_cell(f"{glyph}  {display_name}{suffix}", row_color, tooltip)
            duration_cell = self._queue_cell(self._queue_duration_text(item), text_color, tooltip)
            date_cell = self._queue_cell(self._queue_date_text(item), text_color, tooltip)
            status_cell = self._queue_cell(status_label, row_color, tooltip)
            self.batch_list.setItem(row, 0, file_cell)
            self.batch_list.setItem(row, 1, duration_cell)
            self.batch_list.setItem(row, 2, date_cell)
            self.batch_list.setItem(row, 3, status_cell)

        if self.batch_items:
            fallback = max(0, min(current_row, len(self.batch_items) - 1))
            selected = next(
                (i for i, item in enumerate(self.batch_items) if item["path"] == self.selected_file),
                fallback,
            )
            self.batch_list.setCurrentCell(selected, 0)
        self.batch_list.blockSignals(False)
        self.on_batch_selection_changed()

    def _queue_cell(self, text: str, color: QColor, tooltip: str) -> QTableWidgetItem:
        cell = QTableWidgetItem(text)
        cell.setForeground(color)
        cell.setToolTip(tooltip)
        return cell

    def _queue_timestamp(self, item: dict) -> float:
        """Cached file date used for both display and date-column sorting."""
        ts = item.get("date_ts")
        if ts is None:
            ts = file_date(Path(item["path"]))
            item["date_ts"] = ts
        return ts

    def _queue_date_text(self, item: dict) -> str:
        ts = self._queue_timestamp(item)
        if not ts:
            return "—"
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")

    def _queue_duration_text(self, item: dict) -> str:
        duration = item.get("duration_s")
        if duration is None:
            return "…"
        if duration <= 0:
            return "—"
        return _format_milliseconds(int(duration * 1000))

    def _start_duration_probe(self, path: Path) -> None:
        self._duration_probes_inflight.add(str(path))
        worker = DurationProbeWorker(path)
        worker.signals.finished.connect(self._on_duration_probed)
        self.thread_pool.start(worker)

    def _on_duration_probed(self, path_str: str, duration) -> None:
        self._duration_probes_inflight.discard(path_str)
        for item in self.batch_items:
            if str(item["path"]) == path_str:
                item["duration_s"] = duration if duration else 0.0
                break
        self.refresh_batch_list()

    def on_queue_header_clicked(self, column: int) -> None:
        # Reorder the underlying queue so the row<->batch_items index mapping the
        # rest of the code relies on stays intact. Disabled mid-run to avoid
        # invalidating the in-flight batch index map.
        if self.current_worker is not None or not self.batch_items:
            return

        descending = False
        if self.queue_sort and self.queue_sort[0] == column:
            descending = not self.queue_sort[1]
        self.queue_sort = (column, descending)

        selected_path = None
        row = self.batch_list.currentRow()
        if 0 <= row < len(self.batch_items):
            selected_path = str(self.batch_items[row]["path"])

        if column == 1:
            key = lambda it: it.get("duration_s") if it.get("duration_s") is not None else -1
        elif column == 2:
            key = self._queue_timestamp
        elif column == 3:
            order = list(QUEUE_STATUS_LABEL.keys())
            key = lambda it: order.index(str(it.get("status") or "queued")) if str(it.get("status") or "queued") in order else len(order)
        else:
            key = lambda it: (it.get("display_name") or Path(it["path"]).name).lower()
        self.batch_items.sort(key=key, reverse=descending)

        self.batch_list.horizontalHeader().setSortIndicator(
            column, Qt.SortOrder.DescendingOrder if descending else Qt.SortOrder.AscendingOrder
        )
        self.batch_list.horizontalHeader().setSortIndicatorShown(True)

        self.refresh_batch_list()
        if selected_path is not None:
            for new_row, item in enumerate(self.batch_items):
                if str(item["path"]) == selected_path:
                    self._select_queue_row(new_row)
                    break

    def on_batch_selection_changed(self) -> None:
        row = self.batch_list.currentRow()
        path = Path(self.batch_items[row]["path"]) if 0 <= row < len(self.batch_items) else None
        if path != self.selected_file:
            self.selected_file = path
            if path is not None and path.is_file():
                self.load_media(path)
            else:
                self._clear_media()
        self.sync_action_controls()

    def sync_batch_controls(self) -> None:
        self.sync_action_controls()

    def sync_action_controls(self) -> None:
        has_items = bool(self.batch_items)
        has_done = any(item.get("status") == "done" for item in self.batch_items)
        has_pending = any(item.get("status") != "done" for item in self.batch_items)
        row = self.batch_list.currentRow()
        has_selection = 0 <= row < len(self.batch_items)
        selected_output = self.batch_items[row].get("output") if has_selection else None
        is_busy = self.current_worker is not None
        is_transcribing = is_busy and self.current_mode in {"single", "batch"}
        has_model = self.current_model_key() is not None
        has_transcript = self.current_transcript_path is not None
        media_can_stop = (
            self.media_loaded
            and self.media_player.playbackState() != QMediaPlayer.PlaybackState.StoppedState
        )

        self.browse_btn.setEnabled(not is_busy)
        self.transcribe_btn.setText(_("Transcribe selected") if has_selection else _("Transcribe"))
        self.transcribe_btn.setToolTip(
            _("Transcribe only the file selected in the queue.")
            if has_selection
            else _("Start the transcription process for the selected file.")
        )
        self.transcribe_btn.setEnabled(has_selection and has_model and not is_busy)
        self.stop_btn.setEnabled(is_transcribing)
        self.open_output_btn.setEnabled(not is_busy)
        self.open_transcript_btn.setEnabled(not is_busy)
        self.save_transcript_btn.setEnabled(has_transcript and self.transcript_editor.document().isModified() and not is_busy)
        self.output_combo.setEnabled(not is_busy)
        self.model_combo.setEnabled(not is_busy)
        self.source_language_combo.setEnabled(not is_busy)
        self.target_language_combo.setEnabled(not is_busy)
        self.save_timestamps_checkbox.setEnabled(not is_busy)
        self.remove_batch_btn.setEnabled(has_selection and not is_busy)
        can_reorder = has_selection and len(self.batch_items) > 1 and not is_busy
        self.move_up_btn.setEnabled(can_reorder and row > 0)
        self.move_down_btn.setEnabled(can_reorder and row < len(self.batch_items) - 1)
        self.batch_list.setDragEnabled(can_reorder)
        self.reset_btn.setEnabled(not is_busy)
        self.clear_done_btn.setEnabled(has_done and not is_busy)
        self.clear_batch_btn.setEnabled(has_items and not is_busy)
        self.batch_transcribe_btn.setEnabled(has_pending and has_model and not is_busy)
        self.retrieve_batch_btn.setEnabled(bool(selected_output) and not is_busy)
        self.play_pause_btn.setEnabled(self.media_loaded)
        self.media_stop_btn.setEnabled(media_can_stop)
        self.media_slider.setEnabled(self.media_loaded)
        self._set_download_controls_enabled(not is_busy)
        self._sync_button_cursors()
        if self._close_after_stop and not is_busy:
            self._close_after_stop = False
            QTimer.singleShot(0, self.close)

    def start_batch_transcription(self) -> None:
        # Only transcribe files that are not already done, so completed (✓) items
        # stay in the queue without being re-run.
        pending = [
            index for index, item in enumerate(self.batch_items)
            if item.get("status") != "done"
        ]
        if not pending:
            if self.batch_items:
                QMessageBox.information(self, _("Nothing to do"), _("Every file in the queue is already transcribed."))
            else:
                QMessageBox.warning(self, _("Missing files"), _("Add or drop files into the queue first."))
            return

        model_key = self.current_model_key()
        if model_key is None:
            self.ensure_default_model_available(force=True)
            return

        try:
            model_file = self.model_manager.resolve_model_path(model_key)
        except Exception as exc:
            QMessageBox.critical(self, _("Model error"), str(exc))
            return

        output_dir = self._choose_output_dir(_("Select batch output folder"))
        if not output_dir:
            return
        self.last_batch_output_dir = Path(output_dir)

        stem_counts = _count_stems([Path(self.batch_items[i]["path"]) for i in pending])
        options_list: list[TranscriptionOptions] = []
        self.batch_index_map = pending
        for position, index in enumerate(pending):
            item = self.batch_items[index]
            path = Path(item["path"])
            item["status"] = "queued"
            item["output"] = None
            item["error"] = None
            options_list.append(
                TranscriptionOptions(
                    input_file=path,
                    model_file=model_file,
                    language=self.source_language_combo.currentData() or "auto",
                    output_format=self.output_combo.currentText(),
                    target_language=self.target_language_combo.currentData() or "as_source",
                    save_timestamps=self.save_timestamps_checkbox.isChecked(),
                    output_name=_batch_output_name(path, position, stem_counts),
                    output_dir=output_dir,
                    **self._advanced_transcription_kwargs(),
                )
            )

        self.refresh_batch_list()
        self.batch_total = len(options_list)
        self.batch_completed = 0
        self.progress.setRange(0, self.batch_total)
        self.progress.setValue(0)
        self.progress.setFormat("%v / %m")
        self.progress_label.setText(
            _("Transcribing queue: {done}/{total} done").format(done=0, total=self.batch_total)
        )
        self.append_log(_("Starting queue transcription: {count} file(s)").format(count=self.batch_total))

        try:
            worker = BatchTranscribeWorker(options_list)
        except OSError as exc:
            self.on_worker_error(str(exc))
            return
        worker.signals.log.connect(self.append_log)
        worker.signals.error.connect(self.on_worker_error)
        worker.signals.cancelled.connect(self.on_batch_cancelled)
        worker.signals.item_started.connect(self.on_batch_item_started)
        worker.signals.item_finished.connect(self.on_batch_item_finished)
        worker.signals.item_failed.connect(self.on_batch_item_failed)
        worker.signals.batch_finished.connect(self.on_batch_finished)
        self.current_worker = worker
        self.current_mode = "batch"
        self.sync_action_controls()
        self.thread_pool.start(worker)

    def _batch_item_index(self, worker_index: int) -> int:
        if 0 <= worker_index < len(self.batch_index_map):
            return self.batch_index_map[worker_index]
        return worker_index

    def on_batch_item_started(self, index: int, input_path) -> None:
        actual = self._batch_item_index(index)
        self.batch_items[actual]["status"] = "running"
        self.refresh_batch_list()
        self._select_queue_row(actual)
        self.progress_label.setText(
            _("Transcribing {current}/{total}: {name}").format(
                current=self.batch_completed + 1, total=self.batch_total, name=Path(input_path).name
            )
        )

    def on_batch_item_finished(self, index: int, result) -> None:
        # Deliberately does not call load_transcript()/_select_queue_row(): with
        # several files queued, every completion used to yank the Transcript
        # Editor to that item's output — discarding whatever the user was
        # reading or editing, with no warning, for a file they never selected.
        # Reviewing a finished item is still one click away (double-click the
        # row, or "Retrieve output").
        output_path, loop_warnings = result
        actual = self._batch_item_index(index)
        output_path = Path(output_path)
        self.batch_items[actual]["status"] = "done"
        self.batch_items[actual]["output"] = output_path
        self.batch_items[actual]["error"] = None
        self.batch_items[actual]["loop_warnings"] = loop_warnings
        self.batch_completed += 1
        self.progress.setValue(self.batch_completed)
        self.refresh_batch_list()
        self.progress_label.setText(
            _("Transcribing queue: {done}/{total} done").format(done=self.batch_completed, total=self.batch_total)
        )

    def on_batch_item_failed(self, index: int, message: str) -> None:
        actual = self._batch_item_index(index)
        self.batch_items[actual]["status"] = "failed"
        self.batch_items[actual]["error"] = message
        self.batch_completed += 1
        self.progress.setValue(self.batch_completed)
        self.refresh_batch_list()
        self._select_queue_row(actual)
        self.append_log(
            _("Queue item failed: {path} :: {error}").format(path=self.batch_items[actual]['path'], error=message)
        )

    def on_batch_finished(self, results) -> None:
        completed = sum(1 for item in self.batch_items if item.get("status") == "done")
        failed = sum(1 for item in self.batch_items if item.get("status") == "failed")
        flagged = [item for item in self.batch_items if item.get("status") == "done" and item.get("loop_warnings")]
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat(_("Done"))
        summary = _("Queue complete: {done} done, {failed} failed").format(done=completed, failed=failed)
        self.progress_label.setText(summary)
        self.append_log(summary)
        informative = _("Completed: {done}\nFailed: {failed}").format(done=completed, failed=failed)
        if self.save_timestamps_checkbox.isChecked() and completed:
            informative += "\n\n" + _(
                "Timestamped output was on: each completed file also has a .csv sidecar next to it."
            )
        if flagged:
            names = ", ".join(Path(item["path"]).name for item in flagged[:5])
            if len(flagged) > 5:
                names += ", " + _("+{count} more").format(count=len(flagged) - 5)
            informative += "\n\n{suggestion} {affected}".format(
                suggestion=self._loop_warning_suggestion_text(len(flagged)),
                affected=_("Affected: {names}.").format(names=names),
            )
        self._show_completion_dialog(
            _("Queue completed"),
            _("Queue transcription complete."),
            informative,
            self.last_batch_output_dir,
            has_loop_warning=bool(flagged),
        )
        self.current_worker = None
        self.current_mode = None
        self.sync_action_controls()

    def on_batch_cancelled(self) -> None:
        self.append_log(_("Batch transcription cancelled."))
        for item in self.batch_items:
            if item.get("status") == "running":
                item["status"] = "cancelled"
        self.refresh_batch_list()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress_label.setText(_("Batch cancelled"))
        self.current_worker = None
        self.current_mode = None
        self.sync_action_controls()

    def retrieve_batch_output(self) -> None:
        row = self.batch_list.currentRow()
        if row < 0 or row >= len(self.batch_items):
            return
        item = self.batch_items[row]
        output = item.get("output")
        if not output:
            QMessageBox.information(self, _("No output"), _("The selected batch item has no completed output yet."))
            return
        output_path = Path(output)
        if not output_path.exists():
            QMessageBox.warning(
                self, _("Missing output"), _("Output file not found:\n{path}").format(path=output_path)
            )
            return
        if self.load_transcript(output_path):
            self.append_log(_("Retrieved batch output: {path}").format(path=output_path))

    def refresh_models(self) -> None:
        self.model_combo.clear()
        items = self.model_manager.available_models()
        medium_index = -1
        for idx, (key, path, source) in enumerate(items):
            display = MODEL_DEFS.get(key).label if key in MODEL_DEFS else key
            self.model_combo.addItem(f"{display} ({_model_source_label(source)})", userData=key)
            if key == "medium":
                medium_index = idx

        if medium_index >= 0:
            self.model_combo.setCurrentIndex(medium_index)

        if not items:
            self.model_combo.addItem(_("click here to download a model"), userData=None)
            self.model_combo.setCurrentIndex(0)

        self.refresh_model_settings_list()
        self.sync_action_controls()

    def current_model_key(self) -> str | None:
        key = self.model_combo.currentData()
        return str(key) if key else None

    def _help_wrapped(self, widget: QWidget, tooltip: str) -> QWidget:
        """Pairs a control with a small hoverable "?" hint carrying the same
        tooltip, so the explanation is discoverable without hovering the
        control itself first."""
        widget.setToolTip(tooltip)
        hint = QLabel("?")
        hint.setObjectName("helpHint")
        hint.setToolTip(tooltip)
        hint.setCursor(Qt.CursorShape.WhatsThisCursor)
        hint.setFixedWidth(16)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wrapper = QWidget()
        row = QHBoxLayout(wrapper)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        row.addWidget(widget, stretch=1)
        row.addWidget(hint)
        return wrapper

    def show_advanced_settings(self) -> None:
        dialog = self._ensure_advanced_settings_dialog()
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _ensure_advanced_settings_dialog(self) -> QDialog:
        if self.advanced_settings_dialog is not None:
            return self.advanced_settings_dialog

        dialog = QDialog(self)
        dialog.setWindowTitle(_("Advanced transcription settings"))
        dialog.setMinimumWidth(440)
        dialog.setObjectName("advancedSettingsDialog")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        intro = QLabel(
            _(
                "These control how the Whisper decoder falls back on difficult audio "
                "(noise, silence, overlapping speech). Hover a \"?\" for details. The "
                "defaults are safe to leave alone."
            )
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        self.disable_context_checkbox = XCheckBox(_("Don't carry text between segments (recommended)"))
        context_tooltip = _(
            "When on, each segment is decoded without using the previous segment's "
            "transcribed text as context. This is what stops a single bad guess "
            "(from noise, silence, or overlapping speech) from being fed back in "
            "and reinforcing itself into a repetition loop that can run for the "
            "rest of the file. Turning it off restores whisper-cli's own default "
            "(full context), which can read more naturally across segment "
            "boundaries on clean audio, at the cost of this loop risk on "
            "difficult audio."
        )
        self.disable_context_checkbox.setChecked(self._settings_bool("advanced/disable_context", True))
        self.disable_context_checkbox.toggled.connect(
            lambda checked: self.settings.setValue("advanced/disable_context", checked)
        )
        context_row = self._help_wrapped(self.disable_context_checkbox, context_tooltip)
        layout.addWidget(context_row)

        form = QFormLayout()
        form.setSpacing(10)

        self.entropy_spin = QDoubleSpinBox()
        self.entropy_spin.setRange(0.0, 10.0)
        self.entropy_spin.setSingleStep(0.1)
        self.entropy_spin.setDecimals(2)
        self.entropy_spin.setValue(self._settings_float("advanced/entropy_threshold", DEFAULT_ENTROPY_THRESHOLD))
        self.entropy_spin.valueChanged.connect(
            lambda value: self.settings.setValue("advanced/entropy_threshold", value)
        )
        form.addRow(
            _("Entropy threshold"),
            self._help_wrapped(
                self.entropy_spin,
                _(
                    "whisper-cli -et, default {default}. If the decoder's output for a "
                    "segment is this uncertain (high entropy) or worse, it retries that "
                    "segment at a higher temperature instead of keeping a low-confidence "
                    "guess. Lower = stricter (retries more often, slower); higher = more "
                    "lenient (keeps more low-confidence guesses)."
                ).format(default=f"{DEFAULT_ENTROPY_THRESHOLD:.2f}"),
            ),
        )

        self.logprob_spin = QDoubleSpinBox()
        self.logprob_spin.setRange(-10.0, 0.0)
        self.logprob_spin.setSingleStep(0.1)
        self.logprob_spin.setDecimals(2)
        self.logprob_spin.setValue(self._settings_float("advanced/logprob_threshold", DEFAULT_LOGPROB_THRESHOLD))
        self.logprob_spin.valueChanged.connect(
            lambda value: self.settings.setValue("advanced/logprob_threshold", value)
        )
        form.addRow(
            _("Log-probability threshold"),
            self._help_wrapped(
                self.logprob_spin,
                _(
                    "whisper-cli -lpt, default {default}. Segments the decoder is this "
                    "unconfident about (or worse) trigger the same higher-temperature "
                    "retry as the entropy threshold above. Closer to 0 = stricter, more "
                    "negative = more lenient."
                ).format(default=f"{DEFAULT_LOGPROB_THRESHOLD:.2f}"),
            ),
        )

        self.no_speech_spin = QDoubleSpinBox()
        self.no_speech_spin.setRange(0.0, 1.0)
        self.no_speech_spin.setSingleStep(0.05)
        self.no_speech_spin.setDecimals(2)
        self.no_speech_spin.setValue(self._settings_float("advanced/no_speech_threshold", DEFAULT_NO_SPEECH_THRESHOLD))
        self.no_speech_spin.valueChanged.connect(
            lambda value: self.settings.setValue("advanced/no_speech_threshold", value)
        )
        form.addRow(
            _("No-speech threshold"),
            self._help_wrapped(
                self.no_speech_spin,
                _(
                    "whisper-cli -nth, default {default}. How confident the decoder must "
                    "be that a stretch is silence/non-speech before it skips "
                    "transcribing it. Lower = skips more aggressively (risk of dropping "
                    "quiet speech); higher = transcribes more borderline audio (risk of "
                    "hallucinated text on real silence)."
                ).format(default=f"{DEFAULT_NO_SPEECH_THRESHOLD:.2f}"),
            ),
        )

        layout.addLayout(form)

        button_row = QHBoxLayout()
        reset_btn = QPushButton(_("Reset to defaults"))
        reset_btn.setProperty("role", "secondary")
        reset_btn.clicked.connect(self._reset_advanced_settings)
        button_row.addWidget(reset_btn)
        button_row.addStretch(1)
        close_btn = QPushButton(_("Close"))
        close_btn.setProperty("role", "primary")
        close_btn.clicked.connect(dialog.accept)
        button_row.addWidget(close_btn)
        layout.addLayout(button_row)

        self.advanced_settings_dialog = dialog
        return dialog

    def _reset_advanced_settings(self) -> None:
        self.disable_context_checkbox.setChecked(True)
        self.entropy_spin.setValue(DEFAULT_ENTROPY_THRESHOLD)
        self.logprob_spin.setValue(DEFAULT_LOGPROB_THRESHOLD)
        self.no_speech_spin.setValue(DEFAULT_NO_SPEECH_THRESHOLD)

    def _advanced_transcription_kwargs(self) -> dict[str, object]:
        """Advanced decode settings to pass into every TranscriptionOptions,
        read from QSettings so they apply whether or not the dialog was ever
        opened this session (or apply after being closed)."""
        return {
            "disable_context": self._settings_bool("advanced/disable_context", True),
            "entropy_threshold": self._settings_float("advanced/entropy_threshold", DEFAULT_ENTROPY_THRESHOLD),
            "logprob_threshold": self._settings_float("advanced/logprob_threshold", DEFAULT_LOGPROB_THRESHOLD),
            "no_speech_threshold": self._settings_float("advanced/no_speech_threshold", DEFAULT_NO_SPEECH_THRESHOLD),
        }

    def show_model_settings(self) -> None:
        dialog = self._ensure_model_settings_dialog()
        self.refresh_model_settings_list()
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def _ensure_model_settings_dialog(self) -> QDialog:
        if self.model_settings_dialog is not None:
            return self.model_settings_dialog

        dialog = QDialog(self)
        dialog.setWindowTitle(_("Settings"))
        dialog.setMinimumWidth(420)
        dialog.setObjectName("settingsDialog")

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        model_box = QGroupBox(_("Model downloads"))
        model_layout = QVBoxLayout(model_box)
        model_layout.setContentsMargins(16, 20, 16, 14)
        model_layout.setSpacing(10)

        self.model_settings_list = QListWidget()
        self.model_settings_list.setMinimumHeight(86)
        self.model_settings_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.model_settings_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.model_settings_list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.model_settings_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.model_settings_list.setWordWrap(False)
        self.model_settings_list.setToolTip(_("Installed and bundled models available for transcription."))
        model_layout.addWidget(self.model_settings_list)

        downloads_widget = QWidget()
        dl_grid = QGridLayout(downloads_widget)
        dl_grid.setContentsMargins(0, 0, 0, 0)
        dl_grid.setHorizontalSpacing(8)
        dl_grid.setVerticalSpacing(8)

        self.download_base_btn = QPushButton("Base")
        self.download_base_btn.setProperty("role", "secondary")
        self.download_base_btn.clicked.connect(lambda: self.download_model("base"))
        self.download_base_btn.setToolTip(_("Download the small base model for faster transcription."))
        dl_grid.addWidget(self.download_base_btn, 0, 0)

        self.download_small_btn = QPushButton("Small")
        self.download_small_btn.setProperty("role", "secondary")
        self.download_small_btn.clicked.connect(lambda: self.download_model("small"))
        self.download_small_btn.setToolTip(_("Download the small multilingual model."))
        dl_grid.addWidget(self.download_small_btn, 0, 1)

        self.download_medium_btn = QPushButton("Medium")
        self.download_medium_btn.setProperty("role", "secondary")
        self.download_medium_btn.clicked.connect(lambda: self.download_model("medium"))
        self.download_medium_btn.setToolTip(_("Download the medium multilingual model."))
        dl_grid.addWidget(self.download_medium_btn, 1, 0)

        self.download_large_btn = QPushButton("Turbo")
        self.download_large_btn.setProperty("role", "secondary")
        self.download_large_btn.clicked.connect(lambda: self.download_model("large-v3-turbo-q5_0"))
        self.download_large_btn.setToolTip(_("Download the large turbo quantized model."))
        dl_grid.addWidget(self.download_large_btn, 1, 1)

        self.download_buttons = [
            self.download_base_btn,
            self.download_small_btn,
            self.download_medium_btn,
            self.download_large_btn,
        ]
        for button in self.download_buttons:
            button.setObjectName("downloadModelButton")
            button.setMinimumWidth(DESIGN_TOKENS["control"]["model_download_min_width"])
        self._sync_button_cursors()

        model_layout.addWidget(downloads_widget)

        self.model_download_progress = QProgressBar()
        self.model_download_progress.setRange(0, 1)
        self.model_download_progress.setValue(0)
        self.model_download_progress.setFormat("")
        self.model_download_progress.setTextVisible(True)
        self.model_download_progress.setToolTip(_("Shows the current model download progress."))
        model_layout.addWidget(self.model_download_progress)

        self.model_download_status_label = QLabel(_("Ready"))
        self.model_download_status_label.setObjectName("modelDownloadStatus")
        self.model_download_status_label.setWordWrap(True)
        self.model_download_status_label.setToolTip(_("Current model download status."))
        model_layout.addWidget(self.model_download_status_label)

        layout.addWidget(model_box)

        close_btn = QPushButton(_("Close"))
        close_btn.setProperty("role", "secondary")
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        self.model_settings_dialog = dialog
        self._set_download_controls_enabled(self.current_worker is None)
        self._apply_theme()
        return dialog

    def refresh_model_settings_list(self) -> None:
        if self.model_settings_list is None:
            return

        self.model_settings_list.clear()
        items = self.model_manager.available_models()
        if not items:
            item = QListWidgetItem(_("No model installed"))
            item.setToolTip(_("No model installed"))
            self.model_settings_list.addItem(item)
            return

        for key, path, source in items:
            display = MODEL_DEFS.get(key).label if key in MODEL_DEFS else key
            text = f"{display} - {_model_source_label(source)} - {path.name}"
            item = QListWidgetItem(text)
            item.setToolTip(text)
            self.model_settings_list.addItem(item)

    def set_model_download_status(self, text: str, percent: int | None = 0) -> None:
        if self.model_download_status_label is not None:
            self.model_download_status_label.setText(text)

        if self.model_download_progress is None:
            return

        if percent is None:
            self.model_download_progress.setRange(0, 0)
            self.model_download_progress.setFormat("")
            return

        value = max(0, min(100, percent))
        self.model_download_progress.setRange(0, 100)
        self.model_download_progress.setValue(value)
        self.model_download_progress.setFormat(_("Done") if value == 100 else f"{value}%")

    def ensure_default_model_available(self, force: bool = False) -> None:
        if self.current_model_key() is not None or self.current_worker is not None:
            return
        if self.auto_model_prompted and not force:
            return

        self.auto_model_prompted = True
        self.progress_label.setText(_("Download a model from Settings before transcribing."))
        action = self._prompt_model_download()
        if action == "download":
            self.show_model_settings()
            self.download_model(DEFAULT_DOWNLOAD_MODEL_KEY)
            return
        if action == "settings":
            self.show_model_settings()

    def _prompt_model_download(self) -> str:
        model = self.model_manager.default_download_model()
        prompt = QMessageBox(self)
        prompt.setIcon(QMessageBox.Icon.Question)
        prompt.setWindowTitle(_("Model required"))
        prompt.setText(_("No transcription model is installed."))
        prompt.setInformativeText(
            _("Download {model} ({size}) now, or choose a different model in Settings.").format(
                model=model.label, size=model.size_label
            )
        )
        download_button = prompt.addButton(
            _("Download {model}").format(model=model.label),
            QMessageBox.ButtonRole.AcceptRole,
        )
        settings_button = prompt.addButton(
            _("Choose model..."),
            QMessageBox.ButtonRole.ActionRole,
        )
        prompt.addButton(QMessageBox.StandardButton.Cancel)
        prompt.setDefaultButton(download_button)
        _fit_message_box_buttons(prompt)
        prompt.exec()

        clicked = prompt.clickedButton()
        if clicked == download_button:
            return "download"
        if clicked == settings_button:
            return "settings"
        return "cancel"

    def append_log(self, text: str) -> None:
        scroll_bar = self.log.verticalScrollBar()
        previous_scroll = scroll_bar.value()
        self.log.appendPlainText(text)
        if self.log_auto_scroll:
            scroll_bar.setValue(scroll_bar.maximum())
        else:
            scroll_bar.setValue(previous_scroll)

    def set_log_auto_scroll(self, enabled: bool) -> None:
        self.log_auto_scroll = enabled
        self.settings.setValue("log/auto_scroll", enabled)
        if enabled:
            scroll_bar = self.log.verticalScrollBar()
            scroll_bar.setValue(scroll_bar.maximum())

    def start_transcription(self) -> None:
        row = self.batch_list.currentRow()
        if not 0 <= row < len(self.batch_items):
            QMessageBox.warning(self, _("Missing file"), _("Pick a file first."))
            return

        model_key = self.current_model_key()
        if model_key is None:
            self.ensure_default_model_available(force=True)
            return

        try:
            model_file = self.model_manager.resolve_model_path(model_key)
        except Exception as exc:
            QMessageBox.critical(self, _("Model error"), str(exc))
            return

        output_dir = self._choose_output_dir(_("Select output folder"))
        if not output_dir:
            return

        self.progress_label.setText(_("Preparing transcription..."))

        self.current_single_index = row
        item = self.batch_items[row]
        item["status"] = "running"
        item["error"] = None
        self.refresh_batch_list()
        self._select_queue_row(self.current_single_index)

        opts = TranscriptionOptions(
            input_file=Path(item["path"]),
            model_file=model_file,
            language=self.source_language_combo.currentData() or "auto",
            output_format=self.output_combo.currentText(),
            target_language=self.target_language_combo.currentData() or "as_source",
            save_timestamps=self.save_timestamps_checkbox.isChecked(),
            output_dir=output_dir,
            **self._advanced_transcription_kwargs(),
        )
        self.progress.setRange(0, 0)
        self.progress.setFormat("")
        self.append_log(_("Starting transcription..."))
        try:
            worker = TranscribeWorker(opts)
        except OSError as exc:
            self.on_worker_error(str(exc))
            return
        worker.signals.log.connect(self.append_log)
        worker.signals.error.connect(self.on_worker_error)
        worker.signals.finished.connect(self.on_transcription_finished)
        worker.signals.cancelled.connect(self.on_transcription_cancelled)
        self.current_worker = worker
        self.current_mode = "single"
        self.sync_action_controls()
        self.thread_pool.start(worker)

    def on_transcription_finished(self, result) -> None:
        output_path, loop_warnings = result
        output_path = Path(output_path)
        if self.current_single_index is not None and 0 <= self.current_single_index < len(self.batch_items):
            item = self.batch_items[self.current_single_index]
            item["status"] = "done"
            item["output"] = output_path
            item["error"] = None
            item["loop_warnings"] = loop_warnings
            self.refresh_batch_list()
        self.current_single_index = None
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat(_("Done"))
        self.progress_label.setText(_("Transcription complete"))
        self.append_log(_("Done: {path}").format(path=output_path))
        self.load_transcript(output_path)
        self._show_completion_dialog(
            _("Completed"),
            _("Transcription complete."),
            self._output_summary_text(output_path, loop_warnings),
            output_path.parent,
            has_loop_warning=bool(loop_warnings),
        )
        self.current_worker = None
        self.current_mode = None
        self.sync_action_controls()

    def on_worker_error(self, message: str) -> None:
        if self.current_single_index is not None and 0 <= self.current_single_index < len(self.batch_items):
            item = self.batch_items[self.current_single_index]
            item["status"] = "failed"
            item["error"] = message
            self.refresh_batch_list()
        self.current_single_index = None
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress_label.setText(_("Stopped"))
        self.append_log(_("ERROR: {message}").format(message=message))
        QMessageBox.critical(self, _("Error"), message)
        self.current_worker = None
        self.current_mode = None
        self.sync_action_controls()

    def _choose_output_dir(self, caption: str) -> str:
        # Use the native macOS panel: it conforms to the system look, and it is
        # the only chooser that lists cloud / File-Provider folders (e.g. kDrive,
        # OneDrive) — Qt's own dialog cannot enumerate those. Pass empty options
        # (i.e. NOT ShowDirsOnly): on recent macOS, ShowDirsOnly greys out folders
        # so nothing can be selected. Without it, files show greyed and folders
        # stay selectable. The last folder is remembered between runs.
        start_dir = str(self.settings.value("output/last_dir", "") or Path.home())
        output_dir = QFileDialog.getExistingDirectory(
            self,
            caption,
            start_dir,
            QFileDialog.Option(0),
        )
        if output_dir:
            self.settings.setValue("output/last_dir", output_dir)
        return output_dir

    def open_outputs(self) -> None:
        # _choose_output_dir() persists every folder the user actually picks to
        # "output/last_dir" — that is where transcriptions really get written,
        # not the app's internal default outputs_dir(). Opening outputs_dir()
        # unconditionally showed the wrong (usually empty) folder whenever the
        # user had picked a different destination, which is the normal case.
        last_dir = self.settings.value("output/last_dir", "")
        target = Path(last_dir) if last_dir else outputs_dir()
        if not target.exists():
            target = outputs_dir()
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))

    def _output_summary_text(self, output_path: Path, loop_warnings: list[str] | None = None) -> str:
        # Timestamped output also writes a same-named .csv sidecar (see the
        # "Timestamped output" tooltip) — surface it here, not just in the log
        # panel, so a second file in the output folder isn't a mystery.
        lines = [_("Output saved to:\n{path}").format(path=output_path)]
        sidecar = output_path.with_suffix(".csv")
        if sidecar.exists():
            lines.append(_("Timestamp sidecar (CSV) also saved:\n{path}").format(path=sidecar))
        if loop_warnings:
            detail = "\n".join(f"  - {w}" for w in loop_warnings[:5])
            if len(loop_warnings) > 5:
                detail += "\n  - " + _("+{count} more").format(count=len(loop_warnings) - 5)
            lines.append(f"{self._loop_warning_suggestion_text(len(loop_warnings))}\n{detail}")
        return "\n\n".join(lines)

    @staticmethod
    def _loop_warning_suggestion_text(count: int) -> str:
        if count == 1:
            headline = _("⚠ Possible transcription loop detected in {count} spot")
        else:
            headline = _("⚠ Possible transcription loops detected in {count} spots")
        return headline.format(count=count) + " — " + _(
            "the decoder may have "
            "repeated itself instead of transcribing real speech there. Double-check those ranges against "
            "the source audio. If this keeps happening on this kind of recording, try Settings → Advanced "
            "transcription settings: lower the entropy/log-probability thresholds for a stricter retry, and "
            "make sure \"Don't carry text between segments\" stays on."
        )

    def _show_completion_dialog(
        self,
        title: str,
        text: str,
        informative: str,
        folder: Path | None,
        has_loop_warning: bool = False,
    ) -> None:
        """Completion modal with a direct "Open output folder" shortcut, plus a
        shortcut into Advanced settings when a transcription loop was flagged."""
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Warning if has_loop_warning else QMessageBox.Icon.Information)
        box.setWindowTitle(title)
        box.setText(text)
        if informative:
            box.setInformativeText(informative)
        open_btn = None
        if folder is not None:
            open_btn = box.addButton(_("Open output folder"), QMessageBox.ButtonRole.ActionRole)
        advanced_btn = None
        if has_loop_warning:
            advanced_btn = box.addButton(_("Advanced settings..."), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Ok)
        box.setDefaultButton(QMessageBox.StandardButton.Ok)
        _fit_message_box_buttons(box)
        box.exec()
        clicked = box.clickedButton()
        if open_btn is not None and clicked is open_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
        elif advanced_btn is not None and clicked is advanced_btn:
            self.show_advanced_settings()

    def _clear_media(self) -> None:
        self.media_player.stop()
        self.media_player.setSource(QUrl())
        self.media_loaded = False
        self.media_slider.setRange(0, 0)
        self.media_slider.setValue(0)
        self.position_label.setText("00:00")
        self.duration_label.setText("00:00")
        self.play_pause_btn.setText(_("Play"))
        self.play_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))

    def load_media(self, path: Path) -> None:
        self.media_player.stop()
        self.media_player.setSource(QUrl.fromLocalFile(str(path)))
        self.media_slider.setValue(0)
        self.media_loaded = True
        self.play_pause_btn.setText(_("Play"))
        self.play_pause_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.position_label.setText("00:00")
        self.duration_label.setText("00:00")
        self.sync_action_controls()

    def toggle_playback(self) -> None:
        if self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.media_player.pause()
            return
        self.media_player.play()

    def stop_media(self) -> None:
        self.media_player.stop()
        self.media_slider.setValue(0)

    def seek_media(self, position: int) -> None:
        self.media_player.setPosition(position)

    def on_media_duration_changed(self, duration: int) -> None:
        self.media_slider.setRange(0, max(0, duration))
        self.duration_label.setText(_format_milliseconds(duration))

    def on_media_position_changed(self, position: int) -> None:
        if not self.media_slider.isSliderDown():
            self.media_slider.setValue(position)
        self.position_label.setText(_format_milliseconds(position))

    def on_playback_state_changed(self, state) -> None:
        is_playing = state == QMediaPlayer.PlaybackState.PlayingState
        self.play_pause_btn.setText(_("Pause") if is_playing else _("Play"))
        icon = QStyle.StandardPixmap.SP_MediaPause if is_playing else QStyle.StandardPixmap.SP_MediaPlay
        self.play_pause_btn.setIcon(self.style().standardIcon(icon))
        self.sync_action_controls()

    def on_media_error(self, error, message: str) -> None:
        if error == QMediaPlayer.Error.NoError:
            return
        self.append_log(_("MEDIA ERROR: {message}").format(message=message or error))

    def open_transcript_file(self) -> None:
        file_path, _selected_filter = QFileDialog.getOpenFileName(
            self,
            _("Open transcript"),
            str(outputs_dir()),
            "{transcripts} (*.txt *.srt *.vtt);;{all} (*.*)".format(
                transcripts=_("Transcript files"), all=_("All files")
            ),
        )
        if file_path:
            self.load_transcript(Path(file_path))

    def _editor_changed(self, modified: bool) -> None:
        if self.current_transcript_path is not None:
            self.transcript_label.setText(self.current_transcript_path.name + (" *" if modified else ""))
            self.transcript_label.setToolTip(str(self.current_transcript_path))
        else:
            self.transcript_label.setToolTip("")
        self.sync_action_controls()

    def _confirm_editor_change(self) -> bool:
        if not self.transcript_editor.document().isModified():
            return True
        buttons = QMessageBox.StandardButton
        choice = QMessageBox.warning(
            self, _("Unsaved changes"), _("Save changes to the current transcript?"),
            buttons.Save | buttons.Discard | buttons.Cancel, buttons.Cancel,
        )
        if choice == buttons.Save:
            return self._write_transcript()
        return choice == buttons.Discard

    def closeEvent(self, event) -> None:
        if self.current_worker is not None:
            event.ignore()
            if self.current_mode not in {"single", "batch"}:
                QMessageBox.information(self, _("Please wait"), _("Another operation is in progress. Try again when it finishes."))
                return
            if self._close_after_stop:
                return
            buttons = QMessageBox.StandardButton
            worker = self.current_worker
            choice = QMessageBox.question(
                self, _("Transcription"), _("Stop transcription and close?"),
                buttons.Yes | buttons.No, buttons.No,
            )
            if choice == buttons.Yes and self.current_worker is worker:
                self._close_after_stop = True
                self.stop_transcription()
            return
        if not self._confirm_editor_change():
            event.ignore()
            return
        super().closeEvent(event)

    def load_transcript(self, path: Path) -> bool:
        if not self._confirm_editor_change():
            return False
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            QMessageBox.critical(
                self, _("Transcript error"), _("Could not open transcript:\n{error}").format(error=exc)
            )
            return False

        self.current_transcript_path = path
        self.transcript_editor.setPlainText(text)
        self.transcript_editor.setEnabled(True)
        self.transcript_editor.document().setModified(False)
        self._editor_changed(False)
        self.append_log(_("Transcript loaded: {path}").format(path=path))
        return True

    def save_transcript(self) -> None:
        if not self.current_transcript_path:
            QMessageBox.warning(self, _("Missing transcript"), _("Open a transcript before saving."))
            return

        confirmation = QMessageBox(self)
        confirmation.setIcon(QMessageBox.Icon.Warning)
        confirmation.setWindowTitle(_("Overwrite transcript?"))
        confirmation.setText(_("Save changes will overwrite the existing transcript file."))
        confirmation.setInformativeText(
            f"{self.current_transcript_path}\n\n" + _("Do you want to continue?")
        )
        overwrite_button = confirmation.addButton(
            _("Overwrite"),
            QMessageBox.ButtonRole.AcceptRole,
        )
        confirmation.addButton(QMessageBox.StandardButton.Cancel)
        confirmation.setDefaultButton(QMessageBox.StandardButton.Cancel)
        _fit_message_box_buttons(confirmation)
        confirmation.exec()

        if confirmation.clickedButton() != overwrite_button:
            self.append_log(_("Transcript save cancelled."))
            return

        self._write_transcript()

    def _write_transcript(self) -> bool:
        if self.current_transcript_path is None:
            return False
        target = QSaveFile(str(self.current_transcript_path))
        try:
            data = self.transcript_editor.toPlainText().encode("utf-8")
            if not target.open(QIODevice.OpenModeFlag.WriteOnly):
                raise OSError(target.errorString())
            if target.write(data) != len(data) or not target.commit():
                raise OSError(target.errorString())
        except (OSError, UnicodeError) as exc:
            QMessageBox.critical(self, _("Save error"), _("Could not save transcript:\n{error}").format(error=exc))
            return False

        self.transcript_editor.document().setModified(False)
        self.append_log(_("Transcript saved: {path}").format(path=self.current_transcript_path))
        self.progress_label.setText(
            _("Saved transcript: {name}").format(name=self.current_transcript_path.name)
        )

        return True

    def download_model(self, model_key: str) -> None:
        if self.current_worker is not None:
            return
        model = MODEL_DEFS.get(model_key)
        label = model.label if model else model_key
        self.set_model_download_status(_("Preparing download: {model}").format(model=label), 0)
        self.download_started_at = time.monotonic()
        self.active_download_model_key = model_key
        worker = DownloadModelWorker(model_key, self.model_manager)
        worker.signals.progress.connect(self.on_download_progress)
        worker.signals.error.connect(self.on_download_error)
        worker.signals.finished.connect(self.on_download_finished)
        self.current_worker = worker
        self.current_mode = "download"
        self.sync_action_controls()
        self.thread_pool.start(worker)

    def on_download_progress(self, done: int, total: int) -> None:
        key = self.active_download_model_key
        label = MODEL_DEFS[key].label if key in MODEL_DEFS else (key or _("model"))
        elapsed = max(time.monotonic() - self.download_started_at, 0.001)
        speed = done / elapsed

        if total <= 0:
            self.set_model_download_status(
                _("Downloading {model}: {done} downloaded at {speed}/s").format(
                    model=label, done=_format_bytes(done), speed=_format_bytes(speed)
                ),
                None,
            )
            return

        percent = max(0, min(100, int(done * 100 / total)))
        self.set_model_download_status(
            _("Downloading {model}: {done} / {total} at {speed}/s").format(
                model=label, done=_format_bytes(done), total=_format_bytes(total), speed=_format_bytes(speed)
            ),
            percent,
        )

    def on_download_finished(self, path) -> None:
        self.set_model_download_status(_("Download complete: {name}").format(name=Path(path).name), 100)
        self.refresh_models()
        self.current_worker = None
        self.current_mode = None
        self.active_download_model_key = None
        self.sync_action_controls()

    def on_download_error(self, message: str) -> None:
        self.set_model_download_status(_("Download failed: {error}").format(error=message), 0)
        QMessageBox.critical(self, _("Download error"), message)
        self.current_worker = None
        self.current_mode = None
        self.active_download_model_key = None
        self.sync_action_controls()

    def stop_transcription(self):
        if self.current_mode not in {"single", "batch"}:
            return
        self.append_log(_("Stop requested by user..."))
        worker = getattr(self, "current_worker", None)
        if worker is not None:
            try:
                worker.cancel()
            except Exception as exc:
                self.append_log(_("Stop failed: {error}").format(error=exc))

    def on_transcription_cancelled(self):
        self.append_log(_("Transcription cancelled."))
        if self.current_single_index is not None and 0 <= self.current_single_index < len(self.batch_items):
            # Return the file to the queue so it can be retried.
            self.batch_items[self.current_single_index]["status"] = "queued"
            self.refresh_batch_list()
        self.current_single_index = None
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress_label.setText(_("Cancelled"))
        self.current_worker = None
        self.current_mode = None
        self.sync_action_controls()

    def check_engine_updates(self, manual: bool = False) -> None:
        if self.current_worker is not None:
            if manual:
                QMessageBox.information(
                    self,
                    _("Please wait"),
                    _("Another operation is in progress. Try again when it finishes."),
                )
            return
        if not manual and self.engine_update_prompted:
            return
        self.append_log(_("Checking for Whisper engine updates..."))
        worker = EngineUpdateCheckWorker()
        worker.signals.log.connect(self.append_log)
        worker.signals.finished.connect(lambda info: self.on_engine_check_finished(info, manual))
        self._engine_check_worker = worker
        self.thread_pool.start(worker)

    def on_engine_check_finished(self, info, manual: bool) -> None:
        self.engine_update_prompted = True
        self._engine_check_worker = None
        if not info:
            self.append_log(
                _("Whisper engine is up to date ({version}).").format(
                    version=engine_manager.installed_engine_version()
                )
            )
            if manual:
                QMessageBox.information(
                    self,
                    _("Whisper engine"),
                    _("You already have the latest engine ({version}).").format(
                        version=engine_manager.installed_engine_version()
                    ),
                )
            return
        self.append_log(_("Whisper engine update available: {version}").format(version=info.get('version')))
        if self.current_worker is not None:
            self.append_log(_("Engine update available, but skipped because the app is busy."))
            return
        self.prompt_engine_update(info)

    def prompt_engine_update(self, info: dict) -> None:
        version = info.get("version", "?")
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(_("Whisper engine update"))
        box.setText(_("A new Whisper engine ({version}) is available.").format(version=version))
        box.setInformativeText(
            _(
                "Updating will download the required components and replace the engine "
                "used for transcription. Your models and transcripts are not affected.\n\n"
                "Update now?"
            )
        )
        update_btn = box.addButton(_("Update now"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(_("Later"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(update_btn)
        _fit_message_box_buttons(box)
        box.exec()
        if box.clickedButton() is update_btn:
            self.start_engine_update(info)
        else:
            self.append_log(_("Engine update postponed by user."))

    def start_engine_update(self, info: dict) -> None:
        version = info.get("version", "?")
        worker = EngineUpdateWorker(info)
        worker.signals.log.connect(self.append_log)
        worker.signals.progress.connect(self.on_engine_update_progress)
        worker.signals.finished.connect(self.on_engine_update_finished)
        worker.signals.error.connect(self.on_engine_update_error)
        self.current_worker = worker
        self.current_mode = "engine"
        self.progress.setRange(0, 0)
        self.progress.setFormat("")
        downloading = _("Downloading Whisper engine {version}...").format(version=version)
        self.progress_label.setText(downloading)
        self.append_log(downloading)
        self.sync_action_controls()
        self.thread_pool.start(worker)

    def on_engine_update_progress(self, done: int, total: int) -> None:
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(done)
            self.progress.setFormat("%p%")
            self.progress_label.setText(
                _("Downloading Whisper engine: {done} / {total}").format(
                    done=_format_bytes(done), total=_format_bytes(total)
                )
            )
        else:
            self.progress.setRange(0, 0)

    def on_engine_update_finished(self, version) -> None:
        self.current_worker = None
        self.current_mode = None
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat(_("Done"))
        updated = _("Whisper engine updated to {version}").format(version=version)
        self.progress_label.setText(updated)
        self.append_log(updated)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(_("Engine updated"))
        box.setText(_("Whisper engine updated to {version}.").format(version=version))
        box.setInformativeText(_("It will be used for the next transcription."))
        box.addButton(QMessageBox.StandardButton.Ok)
        _fit_message_box_buttons(box)
        box.exec()
        self.sync_action_controls()

    def on_engine_update_error(self, message: str) -> None:
        self.current_worker = None
        self.current_mode = None
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress_label.setText(_("Engine update failed"))
        self.append_log(_("ENGINE UPDATE ERROR: {message}").format(message=message))
        QMessageBox.critical(self, _("Engine update failed"), message)
        self.sync_action_controls()

    def check_model_updates(self, manual: bool = False) -> None:
        if self.current_worker is not None:
            if manual:
                QMessageBox.information(
                    self,
                    _("Please wait"),
                    _("Another operation is in progress. Try again when it finishes."),
                )
            return
        if not manual and self.model_update_prompted:
            return
        self.append_log(_("Checking for model updates..."))
        worker = ModelUpdateCheckWorker(self.model_manager)
        worker.signals.log.connect(self.append_log)
        worker.signals.finished.connect(lambda updates: self.on_model_check_finished(updates, manual))
        self._model_check_worker = worker
        self.thread_pool.start(worker)

    def on_model_check_finished(self, updates, manual: bool) -> None:
        self.model_update_prompted = True
        self._model_check_worker = None
        if not updates:
            self.append_log(_("Models are up to date."))
            if manual:
                QMessageBox.information(self, _("Models"), _("Your installed models are up to date."))
            return
        self.append_log(
            _("Model update available: {names}").format(names=", ".join(m.label for m in updates))
        )
        if self.current_worker is not None:
            self.append_log(_("Model update available, but skipped because the app is busy."))
            return
        self.prompt_model_update(updates)

    def prompt_model_update(self, updates: list) -> None:
        names = ", ".join(m.label for m in updates)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(_("Model update"))
        box.setText(_("An updated version is available for: {names}.").format(names=names))
        box.setInformativeText(
            _(
                "Updating re-downloads the model file(s) and verifies them by checksum. "
                "This can be a large download.\n\nUpdate now?"
            )
        )
        update_btn = box.addButton(_("Update now"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(_("Later"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(update_btn)
        _fit_message_box_buttons(box)
        box.exec()
        if box.clickedButton() is update_btn:
            self.start_model_update(updates)
        else:
            self.append_log(_("Model update postponed by user."))

    def start_model_update(self, updates: list) -> None:
        worker = ModelUpdateWorker(self.model_manager, updates)
        worker.signals.log.connect(self.append_log)
        worker.signals.progress.connect(self.on_model_update_progress)
        worker.signals.finished.connect(self.on_model_update_finished)
        worker.signals.error.connect(self.on_model_update_error)
        self.current_worker = worker
        self.current_mode = "modeldl"
        self.progress.setRange(0, 0)
        self.progress.setFormat("")
        self.progress_label.setText(_("Updating model(s)..."))
        self.append_log(_("Updating model(s)..."))
        self.sync_action_controls()
        self.thread_pool.start(worker)

    def on_model_update_progress(self, done: int, total: int) -> None:
        if total > 0:
            self.progress.setRange(0, total)
            self.progress.setValue(done)
            self.progress.setFormat("%p%")
            self.progress_label.setText(
                _("Updating model: {done} / {total}").format(
                    done=_format_bytes(done), total=_format_bytes(total)
                )
            )
        else:
            self.progress.setRange(0, 0)

    def on_model_update_finished(self, keys) -> None:
        self.current_worker = None
        self.current_mode = None
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat(_("Done"))
        self.progress_label.setText(_("Model(s) updated"))
        self.append_log(_("Model(s) updated: {names}").format(names=', '.join(keys)))
        self.refresh_models()
        QMessageBox.information(self, _("Models updated"), _("The selected model(s) were updated."))
        self.sync_action_controls()

    def on_model_update_error(self, message: str) -> None:
        self.current_worker = None
        self.current_mode = None
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")
        self.progress_label.setText(_("Model update failed"))
        self.append_log(_("MODEL UPDATE ERROR: {message}").format(message=message))
        QMessageBox.critical(self, _("Model update failed"), message)
        self.sync_action_controls()

    def show_security_help(self) -> None:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(_("macOS security & permissions"))
        box.setText(_("Allowing Transcriber-LP and its Whisper engine on macOS"))
        box.setInformativeText(_(
            "Usually you don't need to change anything — the app and the "
            "downloaded engine run without prompts. These steps are only for the "
            "rare cases below.\n\n"
            "If macOS blocks the app or the downloaded Whisper engine "
            '("cannot be opened because the developer cannot be verified"), '
            "allow it once:\n\n"
            "1. Open the Apple menu  > System Settings.\n"
            "2. Go to Privacy & Security.\n"
            "3. Scroll down to the Security section.\n"
            "4. Next to the message about Transcriber-LP (or \"whisper-cli\") being "
            "blocked, click \"Open Anyway\".\n"
            "5. Confirm with \"Open\" and your password or Touch ID if asked.\n\n"
            "To read or write files in protected locations (Desktop, Documents, "
            "Downloads, iCloud or kDrive):\n"
            "1. System Settings > Privacy & Security > Files and Folders "
            "(or Full Disk Access).\n"
            "2. Enable access for Transcriber-LP.\n\n"
            "Use the button below to jump straight to Privacy & Security."
        ))
        open_btn = box.addButton(_("Open Privacy & Security"), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Close)
        _fit_message_box_buttons(box)
        box.exec()
        if box.clickedButton() is open_btn:
            QDesktopServices.openUrl(
                QUrl("x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension")
            )

    def show_help(self) -> None:
        QMessageBox.information(self, _("User Manual"), manual_text())

    def show_open_source_notices(self) -> None:
        # The third-party notice is legal attribution text: kept in English.
        QMessageBox.information(self, _("Open-source licenses"), THIRD_PARTY_NOTICE_TEXT)

    def show_about(self) -> None:
        QMessageBox.information(
            self,
            _("About Transcriber-LP"),
            f"Transcriber-LP {APP_VERSION}\n\n"
            + _(
                "Offline desktop transcription and review app for macOS.\n"
                "Versioning follows semantic versioning from the first tracked public-ready baseline."
            ),
        )

    def choose_language(self, language: str) -> None:
        """Save the UI language for the next launch and offer to restart now."""
        code = normalize_language(language)
        self.settings.setValue(LANGUAGE_SETTINGS_KEY, code)
        self.settings.sync()
        action = getattr(self, "language_action_by_code", {}).get(code)
        if action is not None:
            action.setChecked(True)
        if code == current_language():
            # Back to the language already in use: nothing to restart.
            return
        if self._prompt_language_restart():
            self.restart_application()

    def _prompt_language_restart(self) -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Information)
        box.setWindowTitle(_("Language"))
        box.setText(_("The new language will be applied when Transcriber-LP restarts."))
        if self.current_worker is not None:
            # Restarting now would interrupt the running operation.
            box.setInformativeText(
                _("An operation is in progress, so the app will not restart now. The new language will be used the next time you open Transcriber-LP.")
            )
            box.addButton(QMessageBox.StandardButton.Ok)
            _fit_message_box_buttons(box)
            box.exec()
            return False
        restart_btn = box.addButton(_("Restart now"), QMessageBox.ButtonRole.AcceptRole)
        box.addButton(_("Later"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(restart_btn)
        _fit_message_box_buttons(box)
        box.exec()
        return box.clickedButton() is restart_btn

    def restart_application(self) -> None:
        if self.current_worker is not None or not self._confirm_editor_change():
            return
        command = restart_command()
        if command is None or not launch_detached(command):
            QMessageBox.information(
                self,
                _("Language"),
                _("Transcriber-LP could not restart automatically. Quit and reopen the app to use the new language."),
            )
            return
        self.transcript_editor.document().setModified(False)
        self.close()
        app = QApplication.instance()
        if app is not None:
            app.quit()

    def _settings_bool(self, key: str, default: bool) -> bool:
        value = self.settings.value(key, default)
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() not in {"0", "false", "no", "off"}

    def _settings_float(self, key: str, default: float) -> float:
        value = self.settings.value(key, default)
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    def _configure_combo(self, combo: QComboBox) -> None:
        control = DESIGN_TOKENS["control"]
        combo.setCursor(Qt.CursorShape.PointingHandCursor)
        combo.setMinimumHeight(control["min_height"])
        combo.setMinimumWidth(control["combo_min_width"])
        combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        combo.setMaxVisibleItems(10)
        combo.setFrame(False)
        combo.view().setCursor(Qt.CursorShape.PointingHandCursor)
        combo.view().setMouseTracking(True)
        combo.view().viewport().setMouseTracking(True)
        combo.view().viewport().setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        combo.view().setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        combo.view().setFrameShape(QFrame.Shape.NoFrame)
        combo.view().setLineWidth(0)
        combo.view().setMidLineWidth(0)
        combo.view().setUniformItemSizes(True)
        combo.view().setMinimumWidth(control["combo_min_width"])
        combo.view().entered.connect(combo.view().setCurrentIndex)
        hover_filter = ComboPopupHoverFilter(combo.view())
        combo.view().viewport().installEventFilter(hover_filter)
        combo._transcriber_hover_filter = hover_filter
        combo.view().setItemDelegate(ComboItemDelegate(combo.view()))
        if combo not in getattr(self, "styled_combos", []):
            self.styled_combos.append(combo)
        if hasattr(combo.view(), "setSpacing"):
            combo.view().setSpacing(2)

    def _set_download_controls_enabled(self, enabled: bool) -> None:
        for button in getattr(self, "download_buttons", []):
            button.setEnabled(enabled)

    def _sync_button_cursors(self) -> None:
        for button in self.findChildren(QPushButton):
            cursor = Qt.CursorShape.PointingHandCursor if button.isEnabled() else Qt.CursorShape.ArrowCursor
            button.setCursor(cursor)

    def set_theme(self, theme_name: str, persist: bool = True) -> None:
        if theme_name not in THEME_PALETTES:
            theme_name = "light"

        self.theme_name = theme_name
        if persist:
            self.settings.setValue("appearance/theme", theme_name)

        self._sync_theme_actions()
        self._apply_theme()

    def _sync_theme_actions(self) -> None:
        if hasattr(self, "light_theme_action"):
            self.light_theme_action.setChecked(self.theme_name == "light")
        if hasattr(self, "dark_theme_action"):
            self.dark_theme_action.setChecked(self.theme_name == "dark")

    def _sync_combo_item_delegates(self, colors: dict[str, str]) -> None:
        for combo in getattr(self, "styled_combos", []):
            combo.setProperty("chevronColor", colors["arrow"])
            combo.update()
            delegate = combo.view().itemDelegate()
            if isinstance(delegate, ComboItemDelegate):
                delegate.set_colors(
                    hover_bg=colors["list_hover_bg"],
                    hover_text=colors["list_hover_text"],
                    text=colors["input_text"],
                )
                combo.view().viewport().update()
            popup_delegate = getattr(combo, "_popup_delegate", None)
            if isinstance(popup_delegate, ComboPopupListDelegate):
                popup_delegate.set_colors(
                    hover_bg=colors["list_hover_bg"],
                    hover_text=colors["list_hover_text"],
                    text=colors["input_text"],
                    check=colors["arrow"],
                )
                if getattr(combo, "_popup_list", None) is not None:
                    combo._popup_list.viewport().update()

    def _apply_theme(self) -> None:
        c = THEME_PALETTES[self.theme_name]
        radius = DESIGN_TOKENS["radius"]
        control = DESIGN_TOKENS["control"]
        self._sync_combo_item_delegates(c)

        def block(selector: str, body: str) -> str:
            return f"{selector} {{\n{body}\n}}\n"

        self.setStyleSheet(
            "\n".join(
                [
                    block("QMainWindow", f"background: {c['app_bg']};"),
                    block(
                        "QWidget#appRoot",
                        "\n".join(
                            [
                                f"background: {c['app_bg']};",
                                f"color: {c['root_text']};",
                                'font-family: "Inter", "SF Pro Text", "Segoe UI", sans-serif;',
                                "font-size: 13px;",
                            ]
                        ),
                    ),
                    block(
                        "QMenuBar",
                        "\n".join(
                            [
                                f"background: {c['menu_bg']};",
                                f"color: {c['menu_text']};",
                                "border: none;",
                                "padding: 4px 8px;",
                            ]
                        ),
                    ),
                    block("QMenuBar::item", "border-radius: 6px;\npadding: 6px 10px;"),
                    block("QMenuBar::item:selected", f"background: {c['menu_hover']};"),
                    block(
                        "QMenu",
                        "\n".join(
                            [
                                f"background: {c['menu_panel']};",
                                f"color: {c['root_text']};",
                                f"border: 1px solid {c['menu_border']};",
                                f"border-radius: {radius['menu']}px;",
                                "padding: 6px;",
                            ]
                        ),
                    ),
                    block("QMenu::item", "border-radius: 6px;\npadding: 7px 24px 7px 10px;"),
                    block("QMenu::item:selected", f"background: {c['menu_hover']};"),
                    block("QLabel", f"color: {c['label']};"),
                    block(
                        "QLabel#appTitle",
                        "\n".join(
                            [
                                f"color: {c['title']};",
                                "font-size: 24px;",
                                "font-weight: 700;",
                                "letter-spacing: 0;",
                            ]
                        ),
                    ),
                    block(
                        "QLabel#progressLabel,\nQLabel#modelDownloadStatus",
                        "\n".join(
                            [
                                f"color: {c['status_text']};",
                                f"background: {c['status_bg']};",
                                f"border: 1px solid {c['status_border']};",
                                "border-radius: 8px;",
                                "padding: 7px 10px;",
                            ]
                        ),
                    ),
                    block(
                        "QLabel#sectionTitle",
                        f"color: {c['section_title']};\nfont-size: 15px;\nfont-weight: 700;",
                    ),
                    block(
                        "QLabel#dropOverlay",
                        "\n".join(
                            [
                                f"color: {c['drop_text']};",
                                f"background: {_hex_to_rgba(c['drop_hover_bg'], 0.93)};",
                                f"border: 3px dashed {c['drop_hover_border']};",
                                "border-radius: 16px;",
                                "padding: 18px;",
                                "font-size: 22px;",
                                "font-weight: 800;",
                            ]
                        ),
                    ),
                    block(
                        "QGroupBox",
                        "\n".join(
                            [
                                f"color: {c['group_text']};",
                                f"background: {c['group_bg']};",
                                f"border: 1px solid {c['group_border']};",
                                "border-radius: 10px;",
                                "margin-top: 10px;",
                                "font-size: 14px;",
                                "font-weight: 700;",
                            ]
                        ),
                    ),
                    block(
                        "QGroupBox::title",
                        "\n".join(
                            [
                                "subcontrol-origin: margin;",
                                "subcontrol-position: top left;",
                                "left: 14px;",
                                "padding: 0 8px;",
                                f"color: {c['group_text']};",
                                f"background: {c['group_title_bg']};",
                            ]
                        ),
                    ),
                    block(
                        'QLabel[role="settingsLabel"]',
                        "\n".join(
                            [
                                f"color: {c['field_label']};",
                                "font-weight: 700;",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton",
                        "\n".join(
                            [
                                "min-height: 28px;",
                                f"border: 1px solid {c['button_border']};",
                                "border-radius: 8px;",
                                "padding: 5px 12px;",
                                f"color: {c['button_text']};",
                                f"background: {c['button_bg']};",
                                "font-weight: 650;",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton:enabled:hover",
                        f"background: {c['button_hover_bg']};\nborder-color: {c['button_hover_border']};",
                    ),
                    block("QPushButton:enabled:pressed", f"background: {c['button_pressed_bg']};"),
                    block(
                        'QPushButton[role="primary"]',
                        "\n".join(
                            [
                                f"color: {c['primary_text']};",
                                f"background: {c['primary_bg']};",
                                f"border-color: {c['primary_border']};",
                            ]
                        ),
                    ),
                    block(
                        'QPushButton[role="primary"]:enabled:hover',
                        f"background: {c['primary_hover_bg']};\nborder-color: {c['primary_hover_bg']};",
                    ),
                    block(
                        'QPushButton[role="danger"]',
                        "\n".join(
                            [
                                f"color: {c['danger_text']};",
                                f"background: {c['danger_bg']};",
                                f"border-color: {c['danger_border']};",
                            ]
                        ),
                    ),
                    block(
                        'QPushButton[role="danger"]:enabled:hover',
                        f"background: {c['danger_hover_bg']};\nborder-color: {c['danger_hover_bg']};",
                    ),
                    block(
                        'QPushButton[role="secondary"]',
                        f"background: {c['secondary_bg']};\nborder-color: {c['secondary_border']};",
                    ),
                    block(
                        'QPushButton[role="secondary"]:enabled:hover',
                        "\n".join(
                            [
                                f"background: {c['button_hover_bg']};",
                                f"border-color: {c['button_hover_border']};",
                                f"color: {c['button_text']};",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton#browseButton",
                        "\n".join(
                            [
                                "min-height: 32px;",
                                f"color: {c['title']};",
                                f"background: {c['input_bg']};",
                                f"border: 2px solid {c['primary_border']};",
                                "font-weight: 700;",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton#browseButton:enabled:hover",
                        "\n".join(
                            [
                                f"background: {c['primary_bg']};",
                                f"border-color: {c['primary_hover_bg']};",
                                f"color: {c['primary_text']};",
                            ]
                        ),
                    ),
                    block("QPushButton#browseButton:enabled:pressed", f"background: {c['primary_hover_bg']};"),
                    block(
                        "QPushButton#downloadModelButton",
                        "\n".join(
                            [
                                "min-height: 32px;",
                                "padding: 6px 10px;",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton#iconButton",
                        "\n".join(
                            [
                                "min-height: 32px;",
                                "padding: 4px;",
                            ]
                        ),
                    ),
                    block(
                        "QPushButton:disabled,\n"
                        'QPushButton[role="primary"]:disabled,\n'
                        'QPushButton[role="danger"]:disabled,\n'
                        'QPushButton[role="secondary"]:disabled,\n'
                        "QPushButton#browseButton:disabled,\n"
                        "QPushButton#downloadModelButton:disabled",
                        "\n".join(
                            [
                                f"color: {c['button_disabled_text']};",
                                f"background: {c['button_disabled_bg']};",
                                f"border-color: {c['button_disabled_border']};",
                            ]
                        ),
                    ),
                    block(
                        "QComboBox",
                        "\n".join(
                            [
                                f"min-height: {control['min_height']}px;",
                                f"color: {c['input_text']};",
                                f"background: {c['input_bg']};",
                                f"border: 1px solid {c['input_border']};",
                                f"border-radius: {radius['control']}px;",
                                (
                                    f"padding: 6px {control['combo_arrow_width']}px "
                                    f"6px {control['horizontal_padding']}px;"
                                ),
                                "font-weight: 600;",
                            ]
                        ),
                    ),
                    block(
                        "QComboBox:hover",
                        f"border-color: {c['input_hover_border']};\nbackground: {c['input_hover_bg']};",
                    ),
                    block(
                        "QComboBox:focus",
                        f"border-color: {c['primary_border']};\nbackground: {c['input_hover_bg']};",
                    ),
                    block("QComboBox::drop-down", f"width: {control['combo_arrow_width']}px;\nborder: none;"),
                    block(
                        "QComboBox::down-arrow",
                        "\n".join(
                            [
                                "image: none;",
                                "width: 0;",
                                "height: 0;",
                                "margin-right: 12px;",
                            ]
                        ),
                    ),
                    block(
                        "QComboBox QAbstractItemView",
                        "\n".join(
                            [
                                f"color: {c['input_text']};",
                                f"background: {c['group_bg']};",
                                f"selection-background-color: {c['selection_bg']};",
                                f"selection-color: {c['selection_text']};",
                                "border: none;",
                                f"border-radius: {radius['menu']}px;",
                                "outline: 0;",
                                f"padding: {control['combo_popup_padding']}px;",
                            ]
                        ),
                    ),
                    block(
                        "QComboBox QAbstractItemView::item",
                        (
                            f"min-height: {control['combo_popup_item_height']}px;\n"
                            f"padding: 7px {control['horizontal_padding']}px;\n"
                            "border-radius: 6px;"
                        ),
                    ),
                    block(
                        "QComboBox QAbstractItemView::item:hover",
                        f"background: {c['list_hover_bg']};\ncolor: {c['list_hover_text']};",
                    ),
                    block(
                        "QComboBox QAbstractItemView::item:selected",
                        f"background: {c['list_hover_bg']};\ncolor: {c['list_hover_text']};",
                    ),
                    block(
                        "QCheckBox",
                        "\n".join(
                            [
                                f"color: {c['field_label']};",
                                "font-weight: 600;",
                                "spacing: 7px;",
                            ]
                        ),
                    ),
                    block(
                        "QCheckBox::indicator",
                        "\n".join(
                            [
                                "width: 14px;",
                                "height: 14px;",
                                f"border: 1px solid {c['input_border']};",
                                "border-radius: 4px;",
                                f"background: {c['input_bg']};",
                            ]
                        ),
                    ),
                    block(
                        "QCheckBox::indicator:checked",
                        "\n".join(
                            [
                                f"background: {c['primary_bg']};",
                                f"border-color: {c['primary_border']};",
                            ]
                        ),
                    ),
                    block(
                        "QListWidget,\nQTableWidget,\nQPlainTextEdit",
                        "\n".join(
                            [
                                f"color: {c['list_text']};",
                                f"background: {c['list_bg']};",
                                f"border: 1px solid {c['list_border']};",
                                "border-radius: 10px;",
                                "padding: 8px;",
                                f"selection-background-color: {c['selection_bg']};",
                                f"selection-color: {c['selection_text']};",
                            ]
                        ),
                    ),
                    block(
                        "QTableWidget#queueTable",
                        f"gridline-color: transparent;\nbackground: {c['list_bg']};",
                    ),
                    block(
                        "QTableWidget::item",
                        "padding: 4px 6px;\nborder: none;",
                    ),
                    block(
                        "QTableWidget::item:selected",
                        f"background: {c['selection_bg']};\ncolor: {c['selection_text']};",
                    ),
                    block(
                        "QHeaderView::section",
                        "\n".join(
                            [
                                f"color: {c['field_label']};",
                                f"background: {c['group_title_bg']};",
                                "border: none;",
                                f"border-bottom: 1px solid {c['list_border']};",
                                "padding: 5px 8px;",
                                "font-weight: 700;",
                            ]
                        ),
                    ),
                    block(
                        "QHeaderView::section:hover",
                        f"color: {c['list_hover_text']};\nbackground: {c['list_hover_bg']};",
                    ),
                    block(
                        "QTableCornerButton::section",
                        f"background: {c['group_title_bg']};\nborder: none;",
                    ),
                    block(
                        "QPlainTextEdit#logPanel",
                        'font-family: "Menlo", "Consolas", monospace;\nfont-size: 12px;\nline-height: 1.4;',
                    ),
                    block(
                        "QPlainTextEdit#transcriptEditor",
                        'font-family: "Menlo", "Consolas", monospace;\nfont-size: 13px;\nline-height: 1.5;',
                    ),
                    block(
                        "QVideoWidget#videoPreview",
                        "\n".join(
                            [
                                "background: #050709;",
                                f"border: 1px solid {c['list_border']};",
                                "border-radius: 8px;",
                            ]
                        ),
                    ),
                    block(
                        "QLabel#timeLabel",
                        f"color: {c['status_text']};\nfont-weight: 650;",
                    ),
                    block(
                        "QLabel#transcriptLabel",
                        f"color: {c['status_text']};\nfont-weight: 600;",
                    ),
                    block(
                        "QSlider::groove:horizontal",
                        f"height: 6px;\nbackground: {c['progress_bg']};\nborder-radius: 3px;",
                    ),
                    block(
                        "QSlider::handle:horizontal",
                        f"width: 14px;\nheight: 14px;\nmargin: -5px 0;\nbackground: {c['primary_bg']};\nborder: 1px solid {c['primary_border']};\nborder-radius: 7px;",
                    ),
                    block("QListWidget::item", "border-radius: 7px;\npadding: 5px 7px;\nmargin: 2px;"),
                    block("QListWidget::item:selected", f"background: {c['selection_bg']};"),
                    block(
                        "QDialog#settingsDialog",
                        "\n".join(
                            [
                                f"background: {c['app_bg']};",
                                f"color: {c['root_text']};",
                            ]
                        ),
                    ),
                    block(
                        "QMessageBox",
                        f"background: {c['group_bg']};",
                    ),
                    block(
                        "QMessageBox QLabel",
                        f"color: {c['root_text']};\nbackground: transparent;",
                    ),
                    block(
                        "QMessageBox QPushButton",
                        "min-width: 72px;",
                    ),
                    block(
                        "QFrame#comboPopupFrame",
                        "\n".join(
                            [
                                f"background: {c['group_bg']};",
                                "border: none;",
                                f"border-radius: {radius['menu']}px;",
                            ]
                        ),
                    ),
                    block(
                        "QListWidget#comboPopupList",
                        "\n".join(
                            [
                                f"color: {c['input_text']};",
                                f"background: {c['group_bg']};",
                                "border: none;",
                                f"border-radius: {radius['menu']}px;",
                                "outline: 0;",
                                f"padding: {control['combo_popup_padding']}px;",
                                f"selection-background-color: {c['list_hover_bg']};",
                                f"selection-color: {c['list_hover_text']};",
                            ]
                        ),
                    ),
                    block(
                        "QListWidget#comboPopupList::item",
                        (
                            f"min-height: {control['combo_popup_item_height']}px;\n"
                            f"padding: 7px {control['horizontal_padding']}px;\n"
                            "border-radius: 6px;\n"
                            "border: none;\n"
                            "outline: 0;\n"
                            "margin: 0;"
                        ),
                    ),
                    block(
                        "QListWidget#comboPopupList::item:hover",
                        f"background: {c['list_hover_bg']};\ncolor: {c['list_hover_text']};",
                    ),
                    block(
                        "QListWidget#comboPopupList::item:selected",
                        "background: transparent;",
                    ),
                    block(
                        "QProgressBar",
                        "\n".join(
                            [
                                "height: 8px;",
                                "border: none;",
                                "border-radius: 4px;",
                                f"background: {c['progress_bg']};",
                                "color: transparent;",
                            ]
                        ),
                    ),
                    block(
                        "QProgressBar::chunk",
                        f"border-radius: 4px;\nbackground: {c['progress_chunk']};",
                    ),
                    block(
                        "QSplitter::handle",
                        f"background: {c['splitter']};\nmargin: 4px 0;\nborder-radius: 2px;",
                    ),
                    block("QSplitter::handle:horizontal", "width: 4px;"),
                    block("QScrollBar:vertical", "background: transparent;\nwidth: 10px;\nmargin: 2px;"),
                    block(
                        "QScrollBar::handle:vertical",
                        f"background: {c['scrollbar']};\nborder-radius: 5px;\nmin-height: 28px;",
                    ),
                    block("QScrollBar::add-line:vertical,\nQScrollBar::sub-line:vertical", "height: 0;"),
                ]
            )
        )


def _fit_message_box_buttons(box: QMessageBox) -> None:
    """Widen QMessageBox buttons to fit their label.

    With the app stylesheet applied, QMessageBox keeps the style's default
    button width and clips longer labels (e.g. "Open output folder"), so set a
    minimum width from the label's font metrics plus the stylesheet padding.
    """
    for button in box.buttons():
        text_width = button.fontMetrics().horizontalAdvance(button.text())
        button.setMinimumWidth(text_width + 36)


def _hex_to_rgba(hex_color: str, alpha: float) -> str:
    value = hex_color.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    try:
        r, g, b = (int(value[i : i + 2], 16) for i in (0, 2, 4))
    except (ValueError, IndexError):
        return hex_color
    return f"rgba({r}, {g}, {b}, {alpha})"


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
