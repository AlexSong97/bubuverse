import sys

from PySide6.QtWidgets import QApplication

from src.game_manager import GamePetManager


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("Bubuverse")

    manager = GamePetManager()

    manager.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()