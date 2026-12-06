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
                "Ctrl+L",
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

        self.tray.setToolTip("Bubuverse")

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

    def show_relationship(self):
        if self.interaction is None:
            return

        stats = self.interaction.snapshot()

        affection = stats["Affection"]
        count = stats["Interactions"]

        if affection >= 90:
            level = "Soulmates"

        elif affection >= 60:
            level = "Deeply in Love"

        elif affection >= 30:
            level = "Sweet Couple"

        elif affection >= 10:
            level = "Growing Closer"

        else:
            level = "New Beginnings"

        message = (
            f"Relationship Level: {level}\n\n"
            f"Affection: {affection}/100\n"
            f"Total Interactions: {count}"
        )

        QMessageBox.information(
            None,
            "Bubu & Dudu",
            message
        )

    def show_environment(self):
        if self.environment is None:
            return

        stats = self.environment.snapshot()

        battery = stats["Battery"]
        idle = stats["Idle Seconds"]

        if battery is None:
            battery_text = "Not Available"

        else:
            percent = int(battery["percent"])

            if battery["plugged"]:
                status = "Charging"
            else:
                status = "On Battery"

            battery_text = (
                f"{percent}% ({status})"
            )

        if idle is None:
            idle_text = "Not Available"

        else:
            idle_text = f"{int(idle)} seconds"

        message = (
            f"Environment Awareness: "
            f"{stats['Enabled']}\n\n"
            f"Battery: {battery_text}\n"
            f"Idle Time: {idle_text}\n"
            f"Active Minutes: "
            f"{stats['Active Minutes']}\n"
            f"Fullscreen Mode: "
            f"{stats['Fullscreen']}\n"
            f"Auto Sleep: {stats['Auto Sleep']}"
        )

        QMessageBox.information(
            None,
            "Environment Status",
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
                QMessageBox.warning(
                    None,
                    "Bubuverse",
                    "Unable to save pet care data."
                )

        if self.care_window is not None:
            self.care_window.close()

        if self.tray is not None:
            self.tray.hide()

        for pet in self.pets:
            pet.animation.stop()
            pet.close()

        QApplication.quit()