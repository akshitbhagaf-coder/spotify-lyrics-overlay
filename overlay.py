import asyncio
import html
import time

from PyQt6.QtCore import QPoint, QTimer, Qt
from PyQt6.QtGui import QAction, QRegion
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QMenu,
    QPushButton,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from .config import OverlayConfig
from .lyrics import LyricsProvider
from .settings_dialog import SettingsDialog
from .shortcuts import KDEGlobalShortcut
from .themes import get_theme, theme_names
from .transliteration import to_hinglish
from .widgets import LyricLabel, ResizeHandle
from .x11 import (
    disable_click_through,
    enable_click_through,
)


class SyncedLyricsOverlay(QWidget):
    def __init__(self):
        super().__init__()

        self.config = OverlayConfig()
        self.lyrics_provider = LyricsProvider()

        self.theme_name = self.config.theme_name
        self.backend = self.config.backend
        self.script_mode = self.config.script_mode

        self.current_font_size = (
            self.config.current_font_size
        )

        self.side_font_size = (
            self.config.side_font_size
        )

        self.previous_line_count = (
            self.config.previous_line_count
        )

        self.next_line_count = (
            self.config.next_line_count
        )

        self.current_color = "#FFFFFF"
        self.previous_color = "#777777"
        self.next_color = "#777777"

        self.theme = get_theme(self.theme_name)

        self.current_artist = ""
        self.current_title = ""
        self.current_duration = 0
        self.current_track_id = ""

        self.parsed_lyrics = []
        self.loading_lyrics = False
        self.last_position_sec = 0
        self.last_sync_time = time.time()
        self.is_playing = False

        self.edit_mode = False
        self.dragging = False
        self.drag_start_mouse = QPoint()
        self.drag_start_position = QPoint()

        self.setup_window()
        self.setup_widgets()
        self.setup_tray()

        self.kde_shortcut = KDEGlobalShortcut(self)

        self.setMask(QRegion())
        self.apply_theme(self.theme_name)

    def setup_window(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground,
            True,
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            True,
        )

        self.resize(
            self.config.width,
            self.config.height,
        )

        screen = self.screen().geometry()

        self.move(
            (screen.width() - self.width()) // 2,
            self.config.top_offset,
        )

    def setup_widgets(self):
        self.label = LyricLabel(self)

        self.label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.label.setWordWrap(True)

        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            True,
        )

        self.controls = QWidget(self)

        self.controls.setStyleSheet("""
            QWidget {
                background-color: rgba(25,25,25,235);
                border-radius: 10px;
            }

            QPushButton {
                color: white;
                background-color: rgba(70,70,70,240);
                border: none;
                border-radius: 6px;
                padding: 7px 13px;
            }

            QPushButton:hover {
                background-color: rgba(100,100,100,240);
            }
        """)

        controls_layout = QHBoxLayout(
            self.controls
        )

        controls_layout.setContentsMargins(
            8,
            6,
            8,
            6,
        )

        self.settings_button = QPushButton(
            "Settings"
        )

        self.done_button = QPushButton(
            "Done"
        )

        controls_layout.addWidget(
            self.settings_button
        )

        controls_layout.addWidget(
            self.done_button
        )

        self.settings_button.clicked.connect(
            self.open_settings
        )

        self.done_button.clicked.connect(
            self.toggle_edit_mode
        )

        self.controls.hide()

        self.resize_handle = ResizeHandle(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(5)
        layout.addWidget(self.label)

        self.render_timer = QTimer(self)

        self.render_timer.timeout.connect(
            self.update_lyric_display
        )

        self.render_timer.start(33)

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self)

        icon = self.style().standardIcon(
            self.style().StandardPixmap.SP_MediaPlay
        )

        self.tray.setIcon(icon)
        self.tray.setToolTip(
            "Spotify Lyrics Overlay"
        )

        menu = QMenu()

        self.edit_action = QAction(
            "Edit Mode",
            self,
        )

        self.settings_action = QAction(
            "Settings",
            self,
        )

        self.reload_action = QAction(
            "Reload Lyrics",
            self,
        )

        self.center_action = QAction(
            "Center Overlay",
            self,
        )

        self.quit_action = QAction(
            "Quit",
            self,
        )

        themes_menu = QMenu(
            "Themes",
            self,
        )

        for name in theme_names():
            action = QAction(
                name,
                self,
            )

            action.triggered.connect(
                lambda checked=False,
                selected=name:
                self.apply_theme(selected)
            )

            themes_menu.addAction(action)

        menu.addAction(self.edit_action)
        menu.addMenu(themes_menu)
        menu.addAction(self.settings_action)
        menu.addAction(self.reload_action)
        menu.addSeparator()
        menu.addAction(self.center_action)
        menu.addSeparator()
        menu.addAction(self.quit_action)

        self.tray.setContextMenu(menu)
        self.tray.show()

        self.edit_action.triggered.connect(
            self.toggle_edit_mode
        )

        self.settings_action.triggered.connect(
            self.open_settings
        )

        self.reload_action.triggered.connect(
            self.reload_current_track
        )

        self.center_action.triggered.connect(
            self.move_to_center
        )

        self.quit_action.triggered.connect(
            self.close
        )

    def showEvent(self, event):
        super().showEvent(event)

        QTimer.singleShot(
            150,
            lambda: enable_click_through(self),
        )

    def apply_theme(self, theme_name):
        self.theme_name = theme_name
        self.theme = get_theme(theme_name)

        self.current_color = self.theme["current"]
        self.previous_color = self.theme["previous"]
        self.next_color = self.theme["next"]

        self.update_window_style()
        self.update_lyric_display()

    def update_window_style(self):
        if self.edit_mode:
            self.setStyleSheet("""
                SyncedLyricsOverlay {
                    background-color: rgba(30,30,30,130);
                    border: 2px dashed rgba(255,255,255,180);
                    border-radius: 10px;
                }
            """)

            return

        self.setStyleSheet(f"""
            SyncedLyricsOverlay {{
                background-color: {self.theme["background"]};
                border: {self.theme["border"]};
                border-radius: {self.theme["radius"]}px;
            }}
        """)

        self.label.setStyleSheet(f"""
            QLabel {{
                background: transparent;
                color: {self.current_color};
                font-family: {self.config.font_family};
                padding: 8px;
            }}
        """)

    def toggle_edit_mode(self):
        self.edit_mode = not self.edit_mode

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            not self.edit_mode,
        )

        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents,
            not self.edit_mode,
        )

        if self.edit_mode:
            disable_click_through(self)
            self.clearMask()

            self.controls.show()
            self.resize_handle.show()
            self.position_controls()

            self.edit_action.setText(
                "Exit Edit Mode"
            )

            self.raise_()
            self.activateWindow()

        else:
            enable_click_through(self)
            self.setMask(QRegion())

            self.controls.hide()
            self.resize_handle.hide()

            self.edit_action.setText(
                "Edit Mode"
            )

        self.show()
        self.update_window_style()

    def open_settings(self):
        was_editing = self.edit_mode

        if not was_editing:
            disable_click_through(self)
            self.clearMask()

            self.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents,
                False,
            )

        dialog = SettingsDialog(self)
        dialog.exec()

        if not was_editing:
            enable_click_through(self)
            self.setMask(QRegion())

            self.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents,
                True,
            )

    def start_drag(self, position):
        self.dragging = True
        self.drag_start_mouse = position
        self.drag_start_position = self.pos()

    def drag_move(self, position):
        if self.dragging:
            delta = position - self.drag_start_mouse
            self.move(
                self.drag_start_position + delta
            )

    def stop_drag(self):
        self.dragging = False

    def position_controls(self):
        self.controls.adjustSize()
        self.controls.move(10, 10)

        self.resize_handle.move(
            self.width() - 25,
            self.height() - 25,
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.position_controls()

    def move_to_center(self):
        screen = self.screen().geometry()

        self.move(
            (screen.width() - self.width()) // 2,
            self.config.top_offset,
        )

    def set_track(
        self,
        track_id,
        title,
        artist,
        duration,
    ):
        if track_id == self.current_track_id:
            return

        self.current_track_id = track_id
        self.current_title = title
        self.current_artist = artist
        self.current_duration = duration

        self.parsed_lyrics = []

        self.label.setText(
            f"Loading lyrics: {title}"
        )

        self.reload_current_track()

    def reload_current_track(self):
        if (
            not self.current_title
            or self.loading_lyrics
        ):
            return

        self.loading_lyrics = True
        asyncio.create_task(
            self._load_lyrics()
        )

    async def _load_lyrics(self):
        title = self.current_title
        artist = self.current_artist
        duration = self.current_duration
        backend = self.backend
        track_id = self.current_track_id

        try:
            lyrics, _ = await asyncio.to_thread(
                self.lyrics_provider.get_lyrics,
                backend,
                artist,
                title,
                duration,
            )

            if track_id != self.current_track_id:
                return

            if lyrics:
                self.parsed_lyrics = lyrics
            else:
                self.parsed_lyrics = [
                    (
                        0,
                        f"Synced lyrics unavailable — "
                        f"{title}",
                    )
                ]

            self.update_lyric_display()

        except Exception as error:
            self.parsed_lyrics = [
                (
                    0,
                    f"Lyrics unavailable — {title}",
                )
            ]

            print(f"Lyrics error: {error}")

        finally:
            self.loading_lyrics = False

    def display_text(self, text):
        if self.script_mode == "hinglish":
            return to_hinglish(text)

        return text

    def update_lyric_display(self):
        if not self.parsed_lyrics:
            self.label.clear()
            return

        if self.is_playing:
            position = (
                self.last_position_sec
                + time.time()
                - self.last_sync_time
            )
        else:
            position = self.last_position_sec

        active_index = -1

        for index, (timestamp, text) in enumerate(
            self.parsed_lyrics
        ):
            if position >= timestamp:
                active_index = index
            else:
                break

        if active_index < 0:
            self.label.clear()
            return

        start = max(
            0,
            active_index - self.previous_line_count,
        )

        end = min(
            len(self.parsed_lyrics),
            active_index
            + self.next_line_count
            + 1,
        )

        output = []

        for index in range(start, end):
            text = html.escape(
                self.display_text(
                    self.parsed_lyrics[index][1]
                )
            )

            if index == active_index:
                output.append(
                    f'<div style="'
                    f'color:{self.current_color};'
                    f'font-size:{self.current_font_size}px;'
                    f'font-weight:'
                    f'{self.theme["current_weight"]};'
                    f'margin:'
                    f'{self.theme["current_margin"]}px;">'
                    f'{text}</div>'
                )

            else:
                color = (
                    self.previous_color
                    if index < active_index
                    else self.next_color
                )

                output.append(
                    f'<div style="'
                    f'color:{color};'
                    f'font-size:{self.side_font_size}px;'
                    f'font-weight:'
                    f'{self.theme["side_weight"]};'
                    f'margin:'
                    f'{self.theme["side_margin"]}px;">'
                    f'{text}</div>'
                )

        self.label.setText(
            "".join(output)
        )
