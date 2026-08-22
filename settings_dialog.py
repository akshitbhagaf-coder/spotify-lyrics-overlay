from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QPushButton,
    QSpinBox,
)

from .themes import theme_names


class SettingsDialog(QDialog):
    def __init__(self, overlay):
        super().__init__(overlay)

        self.overlay = overlay
        self.setWindowTitle(
            "Lyrics Overlay Settings"
        )
        self.setMinimumWidth(440)

        layout = QFormLayout(self)

        self.theme_combo = QComboBox()
        self.theme_combo.addItem(
            "Custom",
            "custom",
        )

        for name in theme_names():
            self.theme_combo.addItem(
                name,
                name,
            )

        theme_index = self.theme_combo.findData(
            overlay.theme_name
        )

        if theme_index >= 0:
            self.theme_combo.setCurrentIndex(
                theme_index
            )

        self.theme_combo.currentIndexChanged.connect(
            self.apply_theme
        )

        layout.addRow(
            "Theme:",
            self.theme_combo,
        )

        self.backend_combo = QComboBox()
        self.backend_combo.addItem(
            "Auto",
            "auto",
        )
        self.backend_combo.addItem(
            "LRCLIB",
            "lrclib",
        )
        self.backend_combo.addItem(
            "Musixmatch",
            "musixmatch",
        )
        self.backend_combo.addItem(
            "Netease",
            "netease",
        )

        backend_index = self.backend_combo.findData(
            overlay.backend
        )

        if backend_index >= 0:
            self.backend_combo.setCurrentIndex(
                backend_index
            )

        layout.addRow(
            "Lyrics backend:",
            self.backend_combo,
        )

        self.script_combo = QComboBox()
        self.script_combo.addItem(
            "Original",
            "original",
        )
        self.script_combo.addItem(
            "Hinglish",
            "hinglish",
        )

        script_index = self.script_combo.findData(
            overlay.script_mode
        )

        if script_index >= 0:
            self.script_combo.setCurrentIndex(
                script_index
            )

        layout.addRow(
            "Script:",
            self.script_combo,
        )

        self.current_color = self.make_color_button(
            "current",
            "Current line color:",
            layout,
        )

        self.previous_color = self.make_color_button(
            "previous",
            "Previous line color:",
            layout,
        )

        self.next_color = self.make_color_button(
            "next",
            "Next line color:",
            layout,
        )

        self.previous_lines = QSpinBox()
        self.previous_lines.setRange(0, 3)
        self.previous_lines.setValue(
            overlay.previous_line_count
        )

        layout.addRow(
            "Previous lines:",
            self.previous_lines,
        )

        self.next_lines = QSpinBox()
        self.next_lines.setRange(0, 3)
        self.next_lines.setValue(
            overlay.next_line_count
        )

        layout.addRow(
            "Next lines:",
            self.next_lines,
        )

        self.current_size = QSpinBox()
        self.current_size.setRange(10, 100)
        self.current_size.setValue(
            overlay.current_font_size
        )

        layout.addRow(
            "Current font size:",
            self.current_size,
        )

        self.side_size = QSpinBox()
        self.side_size.setRange(8, 80)
        self.side_size.setValue(
            overlay.side_font_size
        )

        layout.addRow(
            "Side font size:",
            self.side_size,
        )

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.apply)
        buttons.rejected.connect(self.reject)

        layout.addRow(buttons)

    def make_color_button(
        self,
        name,
        label,
        layout,
    ):
        button = QPushButton()

        self.update_color_button(
            button,
            getattr(
                self.overlay,
                f"{name}_color",
            ),
        )

        button.clicked.connect(
            lambda: self.choose_color(
                name,
                button,
            )
        )

        layout.addRow(label, button)
        return button

    def update_color_button(
        self,
        button,
        color,
    ):
        button.setText(color)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: #111111;
                font-weight: bold;
                min-height: 28px;
            }}
        """)

    def choose_color(self, name, button):
        current = QColor(
            getattr(
                self.overlay,
                f"{name}_color",
            )
        )

        color = QColorDialog.getColor(
            current,
            self,
        )

        if not color.isValid():
            return

        value = color.name()

        setattr(
            self.overlay,
            f"{name}_color",
            value,
        )

        self.theme_combo.setCurrentIndex(0)
        self.update_color_button(button, value)

    def apply_theme(self):
        theme_name = self.theme_combo.currentData()

        if theme_name == "custom":
            return

        self.overlay.apply_theme(theme_name)

        self.update_color_button(
            self.current_color,
            self.overlay.current_color,
        )

        self.update_color_button(
            self.previous_color,
            self.overlay.previous_color,
        )

        self.update_color_button(
            self.next_color,
            self.overlay.next_color,
        )

    def apply(self):
        self.overlay.backend = (
            self.backend_combo.currentData()
        )

        self.overlay.script_mode = (
            self.script_combo.currentData()
        )

        self.overlay.previous_line_count = (
            self.previous_lines.value()
        )

        self.overlay.next_line_count = (
            self.next_lines.value()
        )

        self.overlay.current_font_size = (
            self.current_size.value()
        )

        self.overlay.side_font_size = (
            self.side_size.value()
        )

        self.overlay.update_window_style()
        self.overlay.update_lyric_display()
        self.accept()
