import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QMenu,
    QMessageBox
)

from src.config import (
    DEFAULT_SIZE,
    PET_SIZES,
    PET_COLORS
)

from src.animation import AnimationEngine
from src.physics import PhysicsEngine
from src.behavior import BehaviorEngine
from src.bubble import SpeechBubble
from src.procedural_animation import ProceduralAnimation
from src.asset_manager import assets


PET_NAMES = {
    "bubu": "布布",
    "dudu": "一二"
}


STAT_NAMES = {
    "Hunger": "饱腹度",
    "Mood": "心情",
    "Energy": "体力",
    "Affection": "亲密度",
    "Cleanliness": "清洁度"
}


SIZE_NAMES = {
    "Mini": "迷你",
    "Small": "小号",
    "Normal": "标准",
    "Large": "大号"
}


ANIMATION_NAMES = {
    "idle": "待机",
    "walk": "行走",
    "sleep": "睡觉",
    "eat": "吃饭",
    "happy": "开心",
    "angry": "生气",
    "bath": "洗澡",
    "fall": "下落",
    "drag": "拖拽",
    "hug": "拥抱",
    "kiss": "亲吻",
    "chase": "追逐",
    "fight": "打闹",
    "comfort": "安慰",
    "reconcile": "和好"
}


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

        self.setWindowTitle(
            PET_NAMES[character]
        )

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
            0,
            0,
            self.pet_size,
            self.pet_size
        )

        self.label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.procedural = ProceduralAnimation(
            self.character,
            self.colors
        )

        self.animation = AnimationEngine(
            self.label,
            self.character,
            self.pet_size
        )

        self.physics = PhysicsEngine(self)
        self.bubble = SpeechBubble(self)
        self.behavior = BehaviorEngine(self)

        self.play_animation("idle")

    def showEvent(self, event):
        super().showEvent(event)

        if hasattr(self, "physics"):
            self.physics.sync_position()

        if hasattr(self, "animation"):
            self.animation.resume()

    def hideEvent(self, event):
        if hasattr(self, "animation"):
            self.animation.pause()

        super().hideEvent(event)

    def moveEvent(self, event):
        super().moveEvent(event)

        if hasattr(self, "bubble"):
            self.bubble.follow_pet()

        if (
            hasattr(self, "behavior")
            and hasattr(self, "animation")
            and self.behavior.state == "couple"
            and self.animation.current_animation == "walk"
        ):
            distance = (
                event.pos().x()
                - event.oldPos().x()
            )

            if distance != 0:
                self.animation.set_direction(
                    distance
                )

    def closeEvent(self, event):
        self.behavior.timer.stop()
        self.physics.timer.stop()
        self.bubble.hide()
        self.animation.stop()

        super().closeEvent(event)

    def say(self, message):
        self.bubble.say(message)

    def play_animation(self, name):
        self.animation.play(name)
        self.update()

    def resize_pet(self, size):
        self.pet_size = size

        self.setFixedSize(
            size,
            size
        )

        self.label.setGeometry(
            0,
            0,
            size,
            size
        )

        self.animation.resize(size)
        self.physics.sync_position()
        self.bubble.follow_pet()

        self.update()

    def show_message(self, title, message):
        box = QMessageBox(self)

        box.setWindowTitle(title)

        box.setTextFormat(
            Qt.TextFormat.PlainText
        )

        box.setText(message)

        box.setIcon(
            QMessageBox.Icon.Information
        )

        box.addButton(
            "确定",
            QMessageBox.ButtonRole.AcceptRole
        )

        box.exec()

    def show_stats(self):
        stats = self.behavior.stats.snapshot()

        lines = []

        for name, value in stats.items():
            display_name = STAT_NAMES.get(
                name,
                name
            )

            lines.append(
                f"{display_name}：{value}/100"
            )

        message = "\n".join(lines)

        self.show_message(
            f"{PET_NAMES[self.character]}的状态",
            message
        )

    def show_animation_assets(self):
        results = assets.scan()

        animations = results[self.character]

        lines = []
        available = 0

        for name, exists in animations.items():
            display_name = ANIMATION_NAMES.get(
                name,
                name
            )

            if exists:
                status = "已加载动画"
                available += 1

            else:
                status = "程序绘制"

            lines.append(
                f"{display_name}：{status}"
            )

        message = (
            f"角色：{PET_NAMES[self.character]}\n"
            f"可用动画：{available}/{len(animations)}"
            "\n\n"
            + "\n".join(lines)
        )

        self.show_message(
            "动画资源",
            message
        )

    def reload_animation_assets(self):
        current = (
            self.animation.current_animation
            or "idle"
        )

        assets.clear()

        self.animation.stop()

        self.play_animation(current)

        self.say("动画资源更新啦！")

    def paintEvent(self, event):
        if not hasattr(self, "animation"):
            return

        if self.animation.movie is not None:
            return

        painter = QPainter(self)

        self.procedural.draw(
            painter,
            self.pet_size,
            self.animation.current_animation or "idle",
            self.animation.elapsed(),
            self.animation.direction
        )

        painter.end()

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
            position = (
                event.globalPosition().toPoint()
            )

            distance = (
                position - self.press_position
            ).manhattanLength()

            if distance > 5:
                if not self.was_dragged:
                    self.behavior.interrupt()

                    self.was_dragged = True

                    self.play_animation("drag")

            if self.was_dragged:
                self.move(
                    position - self.drag_position
                )

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None

            self.physics.end_drag()

            elapsed = (
                time.monotonic()
                - self.press_time
            )

            if (
                not self.was_dragged
                and elapsed < 0.5
            ):
                self.behavior.on_click()

            else:
                self.play_animation("idle")

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        title = menu.addAction(
            PET_NAMES[self.character]
        )

        title.setEnabled(False)

        menu.addSeparator()

        menu.addAction(
            "喂食",
            self.behavior.feed
        )

        menu.addAction(
            "睡觉",
            self.behavior.sleep
        )

        menu.addAction(
            "叫醒",
            self.behavior.finish_action
        )

        menu.addAction(
            "查看宠物状态",
            self.show_stats
        )

        menu.addSeparator()

        if self.physics.enabled:
            menu.addAction(
                "暂停移动",
                self.physics.toggle
            )

        else:
            menu.addAction(
                "恢复移动",
                self.physics.toggle
            )

        size_menu = menu.addMenu(
            "宠物大小"
        )

        for name, size in PET_SIZES.items():
            display_name = SIZE_NAMES.get(
                name,
                name
            )

            action = size_menu.addAction(
                f"{display_name}（{size} px）"
            )

            action.setCheckable(True)

            action.setChecked(
                self.pet_size == size
            )

            action.triggered.connect(
                lambda checked=False, s=size:
                self.resize_pet(s)
            )

        animation_menu = menu.addMenu(
            "动画管理"
        )

        animation_menu.addAction(
            "查看动画资源",
            self.show_animation_assets
        )

        animation_menu.addAction(
            "重新加载动画",
            self.reload_animation_assets
        )

        menu.addSeparator()

        menu.addAction(
            "退出游戏",
            self.exit_requested.emit
        )

        menu.exec(event.globalPos())