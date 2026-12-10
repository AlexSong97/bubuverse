from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QApplication,
    QMenu
)

from src.furniture_config import FURNITURE
from src.furniture_renderer import FurnitureRenderer


class FurnitureWidget(QWidget):
    position_changed = Signal(str, int, int)

    hide_requested = Signal(str)

    def __init__(self, furniture_id):
        super().__init__()

        self.furniture_id = furniture_id

        self.info = FURNITURE[furniture_id]

        self.drag_position = None

        self.render_cache = None
        self.render_ratio = None

        self.setWindowTitle(
            self.info["name"]
        )

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_ShowWithoutActivating
        )

        self.setFixedSize(
            self.info["width"],
            self.info["height"]
        )

        self.setToolTip(
            self.info["description"]
        )

    def create_render_cache(self):
        ratio = self.devicePixelRatioF()

        width = max(
            1,
            round(self.width() * ratio)
        )

        height = max(
            1,
            round(self.height() * ratio)
        )

        pixmap = QPixmap(width, height)

        pixmap.setDevicePixelRatio(ratio)

        pixmap.fill(
            Qt.GlobalColor.transparent
        )

        painter = QPainter(pixmap)

        try:
            painter.setRenderHint(
                QPainter.RenderHint.Antialiasing
            )

            painter.setPen(
                Qt.PenStyle.NoPen
            )

            painter.scale(
                self.width() / 200,
                self.height() / 120
            )

            renderer = FurnitureRenderer(
                painter
            )

            renderer.draw(
                self.info["style"]
            )

        finally:
            painter.end()

        self.render_cache = pixmap
        self.render_ratio = ratio

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()

        if (
            self.render_cache is None
            or self.render_ratio != ratio
        ):
            self.create_render_cache()

        painter = QPainter(self)

        painter.drawPixmap(
            0,
            0,
            self.render_cache
        )

        painter.end()

    def clamp_position(self):
        screen = QApplication.screenAt(
            self.frameGeometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

        if screen is None:
            return

        area = screen.availableGeometry()

        right = max(
            area.left(),
            area.right() - self.width() + 1
        )

        bottom = max(
            area.top(),
            area.bottom() - self.height() + 1
        )

        x = max(
            area.left(),
            min(self.x(), right)
        )

        y = max(
            area.top(),
            min(self.y(), bottom)
        )

        self.move(x, y)

    def mousePressEvent(self, event):
        if (
            event.button()
            == Qt.MouseButton.LeftButton
        ):
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

            event.accept()

        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if (
            event.buttons()
            & Qt.MouseButton.LeftButton
            and self.drag_position is not None
        ):
            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

            event.accept()

        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if (
            event.button()
            == Qt.MouseButton.LeftButton
        ):
            was_dragging = (
                self.drag_position is not None
            )

            self.drag_position = None

            if was_dragging:
                self.clamp_position()

                self.position_changed.emit(
                    self.furniture_id,
                    self.x(),
                    self.y()
                )

            event.accept()

        else:
            super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        title = menu.addAction(
            self.info["name"]
        )

        title.setEnabled(False)

        description = menu.addAction(
            self.info["description"]
        )

        description.setEnabled(False)

        menu.addSeparator()

        menu.addAction(
            "收起家具",
            lambda: self.hide_requested.emit(
                self.furniture_id
            )
        )

        menu.exec(
            event.globalPos()
        )