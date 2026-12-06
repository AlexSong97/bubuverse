from src.home_manager import HomePetManager

from src.game_engine import GameEngine
from src.game_window import GameWindow


class GamePetManager(HomePetManager):
    def __init__(self):
        super().__init__()

        self.games = None
        self.game_window = None

    def start(self):
        super().start()

        self.games = GameEngine(
            self.life
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+G",
                self.show_game_window
            )

        if self.tray_menu is not None:
            actions = self.tray_menu.actions()

            game_action = self.tray_menu.addAction(
                "Mini Games"
            )

            game_action.triggered.connect(
                self.show_game_window
            )

            for action in actions:
                if action.text() == "Relationship":
                    self.tray_menu.insertAction(
                        action,
                        game_action
                    )

                    break

    def show_game_window(self):
        if self.games is None:
            return

        if self.game_window is None:
            self.game_window = GameWindow(
                self.games
            )

        self.game_window.refresh()

        self.game_window.showNormal()
        self.game_window.raise_()
        self.game_window.activateWindow()

        if self.game_window.current_game is not None:
            self.game_window.current_game.setFocus()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.game_window is not None:
            self.game_window.close()

        if self.games is not None:
            self.games.stop()

        super().shutdown()