from PySide6.QtGui import QShortcut, QKeySequence

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox
)

from src.pet import DesktopPet

from src.config import (
    SCREEN_MARGIN,
    PET_SPACING
)

from src.interaction import InteractionEngine


class PetManager:
    def __init__(self):
        self.pets = []
        self.interaction = None
        self.shortcuts = []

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

            shortcut = QShortcut(
                QKeySequence("Ctrl+L"),
                pet
            )

            shortcut.activated.connect(
                self.show_relationship
            )

            self.shortcuts.append(shortcut)

            x -= PET_SPACING

        self.interaction = InteractionEngine(
            self.pets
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
            self.pets[0],
            "Bubu & Dudu",
            message
        )

    def shutdown(self):
        if self.interaction is not None:
            self.interaction.stop()

        for pet in self.pets:
            pet.animation.stop()
            pet.close()

        QApplication.quit()