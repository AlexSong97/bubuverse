from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QApplication


class SpeechBubble(QLabel):
    def __init__(self, pet):
        super().__init__(pet)

        self.pet = pet

        self.setWindowFlags(
            Qt.WindowType.ToolTip
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setWordWrap(True)
        self.setMaximumWidth(240)

        self.setStyleSheet("""
            QLabel {
                background-color: #FFF8EF;
                color: #59463B;
                border: 1px solid #E5C8B0;
                border-radius: 12px;
                padding: 10px;
                font-size: 14px;
            }
        """)

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)

        self.hide()

    def follow_pet(self):
        if not self.isVisible():
            return

        x = self.pet.x() + (
            self.pet.width() - self.width()
        ) // 2

        y = self.pet.y() - self.height() - 8

        screen = QApplication.screenAt(
            self.pet.frameGeometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

        area = screen.availableGeometry()

        x = max(
            area.left(),
            min(x, area.right() - self.width() + 1)
        )

        y = max(area.top(), y)

        self.move(x, y)

    def say(self, message, duration=3000):
        self.setText(message)
        self.adjustSize()
        self.show()
        self.follow_pet()
        self.timer.start(duration)