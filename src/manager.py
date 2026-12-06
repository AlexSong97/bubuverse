from PySide6.QtWidgets import QApplication

from src.pet import DesktopPet
from src.config import SCREEN_MARGIN, PET_SPACING


class PetManager:
    def __init__(self):
        self.pets = []

    def start(self):
        bubu = DesktopPet("bubu")
        dudu = DesktopPet("dudu")

        self.pets.append(bubu)
        self.pets.append(dudu)

        screen = QApplication.primaryScreen()
        geometry = screen.availableGeometry()

        x = geometry.x() + geometry.width() - SCREEN_MARGIN
        bottom = geometry.y() + geometry.height()

        for pet in self.pets:
            x -= pet.width()

            y = bottom - pet.height() - SCREEN_MARGIN

            pet.move(x, y)
            pet.exit_requested.connect(self.shutdown)
            pet.show()

            x -= PET_SPACING

    def shutdown(self):
        for pet in self.pets:
            pet.animation.stop()
            pet.close()

        QApplication.quit()