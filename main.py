import sys

from PySide6.QtWidgets import QApplication
from src.manager import PetManager


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Bubuverse")

    manager = PetManager()
    manager.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()