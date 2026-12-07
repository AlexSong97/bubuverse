import math

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath


class ProceduralAnimation:
    def __init__(self, character, colors):
        self.character = character
        self.colors = colors

    def ellipse(self, painter, color, x, y, w, h):
        painter.setBrush(QColor(color))

        painter.drawEllipse(
            QRectF(x, y, w, h)
        )

    def heart(self, painter, x, y, size):
        painter.save()

        painter.translate(x, y)
        painter.scale(size, size)

        path = QPainterPath()

        path.moveTo(0, 0.3)

        path.cubicTo(
            -1, -0.5,
            -0.4, -1,
            0, -0.5
        )

        path.cubicTo(
            0.4, -1,
            1, -0.5,
            0, 0.3
        )

        painter.setBrush(QColor("#E88CA5"))
        painter.drawPath(path)

        painter.restore()

    def draw(self, painter, size, state, elapsed, direction):
        painter.save()

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.setPen(Qt.PenStyle.NoPen)

        scale = size / 180

        painter.scale(scale, scale)

        t = elapsed

        offset_y = 0
        rotation = 0
        stretch_x = 1.0
        stretch_y = 1.0
        foot_motion = 0

        breathing = math.sin(t * 3)

        if state == "idle":
            stretch_y = 1 + breathing * 0.025

        elif state in ("walk", "chase"):
            offset_y = -abs(math.sin(t * 9)) * 5
            rotation = math.sin(t * 9) * 5
            foot_motion = math.sin(t * 9) * 7

        elif state == "sleep":
            offset_y = 10
            stretch_y = 0.88 + breathing * 0.025

        elif state == "eat":
            stretch_y = 1 + math.sin(t * 10) * 0.025

        elif state == "happy":
            offset_y = -abs(math.sin(t * 6)) * 16
            rotation = math.sin(t * 6) * 6

        elif state in ("angry", "fight"):
            rotation = math.sin(t * 25) * 4

        elif state == "fall":
            stretch_x = 0.9
            stretch_y = 1.06

        elif state == "drag":
            rotation = math.sin(t * 5) * 10
            stretch_y = 1.04

        elif state in (
            "hug",
            "kiss",
            "comfort",
            "reconcile"
        ):
            rotation = math.sin(t * 3) * 5

        elif state == "bath":
            rotation = math.sin(t * 4) * 3

        painter.translate(90, 160 + offset_y)

        painter.rotate(rotation)

        painter.scale(
            stretch_x * direction,
            stretch_y
        )

        painter.translate(-90, -160)

        dark = self.colors["dark"]
        body = self.colors["body"]
        face = self.colors["face"]

        self.ellipse(
            painter, dark,
            43, 142 + foot_motion, 38, 28
        )

        self.ellipse(
            painter, dark,
            99, 142 - foot_motion, 38, 28
        )

        self.ellipse(
            painter, dark,
            42, 110, 96, 55
        )

        self.ellipse(
            painter, body,
            52, 110, 76, 52
        )

        self.ellipse(
            painter, dark,
            28, 18, 42, 42
        )

        self.ellipse(
            painter, dark,
            110, 18, 42, 42
        )

        self.ellipse(
            painter, face,
            20, 35, 140, 110
        )

        blinking = (
            state == "sleep"
            or t % 4.5 > 4.32
        )

        if blinking:
            painter.setBrush(QColor("#333333"))

            painter.drawRoundedRect(
                QRectF(48, 84, 25, 5),
                2, 2
            )

            painter.drawRoundedRect(
                QRectF(107, 84, 25, 5),
                2, 2
            )

        elif self.character == "dudu":
            self.ellipse(
                painter, "#333333",
                43, 65, 32, 38
            )

            self.ellipse(
                painter, "#333333",
                105, 65, 32, 38
            )

            self.ellipse(
                painter, "#FFFFFF",
                54, 72, 10, 10
            )

            self.ellipse(
                painter, "#FFFFFF",
                115, 72, 10, 10
            )

        else:
            self.ellipse(
                painter, "#333333",
                52, 78, 14, 18
            )

            self.ellipse(
                painter, "#333333",
                114, 78, 14, 18
            )

        self.ellipse(
            painter, "#333333",
            82, 98, 16, 10
        )

        self.ellipse(
            painter, "#F4A7B9",
            33, 105, 23, 12
        )

        self.ellipse(
            painter, "#F4A7B9",
            124, 105, 23, 12
        )

        if state == "eat":
            mouth_height = (
                5 + abs(math.sin(t * 12)) * 8
            )

            self.ellipse(
                painter, "#69483C",
                83, 111, 14, mouth_height
            )

            self.ellipse(
                painter, "#E45B70",
                77, 125, 26, 25
            )

            self.ellipse(
                painter, "#58965A",
                85, 120, 12, 8
            )

        else:
            painter.setBrush(QColor("#59443D"))

            painter.drawRoundedRect(
                QRectF(85, 113, 10, 4),
                2, 2
            )

        painter.restore()

        painter.save()
        painter.scale(scale, scale)

        if state == "sleep":
            painter.setPen(QColor("#8C9EC7"))

            font = painter.font()
            font.setPixelSize(16)
            font.setBold(True)
            painter.setFont(font)

            for i in range(3):
                phase = (t * 0.7 + i / 3) % 1

                painter.setOpacity(1 - phase)

                painter.drawText(
                    int(120 + phase * 25),
                    int(65 - phase * 45),
                    "Z"
                )

        elif state in (
            "happy",
            "hug",
            "kiss",
            "reconcile"
        ):
            for i in range(4):
                phase = (t * 0.6 + i / 4) % 1

                x = 35 + i * 35
                y = 75 - phase * 60

                painter.setOpacity(1 - phase)

                self.heart(
                    painter,
                    x,
                    y,
                    10 + phase * 5
                )

        elif state == "bath":
            for i in range(8):
                phase = (t * 0.5 + i / 8) % 1

                x = 25 + (i * 31) % 130
                y = 165 - phase * 100

                radius = 5 + (i % 3) * 3

                painter.setOpacity(0.7)

                self.ellipse(
                    painter,
                    "#B9E5F2",
                    x,
                    y,
                    radius * 2,
                    radius * 2
                )

                self.ellipse(
                    painter,
                    "#FFFFFF",
                    x + 2,
                    y + 2,
                    4,
                    4
                )

        elif state in ("angry", "fight"):
            painter.setPen(QColor("#D85A5A"))

            font = painter.font()
            font.setPixelSize(22)
            font.setBold(True)
            painter.setFont(font)

            painter.drawText(140, 32, "!")

        painter.restore()