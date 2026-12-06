import random
import time

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QFont

from src.games.base import BaseGame


class MemoryGame(BaseGame):
    def __init__(self):
        super().__init__(duration=60)

        self.cards = []
        self.opened = []
        self.matched = set()
        self.hide_at = 0

        self.reset_game()

    def reset_game(self):
        symbols = [
            "🍓",
            "💗",
            "🐻",
            "🐼",
            "🍰",
            "🌸",
            "🎀",
            "⭐"
        ]

        self.cards = symbols * 2

        random.shuffle(self.cards)

        self.opened = []
        self.matched = set()
        self.hide_at = 0

    def card_rect(self, index):
        gap = 10

        width = (
            self.width() - gap * 5
        ) / 4

        height = (
            self.height() - gap * 5
        ) / 4

        row = index // 4
        col = index % 4

        return QRectF(
            gap + col * (width + gap),
            gap + row * (height + gap),
            width,
            height
        )

    def mousePressEvent(self, event):
        if not self.running:
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        if len(self.opened) >= 2:
            return

        for index in range(len(self.cards)):
            if not self.card_rect(index).contains(
                event.position()
            ):
                continue

            if index in self.matched:
                return

            if index in self.opened:
                return

            self.opened.append(index)

            if len(self.opened) == 2:
                first, second = self.opened

                if self.cards[first] == self.cards[second]:
                    self.matched.add(first)
                    self.matched.add(second)

                    self.opened.clear()

                    self.add_score()

                    if len(self.matched) == len(self.cards):
                        self.finish_game()

                else:
                    self.hide_at = (
                        time.monotonic() + 0.8
                    )

            self.update()
            return

    def update_game(self, dt):
        if (
            self.hide_at > 0
            and time.monotonic() >= self.hide_at
        ):
            self.opened.clear()
            self.hide_at = 0

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.fillRect(
            self.rect(),
            QColor("#FFF7EF")
        )

        painter.setFont(
            QFont("Segoe UI Emoji", 25)
        )

        for index, symbol in enumerate(self.cards):
            rect = self.card_rect(index)

            visible = (
                index in self.opened
                or index in self.matched
            )

            if index in self.matched:
                color = "#E5F0DF"

            elif visible:
                color = "#FFF0E5"

            else:
                color = "#D8B4C6"

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color))

            painter.drawRoundedRect(
                rect,
                10,
                10
            )

            painter.setPen(QColor("#795548"))

            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignCenter,
                symbol if visible else "?"
            )