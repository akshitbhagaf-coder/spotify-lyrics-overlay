from PyQt6.QtCore import QPoint, QSize, Qt
from PyQt6.QtWidgets import QLabel


class LyricLabel(QLabel):
    def __init__(self, overlay):
        super().__init__(overlay)
        self.overlay = overlay

    def mousePressEvent(self, event):
        if (
            self.overlay.edit_mode
            and event.button()
            == Qt.MouseButton.LeftButton
        ):
            self.overlay.start_drag(
                event.globalPosition().toPoint()
            )

    def mouseMoveEvent(self, event):
        if self.overlay.edit_mode:
            self.overlay.drag_move(
                event.globalPosition().toPoint()
            )

    def mouseReleaseEvent(self, event):
        if self.overlay.edit_mode:
            self.overlay.stop_drag()


class ResizeHandle(QLabel):
    def __init__(self, overlay):
        super().__init__(overlay)

        self.overlay = overlay
        self.dragging = False
        self.start_mouse = QPoint()
        self.start_size = QSize()

        self.setFixedSize(20, 20)

        self.setStyleSheet("""
            background-color: rgba(255,255,255,180);
            border-radius: 5px;
        """)

        self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.start_mouse = (
                event.globalPosition().toPoint()
            )
            self.start_size = self.overlay.size()

    def mouseMoveEvent(self, event):
        if not self.dragging:
            return

        current_mouse = (
            event.globalPosition().toPoint()
        )

        delta = current_mouse - self.start_mouse

        self.overlay.resize(
            max(
                350,
                self.start_size.width() + delta.x(),
            ),
            max(
                80,
                self.start_size.height() + delta.y(),
            ),
        )

    def mouseReleaseEvent(self, event):
        self.dragging = False
