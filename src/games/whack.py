import random

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor

from src.games.base import BaseGame


class WhackGame(BaseGame):
    def __init__(self):
        super().__init__(duration=30)

        self.active_hole = -1
        self.next_spawn = 0
        self.visible_time = 0

    def reset_game(self):
        self.active_hole = -1
        self.next_spawn = 0.3
        self.visible_time = 0

    def hole_rect(self, index):
        width = self.width() / 3
        height = self.height() / 3

        row = index // 3
        col = index % 3

        return QRectF(
            col * width + 15,
            row * height + 15,
            width - 30,
            height - 30
        )

    def update_game(self, dt):
        if self.active_hole >= 0:
            self.visible_time -= dt

            if self.visible_time <= 0:
                self.active_hole = -1
                self.next_spawn = 0.25

        else:
            self.next_spawn -= dt

            if self.next_spawn <= 0:
                self.active_hole = random.randrange(9)

                self.visible_time = max(
                    0.35,
                    1.1 - self.score * 0.025
                )

    def mousePressEvent(self, event):
        if not self.running:
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.active_hole < 0:
            return

        rect = self.hole_rect(
            self.active_hole
        )

        if rect.contains(event.position()):
            self.add_score()

            self.active_hole = -1
            self.next_spawn = 0.2

            self.update()

    def draw_bubu(self, painter, rect):
        painter.save()

        painter.translate(
            rect.x(),
            rect.y()
        )

        painter.scale(
            rect.width() / 100,
            rect.height() / 100
        )

        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QColor("#936746"))

        painter.drawEllipse(12, 5, 30, 30)
        painter.drawEllipse(58, 5, 30, 30)

        painter.setBrush(QColor("#C99B76"))

        painter.drawEllipse(8, 15, 84, 75)

        painter.setBrush(QColor("#E5BD98"))

        painter.drawEllipse(30, 48, 40, 30)

        painter.setBrush(QColor("#333333"))

        painter.drawEllipse(30, 40, 9, 12)
        painter.drawEllipse(61, 40, 9, 12)
        painter.drawEllipse(45, 57, 10, 7)

        painter.setBrush(QColor("#F4A7B9"))

        painter.drawEllipse(17, 56, 16, 9)
        painter.drawEllipse(67, 56, 16, 9)

        painter.restore()

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#F7E8D8")
        )

        painter.setPen(Qt.PenStyle.NoPen)

        for index in range(9):
            rect = self.hole_rect(index)

            painter.setBrush(QColor("#B99B83"))

            painter.drawEllipse(
                QRectF(
                    rect.x(),
                    rect.y() + rect.height() * 0.55,
                    rect.width(),
                    rect.height() * 0.35
                )
            )

            if index == self.active_hole:
                self.draw_bubu(
                    painter,
                    rect
                )