import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QColor
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QMenu,
    QMessageBox
)

from src.config import DEFAULT_SIZE, PET_SIZES, PET_COLORS
from src.animation import AnimationEngine
from src.physics import PhysicsEngine
from src.behavior import BehaviorEngine
from src.bubble import SpeechBubble


class DesktopPet(QWidget):
    exit_requested = Signal()

    def __init__(self, character):
        super().__init__()

        self.character = character
        self.pet_size = DEFAULT_SIZE
        self.colors = PET_COLORS[character]

        self.drag_position = None
        self.press_position = None
        self.press_time = 0
        self.was_dragged = False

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
        self.bubble = SpeechBubble(self)
        self.behavior = BehaviorEngine(self)

    def showEvent(self, event):
        super().showEvent(event)
        self.physics.sync_position()

    def moveEvent(self, event):
        super().moveEvent(event)

        if hasattr(self, "bubble"):
            self.bubble.follow_pet()

    def closeEvent(self, event):
        self.behavior.timer.stop()
        self.physics.timer.stop()
        self.bubble.hide()
        self.animation.stop()

        super().closeEvent(event)

    def say(self, message):
        self.bubble.say(message)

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
        self.bubble.follow_pet()

        self.update()

    def show_stats(self):
        stats = self.behavior.stats.snapshot()

        message = "\n".join(
            f"{name}: {value}/100"
            for name, value in stats.items()
        )

        QMessageBox.information(
            self,
            self.character.capitalize(),
            message
        )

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

        state = "normal"

        if hasattr(self, "behavior"):
            state = self.behavior.state

        painter.setBrush(QColor("#333333"))

        if state == "sleep":
            painter.drawRoundedRect(48, 84, 25, 5, 2, 2)
            painter.drawRoundedRect(107, 84, 25, 5, 2, 2)

        elif self.character == "dudu":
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

            self.press_position = (
                event.globalPosition().toPoint()
            )

            self.press_time = time.monotonic()
            self.was_dragged = False

            self.drag_position = (
                self.press_position
                - self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self.drag_position is not None
        ):
            position = event.globalPosition().toPoint()

            distance = (
                position - self.press_position
            ).manhattanLength()

            if distance > 5:
                if not self.was_dragged:
                    self.behavior.interrupt()

                self.was_dragged = True

            if self.was_dragged:
                self.move(
                    position - self.drag_position
                )

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None
            self.physics.end_drag()

            elapsed = (
                time.monotonic() - self.press_time
            )

            if not self.was_dragged and elapsed < 0.5:
                self.behavior.on_click()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        title = menu.addAction(
            self.character.capitalize()
        )

        title.setEnabled(False)

        menu.addSeparator()

        menu.addAction(
            "Feed",
            self.behavior.feed
        )

        menu.addAction(
            "Sleep",
            self.behavior.sleep
        )

        menu.addAction(
            "Wake Up",
            self.behavior.finish_action
        )

        menu.addAction(
            "View Stats",
            self.show_stats
        )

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
                lambda checked=False, s=size:
                    self.resize_pet(s)
            )

        menu.addSeparator()

        menu.addAction(
            "Exit Bubuverse",
            self.exit_requested.emit
        )

        menu.exec(event.globalPos())