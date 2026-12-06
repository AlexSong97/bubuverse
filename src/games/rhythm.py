import random

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QFont

from src.games.base import BaseGame


class RhythmGame(BaseGame):
    def __init__(self):
        super().__init__(duration=30)

        self.notes = []
        self.spawn_time = 0
        self.feedback = ""
        self.feedback_time = 0

        self.keys = {
            Qt.Key.Key_A: 0,
            Qt.Key.Key_S: 1,
            Qt.Key.Key_D: 2,
            Qt.Key.Key_F: 3
        }

        self.colors = [
            "#ECA7B8",
            "#A0C8A0",
            "#91C6DF",
            "#BBA1D8"
        ]

    def reset_game(self):
        self.notes = []
        self.spawn_time = 0
        self.feedback = ""
        self.feedback_time = 0

    def hit_line(self):
        return self.height() - 65

    def update_game(self, dt):
        self.spawn_time += dt

        interval = max(
            0.3,
            0.75 - self.score * 0.01
        )

        if self.spawn_time >= interval:
            self.spawn_time -= interval

            self.notes.append({
                "lane": random.randrange(4),
                "y": -20.0
            })

        speed = 170 + min(
            self.score * 2,
            100
        )

        remaining = []

        for note in self.notes:
            note["y"] += speed * dt

            if note["y"] <= self.hit_line() + 35:
                remaining.append(note)

            else:
                self.feedback = "Miss"
                self.feedback_time = 0.5

        self.notes = remaining

        if self.feedback_time > 0:
            self.feedback_time -= dt

            if self.feedback_time <= 0:
                self.feedback = ""

    def keyPressEvent(self, event):
        if not self.running:
            return

        if event.isAutoRepeat():
            return

        lane = self.keys.get(event.key())

        if lane is None:
            return

        candidates = [
            note for note in self.notes
            if note["lane"] == lane
        ]

        if not candidates:
            self.feedback = "Miss"
            self.feedback_time = 0.5
            return

        closest = min(
            candidates,
            key=lambda note: abs(
                note["y"] - self.hit_line()
            )
        )

        distance = abs(
            closest["y"] - self.hit_line()
        )

        if distance <= 30:
            self.notes.remove(closest)

            self.add_score()

            if distance <= 12:
                self.feedback = "Perfect!"
            else:
                self.feedback = "Good!"

        else:
            self.feedback = "Miss"

        self.feedback_time = 0.5

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#FFF7EF")
        )

        lane_width = self.width() / 4

        for lane in range(4):
            painter.setPen(Qt.PenStyle.NoPen)

            color = QColor(
                self.colors[lane]
            )

            color.setAlpha(65)

            painter.setBrush(color)

            painter.drawRoundedRect(
                QRectF(
                    lane * lane_width + 5,
                    5,
                    lane_width - 10,
                    self.height() - 10
                ),
                8,
                8
            )

        for note in self.notes:
            lane = note["lane"]

            painter.setBrush(
                QColor(self.colors[lane])
            )

            painter.drawRoundedRect(
                QRectF(
                    lane * lane_width + 12,
                    note["y"] - 12,
                    lane_width - 24,
                    24
                ),
                6,
                6
            )

        painter.setPen(QColor("#C98BA1"))

        painter.drawLine(
            0,
            int(self.hit_line()),
            self.width(),
            int(self.hit_line())
        )

        painter.setFont(
            QFont("Arial", 18)
        )

        for lane, key in enumerate("ASDF"):
            painter.drawText(
                QRectF(
                    lane * lane_width,
                    self.height() - 50,
                    lane_width,
                    45
                ),
                Qt.AlignmentFlag.AlignCenter,
                key
            )

        painter.setPen(QColor("#795548"))

        painter.setFont(
            QFont("Arial", 22)
        )

        painter.drawText(
            QRectF(
                0,
                20,
                self.width(),
                45
            ),
            Qt.AlignmentFlag.AlignCenter,
            self.feedback
        )

        if not self.running:
            painter.setFont(
                QFont("Microsoft YaHei UI", 14)
            )

            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "使用 A、S、D、F 按键\n在方块到达判定线时点击"
            )