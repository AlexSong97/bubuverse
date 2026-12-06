from pathlib import Path

from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QMovie, QPainter, QColor
from PySide6.QtWidgets import QWidget, QLabel, QMenu


class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Bubuverse")

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setFixedSize(180, 180)

        self.drag_position = None
        self.movie = None

        self.label = QLabel(self)
        self.label.setGeometry(0, 0, 180, 180)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.load_animation()
        self.move(500, 400)

    def load_animation(self):
        path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "animations"
            / "idle.gif"
        )

        if path.exists():
            movie = QMovie(str(path))

            if movie.isValid():
                self.movie = movie
                self.movie.setScaledSize(QSize(180, 180))
                self.label.setMovie(self.movie)
                self.movie.start()

    def paintEvent(self, event):
        if self.movie is not None:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QColor("#333333"))
        painter.drawEllipse(28, 18, 42, 42)
        painter.drawEllipse(110, 18, 42, 42)

        painter.drawEllipse(42, 112, 96, 60)

        painter.setBrush(QColor("#FFF8EF"))
        painter.drawEllipse(52, 112, 76, 54)
        painter.drawEllipse(20, 35, 140, 110)

        painter.setBrush(QColor("#333333"))
        painter.drawEllipse(43, 65, 32, 38)
        painter.drawEllipse(105, 65, 32, 38)

        painter.setBrush(QColor("white"))
        painter.drawEllipse(54, 72, 10, 10)
        painter.drawEllipse(115, 72, 10, 10)

        painter.setBrush(QColor("#333333"))
        painter.drawEllipse(82, 98, 16, 10)

        painter.setBrush(QColor("#F4A7B9"))
        painter.drawEllipse(33, 105, 23, 12)
        painter.drawEllipse(124, 105, 23, 12)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self.drag_position is not None
        ):
            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

    def mouseReleaseEvent(self, event):
        self.drag_position = None

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.addAction("Exit Bubuverse", self.close)
        menu.exec(event.globalPos())