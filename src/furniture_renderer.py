from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (
    QColor,
    QPen,
    QPainterPath,
    QPolygonF
)


class FurnitureRenderer:
    def __init__(self, painter):
        self.p = painter

    def rect(self, x, y, w, h, color, radius=8):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(color))

        self.p.drawRoundedRect(
            QRectF(x, y, w, h),
            radius,
            radius
        )

    def ellipse(self, x, y, w, h, color):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(color))

        self.p.drawEllipse(
            QRectF(x, y, w, h)
        )

    def line(self, x1, y1, x2, y2, color, width=3):
        pen = QPen(QColor(color))
        pen.setWidthF(width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)

        self.p.setPen(pen)

        self.p.drawLine(
            QPointF(x1, y1),
            QPointF(x2, y2)
        )

        self.p.setPen(Qt.PenStyle.NoPen)

    def polygon(self, points, color):
        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(color))

        self.p.drawPolygon(
            QPolygonF([
                QPointF(x, y)
                for x, y in points
            ])
        )

    def heart(self, x, y, size, color):
        self.p.save()

        self.p.translate(x, y)
        self.p.scale(size / 100, size / 100)

        path = QPainterPath()

        path.moveTo(50, 90)

        path.cubicTo(
            -20, 45, 5, -15, 50, 25
        )

        path.cubicTo(
            95, -15, 120, 45, 50, 90
        )

        path.closeSubpath()

        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor(color))
        self.p.drawPath(path)

        self.p.restore()

    def smell(self, x, y, count=3):
        pen = QPen(QColor("#91AA66"))

        pen.setWidthF(3)

        pen.setCapStyle(
            Qt.PenCapStyle.RoundCap
        )

        self.p.setPen(pen)
        self.p.setBrush(Qt.BrushStyle.NoBrush)

        for i in range(count):
            offset = x + i * 23

            path = QPainterPath()

            path.moveTo(offset, y + 22)

            path.cubicTo(
                offset - 15, y + 12,
                offset + 15, y + 8,
                offset, y
            )

            self.p.drawPath(path)

        self.p.setPen(Qt.PenStyle.NoPen)

    def sparkle(self, x, y, size=10):
        self.polygon([
            (x, y - size),
            (x + size / 3, y - size / 3),
            (x + size, y),
            (x + size / 3, y + size / 3),
            (x, y + size),
            (x - size / 3, y + size / 3),
            (x - size, y),
            (x - size / 3, y - size / 3)
        ], "#F4D28A")

    def draw(self, style):
        method = getattr(
            self,
            f"draw_{style}",
            None
        )

        if method is None:
            self.draw_teddy()
            return

        method()

    # Original furniture

    def draw_bed(self):
        self.rect(5, 10, 190, 100, "#C99B76", 15)
        self.rect(12, 18, 176, 84, "#FFF4E8", 12)

        self.rect(20, 22, 75, 30, "#FFFFFF")
        self.rect(105, 22, 75, 30, "#FFFFFF")

        self.rect(15, 55, 170, 45, "#ECA7B8", 10)

        self.ellipse(
            75, 62, 50, 28, "#F7CED9"
        )

    def draw_sofa(self):
        self.rect(15, 10, 170, 85, "#D98FA7", 20)

        self.rect(25, 20, 72, 55, "#F5C7D5", 12)
        self.rect(103, 20, 72, 55, "#F5C7D5", 12)

        self.rect(10, 60, 180, 45, "#ECA7B8", 15)

        self.rect(25, 100, 20, 15, "#C99B76", 4)
        self.rect(155, 100, 20, 15, "#C99B76", 4)

    def draw_teddy(self):
        self.ellipse(30, 5, 50, 40, "#936746")
        self.ellipse(120, 5, 50, 40, "#936746")

        self.ellipse(40, 65, 120, 50, "#C99B76")
        self.ellipse(25, 15, 150, 70, "#C99B76")

        self.ellipse(65, 48, 70, 30, "#E5BD98")

        self.ellipse(65, 38, 15, 15, "#333333")
        self.ellipse(120, 38, 15, 15, "#333333")
        self.ellipse(90, 55, 20, 10, "#333333")

    def draw_plant(self):
        self.rect(92, 15, 16, 70, "#78A86C", 5)

        self.ellipse(30, 20, 75, 30, "#78A86C")
        self.ellipse(95, 8, 75, 30, "#78A86C")
        self.ellipse(95, 40, 65, 25, "#78A86C")

        self.rect(45, 72, 110, 43, "#DCA08C", 10)
        self.rect(35, 65, 130, 15, "#E9B4A0", 5)

    def draw_rug(self):
        self.ellipse(3, 8, 194, 104, "#D9B99B")
        self.ellipse(12, 17, 176, 86, "#FFF0D9")
        self.ellipse(55, 35, 90, 50, "#F5C7D5")

    def draw_table(self):
        self.rect(25, 35, 20, 80, "#936746", 5)
        self.rect(155, 35, 20, 80, "#936746", 5)

        self.rect(5, 15, 190, 35, "#C99B76", 10)
        self.rect(12, 15, 176, 20, "#E5BD98")

    # Bubu furniture

    def draw_socks(self):
        for x, y, angle in [
            (45, 40, -18),
            (110, 43, 15)
        ]:
            self.p.save()

            self.p.translate(x, y)
            self.p.rotate(angle)

            self.rect(
                0, 0, 38, 58,
                "#B5A28A", 8
            )

            self.rect(
                0, 42, 65, 27,
                "#B5A28A", 12
            )

            self.rect(
                0, 0, 38, 13,
                "#88745F", 4
            )

            self.ellipse(
                43, 47, 19, 17,
                "#8F7B64"
            )

            self.p.restore()

        self.smell(65, 5, 3)

    def draw_slippers(self):
        for x in (35, 110):
            self.rect(
                x, 38, 55, 76,
                "#B59A7C", 23
            )

            self.rect(
                x + 3, 48, 49, 31,
                "#80694F", 12
            )

            self.ellipse(
                x + 14, 88, 28, 16,
                "#9B8267"
            )

        self.smell(52, 5, 4)

    def draw_noodle_pot(self):
        self.rect(20, 62, 25, 12, "#795548")
        self.rect(155, 62, 25, 12, "#795548")

        self.ellipse(
            35, 48, 130, 65, "#9D684D"
        )

        self.ellipse(
            32, 42, 136, 35, "#684B3D"
        )

        self.ellipse(
            39, 47, 122, 24, "#C96B45"
        )

        for x in range(48, 140, 18):
            self.line(
                x, 55,
                x + 12, 62,
                "#F7D998", 4
            )

        for x, y in [
            (58, 57),
            (102, 51),
            (130, 58)
        ]:
            self.ellipse(
                x, y, 9, 7, "#739451"
            )

        self.line(
            124, 61, 165, 9,
            "#795548", 4
        )

        self.line(
            136, 61, 176, 12,
            "#795548", 4
        )

        self.smell(55, 7, 3)

    def draw_messy_bed(self):
        self.rect(
            5, 20, 190, 94,
            "#A98262", 12
        )

        self.rect(
            13, 27, 174, 79,
            "#E8DCCB", 10
        )

        self.p.save()
        self.p.translate(25, 25)
        self.p.rotate(-10)

        self.rect(
            0, 0, 70, 33,
            "#C9BAA4", 8
        )

        self.p.restore()

        self.polygon([
            (15, 70),
            (50, 55),
            (82, 68),
            (125, 47),
            (181, 64),
            (178, 105),
            (110, 96),
            (64, 110),
            (20, 98)
        ], "#9DAD8C")

        self.line(
            40, 77, 75, 90,
            "#7F9371", 3
        )

        self.line(
            120, 65, 148, 83,
            "#7F9371", 3
        )

        self.smell(110, 5, 3)

    def draw_trash_bin(self):
        self.polygon([
            (48, 35),
            (152, 35),
            (139, 112),
            (61, 112)
        ], "#9A9B83")

        self.rect(
            39, 28, 122, 16,
            "#747761", 5
        )

        self.rect(
            80, 19, 40, 12,
            "#747761", 5
        )

        for x in (75, 100, 125):
            self.line(
                x, 51, x, 99,
                "#777B65", 4
            )

        self.smell(66, 0, 3)

    def draw_lazy_sofa(self):
        self.rect(
            18, 18, 164, 82,
            "#98775C", 25
        )

        self.rect(
            32, 27, 136, 56,
            "#B8997B", 18
        )

        self.rect(
            10, 65, 180, 42,
            "#A88466", 18
        )

        self.rect(
            10, 45, 27, 54,
            "#806149", 12
        )

        self.rect(
            163, 45, 27, 54,
            "#806149", 12
        )

        self.rect(
            30, 104, 20, 12,
            "#694C39", 4
        )

        self.rect(
            150, 104, 20, 12,
            "#694C39", 4
        )

        self.ellipse(
            68, 62, 65, 27,
            "#C5AF91"
        )

    def draw_hotpot(self):
        self.rect(
            25, 55, 20, 62,
            "#795548", 5
        )

        self.rect(
            155, 55, 20, 62,
            "#795548", 5
        )

        self.rect(
            5, 45, 190, 26,
            "#B98A61", 9
        )

        self.ellipse(
            52, 24, 96, 47,
            "#777777"
        )

        self.ellipse(
            59, 24, 82, 30,
            "#B84631"
        )

        for x, y in [
            (70, 30),
            (90, 38),
            (116, 29)
        ]:
            self.ellipse(
                x, y, 16, 8,
                "#E76C42"
            )

        self.ellipse(
            15, 38, 32, 15,
            "#FFF0D5"
        )

        self.ellipse(
            153, 38, 32, 15,
            "#FFF0D5"
        )

        self.smell(78, 0, 3)

    def draw_stinky_pillow(self):
        self.rect(
            20, 30, 160, 83,
            "#B6A58E", 30
        )

        self.rect(
            30, 39, 140, 64,
            "#C7B79E", 25
        )

        self.ellipse(
            55, 55, 26, 20,
            "#9F8C72"
        )

        self.ellipse(
            120, 76, 30, 18,
            "#A49379"
        )

        self.smell(65, 2, 4)

    # Dudu furniture

    def draw_princess_bed(self):
        self.rect(
            8, 12, 184, 101,
            "#D98DAA", 16
        )

        self.rect(
            17, 22, 166, 83,
            "#FFF4F7", 12
        )

        self.rect(
            26, 28, 67, 29,
            "#FFFFFF", 10
        )

        self.rect(
            107, 28, 67, 29,
            "#FFFFFF", 10
        )

        self.rect(
            18, 59, 164, 44,
            "#F2B9CF", 12
        )

        self.heart(
            78, 62, 44,
            "#D9799E"
        )

        self.ellipse(
            3, 5, 16, 16,
            "#F5D6A2"
        )

        self.ellipse(
            181, 5, 16, 16,
            "#F5D6A2"
        )

        self.sparkle(30, 76, 7)
        self.sparkle(170, 82, 7)

    def draw_vanity(self):
        self.ellipse(
            58, 2, 84, 70,
            "#DDA5C0"
        )

        self.ellipse(
            66, 9, 68, 56,
            "#DCEFF4"
        )

        self.line(
            80, 18, 103, 37,
            "#FFFFFF", 4
        )

        self.rect(
            22, 65, 156, 32,
            "#E5B2C9", 8
        )

        self.rect(
            30, 94, 14, 23,
            "#C58EA8", 4
        )

        self.rect(
            156, 94, 14, 23,
            "#C58EA8", 4
        )

        self.rect(
            58, 71, 84, 18,
            "#F5D4E3", 5
        )

        self.ellipse(
            95, 75, 10, 10,
            "#D5B47C"
        )

        self.rect(
            32, 43, 18, 23,
            "#EFAFC8", 5
        )

        self.rect(
            37, 37, 8, 8,
            "#D5B47C", 2
        )

        self.sparkle(155, 35, 8)

    def draw_bow_mirror(self):
        self.ellipse(
            34, 10, 132, 98,
            "#DCA3BD"
        )

        self.ellipse(
            45, 20, 110, 78,
            "#E3F2F5"
        )

        self.line(
            65, 30, 90, 53,
            "#FFFFFF", 5
        )

        self.line(
            78, 25, 105, 49,
            "#FFFFFF", 3
        )

        self.polygon([
            (100, 17),
            (58, 1),
            (55, 32)
        ], "#E58FAB")

        self.polygon([
            (100, 17),
            (142, 1),
            (145, 32)
        ], "#E58FAB")

        self.ellipse(
            91, 8, 18, 18,
            "#C96F91"
        )

        self.sparkle(148, 55, 9)

    def draw_strawberry_pillow(self):
        path = QPainterPath()

        path.moveTo(100, 112)

        path.cubicTo(
            15, 65, 20, 10, 100, 28
        )

        path.cubicTo(
            180, 10, 185, 65, 100, 112
        )

        self.p.setPen(Qt.PenStyle.NoPen)
        self.p.setBrush(QColor("#E88DA2"))
        self.p.drawPath(path)

        self.polygon([
            (100, 30),
            (55, 9),
            (85, 12),
            (100, 1),
            (113, 12),
            (145, 9)
        ], "#83B98A")

        for x, y in [
            (55, 44),
            (95, 43),
            (135, 44),
            (75, 65),
            (115, 65),
            (95, 87)
        ]:
            self.ellipse(
                x, y, 6, 9,
                "#FFE7B0"
            )

    def draw_flower_vase(self):
        for x, y in [
            (50, 25),
            (100, 15),
            (150, 30)
        ]:
            self.line(
                x, y + 12,
                100, 85,
                "#82AB78", 5
            )

            for dx, dy in [
                (-14, 0),
                (14, 0),
                (0, -14),
                (0, 14)
            ]:
                self.ellipse(
                    x + dx - 12,
                    y + dy - 12,
                    24, 24,
                    "#ECA7BD"
                )

            self.ellipse(
                x - 8, y - 8,
                16, 16,
                "#F8D68B"
            )

        self.rect(
            60, 65, 80, 50,
            "#D9C8E9", 20
        )

        self.rect(
            77, 60, 46, 13,
            "#C1ADD7", 5
        )

        self.heart(
            86, 80, 28,
            "#F7D4E3"
        )

    def draw_perfume(self):
        self.rect(
            48, 42, 104, 73,
            "#F0BBD5", 20
        )

        self.rect(
            84, 24, 32, 23,
            "#D5B47C", 4
        )

        self.rect(
            75, 8, 50, 19,
            "#CDA6BE", 5
        )

        self.rect(
            63, 60, 74, 38,
            "#FFF6F9", 6
        )

        self.heart(
            84, 63, 32,
            "#D98DAA"
        )

        self.sparkle(35, 40, 10)
        self.sparkle(165, 55, 9)

    def draw_tea_table(self):
        self.rect(
            28, 61, 14, 56,
            "#CDA3B6", 5
        )

        self.rect(
            158, 61, 14, 56,
            "#CDA3B6", 5
        )

        self.rect(
            10, 50, 180, 24,
            "#F0C6D8", 10
        )

        self.ellipse(
            12, 39, 176, 27,
            "#FFF2F6"
        )

        self.ellipse(
            75, 20, 50, 35,
            "#E7C9E8"
        )

        self.rect(
            86, 14, 28, 8,
            "#C6A4CD", 4
        )

        self.polygon([
            (80, 30),
            (57, 21),
            (66, 43)
        ], "#E7C9E8")

        self.ellipse(
            116, 25, 22, 24,
            "#C6A4CD"
        )

        self.ellipse(
            122, 30, 10, 14,
            "#FFF2F6"
        )

        for x in (28, 147):
            self.ellipse(
                x - 6, 46, 30, 9,
                "#D9BDD4"
            )

            self.rect(
                x, 31, 19, 20,
                "#F5D4E3", 5
            )

        self.sparkle(172, 13, 7)

    def draw_wardrobe(self):
        self.rect(
            18, 5, 164, 108,
            "#D6A1BA", 12
        )

        self.rect(
            28, 14, 69, 90,
            "#F5D5E4", 8
        )

        self.rect(
            103, 14, 69, 90,
            "#F5D5E4", 8
        )

        self.ellipse(
            83, 54, 9, 12,
            "#D5B47C"
        )

        self.ellipse(
            108, 54, 9, 12,
            "#D5B47C"
        )

        self.heart(
            44, 23, 36,
            "#E9ABC5"
        )

        self.heart(
            120, 23, 36,
            "#E9ABC5"
        )

        self.rect(
            30, 108, 15, 10,
            "#B8869D", 3
        )

        self.rect(
            155, 108, 15, 10,
            "#B8869D", 3
        )

    # Couple furniture

    def draw_heart_bed(self):
        self.draw_princess_bed()

        self.heart(
            35, 65, 34,
            "#E28CA8"
        )

        self.heart(
            131, 65, 34,
            "#E28CA8"
        )

    def draw_couple_sofa(self):
        self.draw_sofa()

        self.heart(
            39, 27, 40,
            "#D98FA7"
        )

        self.heart(
            121, 27, 40,
            "#D98FA7"
        )

        self.heart(
            80, 70, 40,
            "#F9D8E5"
        )

    def draw_couple_table(self):
        self.rect(
            25, 58, 18, 59,
            "#A67C60", 5
        )

        self.rect(
            157, 58, 18, 59,
            "#A67C60", 5
        )

        self.rect(
            5, 46, 190, 29,
            "#D9AE92", 10
        )

        self.ellipse(
            12, 35, 176, 31,
            "#F4DDCC"
        )

        self.ellipse(
            27, 31, 55, 30,
            "#B46E4E"
        )

        self.ellipse(
            30, 29, 49, 19,
            "#D98D56"
        )

        for x in (37, 48, 59):
            self.line(
                x, 35, x + 8, 40,
                "#F7D998", 3
            )

        self.rect(
            119, 28, 55, 32,
            "#E9B5C9", 7
        )

        self.rect(
            125, 33, 43, 22,
            "#FFF2E4", 5
        )

        self.heart(
            137, 34, 20,
            "#E68EA8"
        )

        self.heart(
            87, 50, 26,
            "#D98DAA"
        )

    def draw_photo_wall(self):
        self.rect(
            10, 8, 180, 105,
            "#D8B49B", 12
        )

        self.rect(
            18, 16, 164, 89,
            "#FFF4E8", 8
        )

        for x, color in [
            (30, "#C99B76"),
            (108, "#FFF8EF")
        ]:
            self.rect(
                x, 27, 62, 65,
                "#E8B7C8", 5
            )

            self.rect(
                x + 5, 32, 52, 55,
                "#FFFFFF", 4
            )

            self.ellipse(
                x + 8, 40, 17, 17,
                color
            )

            self.ellipse(
                x + 37, 40, 17, 17,
                color
            )

            self.ellipse(
                x + 10, 44, 42, 35,
                color
            )

            self.ellipse(
                x + 21, 55, 5, 5,
                "#49382E"
            )

            self.ellipse(
                x + 36, 55, 5, 5,
                "#49382E"
            )

            self.ellipse(
                x + 28, 63, 6, 4,
                "#49382E"
            )

        self.heart(
            87, 6, 26,
            "#E58FAB"
        )

    def draw_bathtub(self):
        self.rect(
            30, 91, 19, 25,
            "#CFA9B6", 6
        )

        self.rect(
            151, 91, 19, 25,
            "#CFA9B6", 6
        )

        self.rect(
            12, 44, 176, 62,
            "#F1BCD0", 25
        )

        self.ellipse(
            10, 33, 180, 37,
            "#D3A4BA"
        )

        self.ellipse(
            18, 39, 164, 25,
            "#B8DFEB"
        )

        for x, y, size in [
            (25, 27, 25),
            (50, 36, 30),
            (78, 17, 36),
            (111, 28, 30),
            (140, 36, 27)
        ]:
            self.ellipse(
                x, y, size, size,
                "#F8FFFF"
            )

        self.heart(
            84, 72, 32,
            "#D98DAA"
        )

    def draw_star_lamp(self):
        self.rect(
            92, 65, 16, 40,
            "#D6B28B", 6
        )

        self.ellipse(
            48, 98, 104, 18,
            "#D6B28B"
        )

        self.polygon([
            (100, 3),
            (119, 34),
            (157, 40),
            (130, 64),
            (136, 99),
            (100, 82),
            (64, 99),
            (70, 64),
            (43, 40),
            (81, 34)
        ], "#F7D98D")

        self.ellipse(
            82, 48, 6, 7,
            "#795548"
        )

        self.ellipse(
            112, 48, 6, 7,
            "#795548"
        )

        self.ellipse(
            73, 59, 12, 7,
            "#ECA7B8"
        )

        self.ellipse(
            115, 59, 12, 7,
            "#ECA7B8"
        )

        path = QPainterPath()

        path.moveTo(91, 62)
        path.quadTo(100, 73, 109, 62)

        pen = QPen(QColor("#795548"))
        pen.setWidthF(2.5)

        self.p.setPen(pen)
        self.p.setBrush(Qt.BrushStyle.NoBrush)
        self.p.drawPath(path)

        self.p.setPen(Qt.PenStyle.NoPen)

        self.sparkle(30, 20, 9)
        self.sparkle(171, 24, 9)