import sys

from PySide6.QtWidgets import QApplication

from src.love_manager import LovePetManager


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("Bubuverse")

    manager = LovePetManager()

    manager.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()