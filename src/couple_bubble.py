from PySide6.QtCore import (
    Qt,
    QTimer,
    QEvent
)

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QFrame,
    QApplication
)


CHARACTER_STYLES = {
    "bubu": {
        "name": "布布",
        "background": "#FFF6E9",
        "border": "#C99B76",
        "title": "#936746",
        "text": "#634936"
    },

    "dudu": {
        "name": "一二",
        "background": "#FFF0F5",
        "border": "#E5A0BB",
        "title": "#B95E83",
        "text": "#79435C"
    }
}


DEFAULT_DURATION = 3500
MAX_BUBBLE_WIDTH = 280
BUBBLE_GAP = 8


class CoupleBubble(QWidget):
    def __init__(self, animation_window):
        super().__init__()

        self.animation_window = animation_window

        self.character = None
        self.message = ""

        self.stopped = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.WindowTransparentForInput
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_ShowWithoutActivating
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.clear)

        self.build_ui()

        self.animation_window.installEventFilter(self)

        self.hide()

    def build_ui(self):
        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)

        self.frame = QFrame()
        self.frame.setObjectName("coupleBubble")

        frame_layout = QVBoxLayout(self.frame)

        frame_layout.setContentsMargins(
            12, 8, 12, 10
        )

        frame_layout.setSpacing(4)

        self.name_label = QLabel()

        self.name_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.message_label = QLabel()

        self.message_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.message_label.setWordWrap(True)

        self.message_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        frame_layout.addWidget(self.name_label)
        frame_layout.addWidget(self.message_label)

        layout.addWidget(self.frame)

        self.apply_style("bubu")

    def apply_style(self, character):
        style = CHARACTER_STYLES[character]

        self.frame.setStyleSheet(
            "QFrame#coupleBubble {"
            f"background-color: {style['background']};"
            f"border: 1px solid {style['border']};"
            "border-radius: 12px;"
            "}"
        )

        self.name_label.setStyleSheet(
            f"color: {style['title']};"
            "font-size: 12px;"
            "font-weight: bold;"
            "background: transparent;"
            "border: none;"
        )

        self.message_label.setStyleSheet(
            f"color: {style['text']};"
            "font-size: 14px;"
            "background: transparent;"
            "border: none;"
        )

        self.name_label.setText(
            style["name"]
        )

    def get_screen(self):
        screen = QApplication.screenAt(
            self.animation_window.geometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

        return screen

    def resize_to_message(self):
        screen = self.get_screen()

        max_width = MAX_BUBBLE_WIDTH

        if screen is not None:
            max_width = min(
                max_width,
                screen.availableGeometry().width()
            )

        content_limit = max(1, max_width - 26)

        metrics = self.message_label.fontMetrics()

        natural_width = max(
            metrics.horizontalAdvance(line)
            for line in self.message.splitlines()
        )

        content_width = min(
            content_limit,
            max(90, natural_width)
        )

        self.message_label.setFixedWidth(
            content_width
        )

        self.message_label.setMinimumHeight(0)

        content_height = (
            self.message_label.heightForWidth(
                content_width
            )
        )

        self.message_label.setFixedHeight(
            max(
                metrics.height(),
                content_height
            )
        )

        self.frame.layout().activate()
        self.layout().activate()

        self.setFixedSize(
            self.layout().sizeHint()
        )

    def follow_window(self):
        if self.stopped:
            return

        if not self.animation_window.isVisible():
            self.clear()
            return

        screen = self.get_screen()

        if screen is None:
            return

        area = screen.availableGeometry()

        target = self.animation_window.geometry()

        x = (
            target.center().x()
            - self.width() // 2
        )

        y = (
            target.top()
            - self.height()
            - BUBBLE_GAP
        )

        if y < area.top():
            y = target.bottom() + BUBBLE_GAP

        x = max(
            area.left(),
            min(
                x,
                area.right() - self.width() + 1
            )
        )

        y = max(
            area.top(),
            min(
                y,
                area.bottom() - self.height() + 1
            )
        )

        self.move(x, y)

    def say(
        self,
        character,
        message,
        duration=DEFAULT_DURATION
    ):
        if self.stopped:
            return False

        if character not in CHARACTER_STYLES:
            return False

        if not isinstance(message, str):
            return False

        message = message.strip()

        if not message:
            return False

        if not self.animation_window.active:
            return False

        if not self.animation_window.isVisible():
            return False

        duration = max(
            500,
            min(10000, int(duration))
        )

        self.timer.stop()

        self.character = character
        self.message = message

        self.apply_style(character)

        self.message_label.setText(message)

        self.resize_to_message()

        self.follow_window()

        self.show()
        self.raise_()

        self.timer.start(duration)

        return True

    def clear(self):
        self.timer.stop()

        self.character = None
        self.message = ""

        self.message_label.clear()
        self.name_label.clear()

        self.hide()

    def eventFilter(self, watched, event):
        if watched is self.animation_window:
            event_type = event.type()

            if event_type in (
                QEvent.Type.Hide,
                QEvent.Type.Close
            ):
                self.clear()

            elif event_type in (
                QEvent.Type.Move,
                QEvent.Type.Resize
            ):
                if self.isVisible():
                    self.follow_window()

        return super().eventFilter(
            watched,
            event
        )

    def snapshot(self):
        return {
            "visible": self.isVisible(),
            "character": self.character,
            "message": self.message,

            "remaining_ms": max(
                0,
                self.timer.remainingTime()
            )
        }

    def stop(self):
        if self.stopped:
            return

        self.stopped = True

        self.clear()

        self.animation_window.removeEventFilter(
            self
        )

        self.close()
