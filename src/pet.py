from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QColor
from PySide6.QtWidgets import QWidget, QLabel, QMenu

from src.config import DEFAULT_SIZE, PET_SIZES, PET_COLORS
from src.animation import AnimationEngine
from src.physics import PhysicsEngine


class DesktopPet(QWidget):
    exit_requested = Signal()

    def __init__(self, character):
        super().__init__()

        self.character = character
        self.pet_size = DEFAULT_SIZE
        self.drag_position = None
        self.colors = PET_COLORS[character]

        self.setWindowTitle(character.capitalize())

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setFixedSize(
            self.pet_size,
            self.pet_size
        )

        self.label = QLabel(self)

        self.label.setGeometry(
            0, 0, self.pet_size, self.pet_size
        )

        self.label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.animation = AnimationEngine(
            self.label,
            self.character,
            self.pet_size
        )

        self.play_animation("idle")

        self.physics = PhysicsEngine(self)

    def showEvent(self, event):
        super().showEvent(event)
        self.physics.sync_position()

    def play_animation(self, name):
        if not self.animation.play(name):
            if name != "idle":
                if not self.animation.play("idle"):
                    self.animation.stop()
            else:
                self.animation.stop()

        self.update()

    def resize_pet(self, size):
        self.pet_size = size

        self.setFixedSize(size, size)
        self.label.setGeometry(0, 0, size, size)
        self.animation.resize(size)

        self.physics.sync_position()
        self.update()

    def paintEvent(self, event):
        if self.animation.movie is not None:
            return

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.setPen(Qt.PenStyle.NoPen)

        scale = self.pet_size / 180
        painter.scale(scale, scale)

        painter.setBrush(QColor(self.colors["dark"]))
        painter.drawEllipse(28, 18, 42, 42)
        painter.drawEllipse(110, 18, 42, 42)
        painter.drawEllipse(42, 112, 96, 60)

        painter.setBrush(QColor(self.colors["body"]))
        painter.drawEllipse(52, 112, 76, 54)

        painter.setBrush(QColor(self.colors["face"]))
        painter.drawEllipse(20, 35, 140, 110)

        painter.setBrush(QColor("#333333"))

        if self.character == "dudu":
            painter.drawEllipse(43, 65, 32, 38)
            painter.drawEllipse(105, 65, 32, 38)

            painter.setBrush(QColor("white"))
            painter.drawEllipse(54, 72, 10, 10)
            painter.drawEllipse(115, 72, 10, 10)

        else:
            painter.drawEllipse(52, 78, 14, 18)
            painter.drawEllipse(114, 78, 14, 18)

        painter.setBrush(QColor("#333333"))
        painter.drawEllipse(82, 98, 16, 10)

        painter.setBrush(QColor("#F4A7B9"))
        painter.drawEllipse(33, 105, 23, 12)
        painter.drawEllipse(124, 105, 23, 12)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.physics.start_drag()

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
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None
            self.physics.end_drag()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        title = menu.addAction(
            self.character.capitalize()
        )
        title.setEnabled(False)

        menu.addSeparator()

        if self.physics.enabled:
            menu.addAction(
                "Pause Movement",
                self.physics.toggle
            )
        else:
            menu.addAction(
                "Resume Movement",
                self.physics.toggle
            )

        size_menu = menu.addMenu("Size")

        for name, size in PET_SIZES.items():
            size_menu.addAction(
                name,
                lambda checked=False, s=size: self.resize_pet(s)
            )

        menu.addSeparator()

        menu.addAction(
            "Exit Bubuverse",
            self.exit_requested.emit
        )

        menu.exec(event.globalPos())