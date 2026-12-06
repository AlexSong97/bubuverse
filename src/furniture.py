from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QColor
from PySide6.QtWidgets import QWidget, QApplication, QMenu


FURNITURE = {
    "bed": {
        "name": "情侣小床",
        "emoji": "🛏️",
        "price": 80,
        "width": 380,
        "height": 110
    },
    "sofa": {
        "name": "爱心沙发",
        "emoji": "🛋️",
        "price": 60,
        "width": 240,
        "height": 130
    },
    "teddy": {
        "name": "玩具小熊",
        "emoji": "🧸",
        "price": 30,
        "width": 90,
        "height": 100
    },
    "plant": {
        "name": "小花盆",
        "emoji": "🪴",
        "price": 25,
        "width": 80,
        "height": 110
    },
    "rug": {
        "name": "奶油地毯",
        "emoji": "🟫",
        "price": 35,
        "width": 280,
        "height": 65
    },
    "table": {
        "name": "迷你桌子",
        "emoji": "🪑",
        "price": 40,
        "width": 150,
        "height": 110
    }
}


class FurnitureWidget(QWidget):
    position_changed = Signal(str, int, int)
    hide_requested = Signal(str)

    def __init__(self, furniture_id):
        super().__init__()

        self.furniture_id = furniture_id
        self.info = FURNITURE[furniture_id]
        self.drag_position = None

        self.setWindowTitle(self.info["name"])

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

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.setPen(Qt.PenStyle.NoPen)

        painter.scale(
            self.width() / 200,
            self.height() / 120
        )

        if self.furniture_id == "bed":
            self.draw_bed(painter)

        elif self.furniture_id == "sofa":
            self.draw_sofa(painter)

        elif self.furniture_id == "teddy":
            self.draw_teddy(painter)

        elif self.furniture_id == "plant":
            self.draw_plant(painter)

        elif self.furniture_id == "rug":
            self.draw_rug(painter)

        elif self.furniture_id == "table":
            self.draw_table(painter)

    def draw_bed(self, painter):
        painter.setBrush(QColor("#C99B76"))

        painter.drawRoundedRect(
            5, 10, 190, 100, 15, 15
        )

        painter.setBrush(QColor("#FFF4E8"))

        painter.drawRoundedRect(
            12, 18, 176, 84, 12, 12
        )

        painter.setBrush(QColor("#FFFFFF"))

        painter.drawRoundedRect(
            20, 22, 75, 30, 8, 8
        )

        painter.drawRoundedRect(
            105, 22, 75, 30, 8, 8
        )

        painter.setBrush(QColor("#ECA7B8"))

        painter.drawRoundedRect(
            15, 55, 170, 45, 10, 10
        )

        painter.setBrush(QColor("#F7CED9"))

        painter.drawEllipse(
            75, 62, 50, 28
        )

    def draw_sofa(self, painter):
        painter.setBrush(QColor("#D98FA7"))

        painter.drawRoundedRect(
            15, 10, 170, 85, 20, 20
        )

        painter.setBrush(QColor("#F5C7D5"))

        painter.drawRoundedRect(
            25, 20, 72, 55, 12, 12
        )

        painter.drawRoundedRect(
            103, 20, 72, 55, 12, 12
        )

        painter.setBrush(QColor("#ECA7B8"))

        painter.drawRoundedRect(
            10, 60, 180, 45, 15, 15
        )

        painter.setBrush(QColor("#C99B76"))

        painter.drawRoundedRect(
            25, 100, 20, 15, 4, 4
        )

        painter.drawRoundedRect(
            155, 100, 20, 15, 4, 4
        )

    def draw_teddy(self, painter):
        painter.setBrush(QColor("#936746"))

        painter.drawEllipse(30, 5, 50, 40)
        painter.drawEllipse(120, 5, 50, 40)

        painter.setBrush(QColor("#C99B76"))

        painter.drawEllipse(40, 65, 120, 50)
        painter.drawEllipse(25, 15, 150, 70)

        painter.setBrush(QColor("#E5BD98"))

        painter.drawEllipse(65, 48, 70, 30)

        painter.setBrush(QColor("#333333"))

        painter.drawEllipse(65, 38, 15, 15)
        painter.drawEllipse(120, 38, 15, 15)
        painter.drawEllipse(90, 55, 20, 10)

    def draw_plant(self, painter):
        painter.setBrush(QColor("#78A86C"))

        painter.drawRoundedRect(
            92, 15, 16, 70, 5, 5
        )

        painter.drawEllipse(30, 20, 75, 30)
        painter.drawEllipse(95, 8, 75, 30)
        painter.drawEllipse(95, 40, 65, 25)

        painter.setBrush(QColor("#DCA08C"))

        painter.drawRoundedRect(
            45, 72, 110, 43, 10, 10
        )

        painter.setBrush(QColor("#E9B4A0"))

        painter.drawRoundedRect(
            35, 65, 130, 15, 5, 5
        )

    def draw_rug(self, painter):
        painter.setBrush(QColor("#D9B99B"))

        painter.drawEllipse(3, 8, 194, 104)

        painter.setBrush(QColor("#FFF0D9"))

        painter.drawEllipse(12, 17, 176, 86)

        painter.setBrush(QColor("#F5C7D5"))

        painter.drawEllipse(55, 35, 90, 50)

    def draw_table(self, painter):
        painter.setBrush(QColor("#936746"))

        painter.drawRoundedRect(
            25, 35, 20, 80, 5, 5
        )

        painter.drawRoundedRect(
            155, 35, 20, 80, 5, 5
        )

        painter.setBrush(QColor("#C99B76"))

        painter.drawRoundedRect(
            5, 15, 190, 35, 10, 10
        )

        painter.setBrush(QColor("#E5BD98"))

        painter.drawRoundedRect(
            12, 15, 176, 20, 8, 8
        )

    def clamp_position(self):
        screen = QApplication.screenAt(
            self.frameGeometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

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
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None

            self.clamp_position()

            self.position_changed.emit(
                self.furniture_id,
                self.x(),
                self.y()
            )

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        title = menu.addAction(
            self.info["name"]
        )

        title.setEnabled(False)

        menu.addSeparator()

        menu.addAction(
            "收起家具",
            lambda: self.hide_requested.emit(
                self.furniture_id
            )
        )

        menu.exec(event.globalPos())