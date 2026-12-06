import sys

from PySide6.QtWidgets import QApplication
from src.pet import DesktopPet


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Bubuverse")

    pet = DesktopPet()
    pet.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()