from src.game_manager import GamePetManager

from src.love_engine import LoveEngine

from src.love_window import LoveWindow


class LovePetManager(GamePetManager):
    def __init__(self):
        super().__init__()

        self.love = None

        self.love_window = None

    def start(self):
        super().start()

        self.love = LoveEngine(
            self.life
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+L",
                self.show_love_window
            )

        if self.tray_menu is not None:
            actions = self.tray_menu.actions()

            love_action = self.tray_menu.addAction(
                "Our Universe"
            )

            love_action.triggered.connect(
                self.show_love_window
            )

            for action in actions:
                if action.text() == "Relationship":
                    self.tray_menu.insertAction(
                        action,
                        love_action
                    )

                    break

    def show_love_window(self):
        if self.love is None:
            return

        if self.love_window is None:
            self.love_window = LoveWindow(
                self.love
            )

        self.love_window.refresh()

        self.love_window.showNormal()

        self.love_window.raise_()

        self.love_window.activateWindow()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.love_window is not None:
            self.love_window.close()

        if self.love is not None:
            self.love.stop()

        super().shutdown()