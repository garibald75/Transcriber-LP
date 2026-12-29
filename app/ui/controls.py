from __future__ import annotations

from PySide6.QtCore import QEvent, QItemSelectionModel, QObject, QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QDrag, QPainter, QPalette, QPen
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QFrame, QListWidget, QListWidgetItem, QSizePolicy,
    QStyle, QStyledItemDelegate, QStyleOptionViewItem, QTableWidget, QVBoxLayout,
)

from app.ui.design import DESIGN_TOKENS, THEME_PALETTES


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
    def set_colors(self, *, hover_bg: str, hover_text: str, text: str, check: str) -> None:
        self.hover_bg = hover_bg
        self.hover_text = hover_text
        self.text = text
        self.check = check

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        is_hovered = bool(opt.state & (QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_Selected))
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

        control = DESIGN_TOKENS["control"]
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(control["min_height"])
        self.setMinimumWidth(control["combo_min_width"])
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMaxVisibleItems(10)
        self.setFrame(False)
        self.view().setCursor(Qt.CursorShape.PointingHandCursor)
        self.view().setMouseTracking(True)
        self.view().viewport().setMouseTracking(True)
        self.view().viewport().setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.view().setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.view().setFrameShape(QFrame.Shape.NoFrame)
        self.view().setLineWidth(0)
        self.view().setMidLineWidth(0)
        self.view().setUniformItemSizes(True)
        self.view().setMinimumWidth(control["combo_min_width"])
        self.view().entered.connect(self.view().setCurrentIndex)
        hover_filter = ComboPopupHoverFilter(self.view())
        self.view().viewport().installEventFilter(hover_filter)
        self._transcriber_hover_filter = hover_filter
        self.view().setItemDelegate(ComboItemDelegate(self.view()))
        self.view().setSpacing(2)
        self.set_colors(THEME_PALETTES["light"])

    def set_colors(self, colors: dict[str, str]) -> None:
        self.colors = colors
        values = dict(hover_bg=colors["selection"], hover_text=colors["ink"], text=colors["ink"])
        self.view().itemDelegate().set_colors(**values)
        if self._popup_delegate is not None:
            self._popup_delegate.set_colors(**values, check=colors["accent"])
            self._popup_list.viewport().update()
        self.update()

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
        popup_list.setCurrentRow(current_index)
        item_height = DESIGN_TOKENS["control"]["combo_popup_item_height"] + 14
        visible_rows = min(self.count(), self.maxVisibleItems())
        popup_height = max(1, visible_rows) * item_height + DESIGN_TOKENS["control"]["combo_popup_padding"] * 2

        width = max(self.width(), self.minimumWidth())
        below_left = self.mapToGlobal(self.rect().bottomLeft())
        above_left = self.mapToGlobal(self.rect().topLeft())
        screen = self.screen()
        avail = screen.availableGeometry() if screen is not None else None

        if avail is not None:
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
        popup_list.setFocus()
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
        popup_list.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        popup_list.setMouseTracking(True)
        popup_list.viewport().setMouseTracking(True)
        popup_list.viewport().setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        popup_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        popup_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        popup_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        popup_delegate = ComboPopupListDelegate(popup_list)
        popup_list.setItemDelegate(popup_delegate)
        popup_list.itemClicked.connect(self._select_popup_item)
        popup_list.itemActivated.connect(self._select_popup_item)
        layout.addWidget(popup_list)

        self._popup_frame = frame
        self._popup_list = popup_list
        self._popup_delegate = popup_delegate
        self.set_colors(self.colors)
        return frame

    def _select_popup_item(self, item: QListWidgetItem) -> None:
        row = item.data(Qt.ItemDataRole.UserRole)
        if row is not None:
            self.setCurrentIndex(int(row))
        self.hidePopup()

    def paintEvent(self, event) -> None:
        super().paintEvent(event)

        color = QColor(self.colors["accent"])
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


class QueueTable(QTableWidget):
    """Handle internal row moves and leave external files to DropArea."""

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
        # A native MoveAction may delete the source before the deferred reorder.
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
            target = self.rowCount()
        event.setDropAction(Qt.DropAction.CopyAction)
        event.accept()
        self._drag_source_row = -1
        if self.row_move_handler is not None:
            # Wait for the native drag operation to finish before changing rows.
            handler = self.row_move_handler
            QTimer.singleShot(0, lambda: handler(source, target))
