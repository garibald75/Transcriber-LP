from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QSlider, QVBoxLayout,
)

from app.i18n import _
from app.ui.controls import DesignComboBox
from app.ui.design import THEME_PALETTES, icon
from app.ui.formatting import _format_milliseconds


class QueueItemPreviewDialog(QDialog):
    """Preview a queue item without interrupting playback in the main window."""

    PLAYBACK_RATES = [1.0, 1.25, 1.5, 1.75, 2.0]

    def __init__(self, parent, title: str, detail_lines: list[str], media_path: Path | None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(520)
        self.colors = THEME_PALETTES[parent.theme_name]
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
            self.video_widget.hide()
            self.video_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            layout.addWidget(self.video_widget, stretch=1)

            controls_row = QHBoxLayout()
            controls_row.setSpacing(8)

            self.rewind_btn = QPushButton()
            self.rewind_btn.setProperty("role", "secondary")
            self.rewind_btn.setIcon(icon("back", self.colors))
            self.rewind_btn.setToolTip(_("Rewind 10 seconds."))
            self.rewind_btn.clicked.connect(lambda: self._seek_relative(-10000))
            controls_row.addWidget(self.rewind_btn)

            self.play_pause_btn = QPushButton(_("Play"))
            self.play_pause_btn.setProperty("role", "secondary")
            self.play_pause_btn.setIcon(icon("play", self.colors))
            self.play_pause_btn.clicked.connect(self._toggle_playback)
            controls_row.addWidget(self.play_pause_btn)

            self.forward_btn = QPushButton()
            self.forward_btn.setProperty("role", "secondary")
            self.forward_btn.setIcon(icon("forward", self.colors))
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

            self.speed_combo = DesignComboBox()
            self.speed_combo.set_colors(self.colors)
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
            self.media_player.hasVideoChanged.connect(self.video_widget.setVisible)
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
        self.play_pause_btn.setIcon(icon("pause" if is_playing else "play", self.colors))

    def _on_media_error(self, error, message: str) -> None:
        if error == QMediaPlayer.Error.NoError or not message:
            return
        self.position_label.setToolTip(message)

    def closeEvent(self, event) -> None:
        if self.media_player is not None:
            self.media_player.stop()
        super().closeEvent(event)
