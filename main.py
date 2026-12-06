import sys

from PySide6.QtWidgets import QApplication

from src.home_manager import HomePetManager


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("Bubuverse")

    manager = HomePetManager()

    manager.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()