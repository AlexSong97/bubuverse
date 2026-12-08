from PySide6.QtGui import (
    QShortcut,
    QKeySequence,
    QPixmap,
    QPainter,
    QColor,
    QIcon
)

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox,
    QSystemTrayIcon,
    QMenu
)

from src.pet import DesktopPet

from src.config import (
    SCREEN_MARGIN,
    PET_SPACING
)

from src.interaction import InteractionEngine
from src.environment import EnvironmentEngine
from src.life import LifeEngine
from src.care_window import CareWindow


class PetManager:
    def __init__(self):
        self.pets = []
        self.interaction = None
        self.environment = None
        self.life = None
        self.care_window = None

        self.shortcuts = []

        self.tray = None
        self.tray_menu = None

        self.environment_action = None
        self.fullscreen_action = None

        self.shutting_down = False

    def start(self):
        bubu = DesktopPet("bubu")
        dudu = DesktopPet("dudu")

        self.pets.append(bubu)
        self.pets.append(dudu)

        screen = QApplication.primaryScreen()
        geometry = screen.availableGeometry()

        x = (
            geometry.x()
            + geometry.width()
            - SCREEN_MARGIN
        )

        bottom = (
            geometry.y()
            + geometry.height()
        )

        for pet in self.pets:
            x -= pet.width()

            y = (
                bottom
                - pet.height()
                - SCREEN_MARGIN
            )

            pet.move(x, y)

            pet.exit_requested.connect(
                self.shutdown
            )

            pet.show()

            self.add_shortcut(
                pet,
                "Ctrl+R",
                self.show_relationship
            )

            self.add_shortcut(
                pet,
                "Ctrl+E",
                self.show_environment
            )

            self.add_shortcut(
                pet,
                "Ctrl+P",
                self.show_care_window
            )

            x -= PET_SPACING

        self.interaction = InteractionEngine(
            self.pets
        )

        self.environment = EnvironmentEngine(
            self.pets,
            self.interaction
        )

        self.life = LifeEngine(
            self.pets,
            self.interaction
        )

        self.create_tray()

    def add_shortcut(self, pet, key, callback):
        shortcut = QShortcut(
            QKeySequence(key),
            pet
        )

        shortcut.activated.connect(
            callback
        )

        self.shortcuts.append(shortcut)

    def create_icon(self):
        pixmap = QPixmap(64, 64)

        pixmap.fill(
            Qt.GlobalColor.transparent
        )

        painter = QPainter(pixmap)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QColor("#333333"))

        painter.drawEllipse(5, 5, 20, 20)
        painter.drawEllipse(39, 5, 20, 20)

        painter.setBrush(QColor("#FFF8EF"))

        painter.drawEllipse(4, 14, 56, 46)

        painter.setBrush(QColor("#333333"))

        painter.drawEllipse(15, 28, 13, 17)
        painter.drawEllipse(36, 28, 13, 17)

        painter.drawEllipse(28, 44, 8, 5)

        painter.setBrush(QColor("#F4A7B9"))

        painter.drawEllipse(9, 44, 10, 6)
        painter.drawEllipse(45, 44, 10, 6)

        painter.end()

        return QIcon(pixmap)

    def create_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            self.environment.fullscreen_enabled = False
            return

        app = QApplication.instance()

        app.setQuitOnLastWindowClosed(False)

        self.tray = QSystemTrayIcon()

        self.tray.setIcon(
            self.create_icon()
        )

        self.tray.setToolTip("一二布布")

        self.tray_menu = QMenu()

        title = self.tray_menu.addAction(
            "Bubuverse"
        )

        title.setEnabled(False)

        self.tray_menu.addSeparator()

        self.tray_menu.addAction(
            "Pet Care",
            self.show_care_window
        )

        self.tray_menu.addAction(
            "Relationship",
            self.show_relationship
        )

        self.tray_menu.addAction(
            "Environment Status",
            self.show_environment
        )

        self.tray_menu.addSeparator()

        self.environment_action = (
            self.tray_menu.addAction(
                "Environment Awareness"
            )
        )

        self.environment_action.setCheckable(True)
        self.environment_action.setChecked(True)

        self.environment_action.triggered.connect(
            self.toggle_environment
        )

        self.fullscreen_action = (
            self.tray_menu.addAction(
                "Fullscreen Do Not Disturb"
            )
        )

        self.fullscreen_action.setCheckable(True)
        self.fullscreen_action.setChecked(True)

        self.fullscreen_action.triggered.connect(
            self.toggle_fullscreen
        )

        self.tray_menu.addSeparator()

        self.tray_menu.addAction(
            "Exit Bubuverse",
            self.shutdown
        )

        self.tray.setContextMenu(
            self.tray_menu
        )

        self.tray.activated.connect(
            self.on_tray_activated
        )

        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_care_window()

    def show_care_window(self):
        if self.life is None:
            return

        if self.care_window is None:
            self.care_window = CareWindow(
                self.life
            )

        self.care_window.refresh()
        self.care_window.showNormal()
        self.care_window.raise_()
        self.care_window.activateWindow()

    def toggle_environment(self):
        self.environment.toggle()

        if self.environment_action is not None:
            self.environment_action.setChecked(
                self.environment.enabled
            )

    def toggle_fullscreen(self):
        self.environment.toggle_fullscreen()

        if self.fullscreen_action is not None:
            self.fullscreen_action.setChecked(
                self.environment.fullscreen_enabled
            )

    def show_message(self, title, message, warning=False):
        box = QMessageBox()

        box.setWindowTitle(title)

        box.setTextFormat(
            Qt.TextFormat.PlainText
        )

        box.setText(message)

        if warning:
            box.setIcon(
                QMessageBox.Icon.Warning
            )

        else:
            box.setIcon(
                QMessageBox.Icon.Information
            )

        box.addButton(
            "确定",
            QMessageBox.ButtonRole.AcceptRole
        )

        box.exec()

    def show_relationship(self):
        if self.interaction is None:
            return

        stats = self.interaction.snapshot()

        affection = stats["Affection"]
        count = stats["Interactions"]

        if affection >= 90:
            level = "命中注定"

        elif affection >= 60:
            level = "深深相爱"

        elif affection >= 30:
            level = "甜蜜情侣"

        elif affection >= 10:
            level = "渐渐亲近"

        else:
            level = "初次相遇"

        message = (
            f"当前关系：{level}\n\n"
            f"亲密度：{affection}/100\n"
            f"累计互动：{count} 次"
        )

        self.show_message(
            "一二布布 · 亲密关系",
            message
        )

    def show_environment(self):
        if self.environment is None:
            return

        stats = self.environment.snapshot()

        battery = stats["Battery"]
        idle = stats["Idle Seconds"]

        if battery is None:
            battery_text = "无法获取"

        else:
            percent = int(battery["percent"])

            if battery["plugged"]:
                status = "已连接电源"

            else:
                status = "使用电池"

            battery_text = (
                f"{percent}%（{status}）"
            )

        if idle is None:
            idle_text = "无法获取"

        else:
            idle_text = f"{int(idle)} 秒"

        enabled = (
            "已开启"
            if stats["Enabled"]
            else "已关闭"
        )

        fullscreen = (
            "免打扰中"
            if stats["Fullscreen"]
            else "正常显示"
        )

        sleeping = (
            "已触发"
            if stats["Auto Sleep"]
            else "未触发"
        )

        message = (
            f"桌面环境感知：{enabled}\n\n"
            f"电池状态：{battery_text}\n"
            f"无操作时间：{idle_text}\n"
            f"累计活跃时间："
            f"{stats['Active Minutes']} 分钟\n"
            f"全屏免打扰状态：{fullscreen}\n"
            f"自动休眠状态：{sleeping}"
        )

        self.show_message(
            "一二布布 · 桌面环境状态",
            message
        )

    def shutdown(self):
        if self.shutting_down:
            return

        self.shutting_down = True

        if self.environment is not None:
            self.environment.stop()

        if self.interaction is not None:
            self.interaction.stop()

        if self.life is not None:
            if not self.life.stop():
                self.show_message(
                    "存档失败",
                    "无法保存游戏进度，请检查存档状态。",
                    True
                )

        if self.care_window is not None:
            self.care_window.close()

        if self.tray is not None:
            self.tray.hide()

        for pet in self.pets:
            pet.animation.stop()
            pet.close()

        QApplication.quit()