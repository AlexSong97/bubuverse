import random

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QFont

from src.games.base import BaseGame


class CatchGame(BaseGame):
    def __init__(self):
        super().__init__(duration=30)

        self.fruits = []
        self.basket_x = 0.0
        self.basket_width = 90
        self.spawn_time = 0
        self.keys = set()

        self.setMouseTracking(True)

    def reset_game(self):
        self.fruits = []

        self.basket_x = (
            self.width() - self.basket_width
        ) / 2

        self.spawn_time = 0
        self.keys.clear()

    def clamp_basket(self):
        self.basket_x = max(
            0,
            min(
                self.basket_x,
                self.width() - self.basket_width
            )
        )

    def spawn_fruit(self):
        self.fruits.append({
            "x": random.uniform(
                15,
                self.width() - 35
            ),
            "y": -30.0,
            "speed": random.uniform(100, 180)
                     + min(self.score * 4, 160)
        })

    def update_game(self, dt):
        if Qt.Key.Key_Left in self.keys:
            self.basket_x -= 350 * dt

        if Qt.Key.Key_Right in self.keys:
            self.basket_x += 350 * dt

        self.clamp_basket()

        self.spawn_time += dt

        interval = max(
            0.3,
            0.85 - self.score * 0.015
        )

        if self.spawn_time >= interval:
            self.spawn_time -= interval
            self.spawn_fruit()

        basket = QRectF(
            self.basket_x,
            self.height() - 45,
            self.basket_width,
            30
        )

        remaining_fruits = []

        for fruit in self.fruits:
            fruit["y"] += fruit["speed"] * dt

            rect = QRectF(
                fruit["x"],
                fruit["y"],
                25,
                25
            )

            if rect.intersects(basket):
                self.add_score()

            elif fruit["y"] < self.height():
                remaining_fruits.append(fruit)

        self.fruits = remaining_fruits

    def mouseMoveEvent(self, event):
        if self.running:
            self.basket_x = (
                event.position().x()
                - self.basket_width / 2
            )

            self.clamp_basket()
            self.update()

    def keyPressEvent(self, event):
        self.keys.add(event.key())

    def keyReleaseEvent(self, event):
        self.keys.discard(event.key())

    def focusOutEvent(self, event):
        self.keys.clear()
        super().focusOutEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#FFF3F0")
        )

        painter.setPen(Qt.PenStyle.NoPen)

        for fruit in self.fruits:
            x = fruit["x"]
            y = fruit["y"]

            painter.setBrush(QColor("#E77D86"))

            painter.drawEllipse(
                QRectF(x, y, 25, 25)
            )

            painter.setBrush(QColor("#78A86C"))

            painter.drawEllipse(
                QRectF(x + 5, y - 3, 15, 8)
            )

            painter.setBrush(QColor("#FFF1C6"))

            for dx, dy in (
                (6, 9),
                (15, 10),
                (10, 17)
            ):
                painter.drawEllipse(
                    QRectF(
                        x + dx,
                        y + dy,
                        2,
                        3
                    )
                )

        painter.setBrush(QColor("#C99B76"))

        painter.drawRoundedRect(
            QRectF(
                self.basket_x,
                self.height() - 45,
                self.basket_width,
                30
            ),
            8,
            8
        )

        painter.setBrush(QColor("#936746"))

        painter.drawRoundedRect(
            QRectF(
                self.basket_x - 4,
                self.height() - 48,
                self.basket_width + 8,
                8
            ),
            4,
            4
        )

        if not self.running:
            painter.setPen(QColor("#795548"))
            painter.setFont(QFont("Microsoft YaHei UI", 16))

            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "移动鼠标或使用左右方向键\n接住掉落的草莓"
            )