from src.manager import PetManager
from src.home import HomeEngine
from src.home_window import HomeWindow

from src.furniture_interaction import (
    FurnitureInteractionEngine
)


class HomePetManager(PetManager):
    def __init__(self):
        super().__init__()

        self.home = None
        self.home_window = None

        self.furniture_interaction = None

    def start(self):
        super().start()

        self.home = HomeEngine(
            self.life,
            self.environment
        )

        self.furniture_interaction = (
            FurnitureInteractionEngine(
                self.home
            )
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+H",
                self.show_home_window
            )

        if self.tray_menu is not None:
            actions = self.tray_menu.actions()

            home_action = self.tray_menu.addAction(
                "My Home"
            )

            home_action.triggered.connect(
                self.show_home_window
            )

            for action in actions:
                if action.text() == "Relationship":
                    self.tray_menu.insertAction(
                        action,
                        home_action
                    )

                    break

    def show_home_window(self):
        if self.home is None:
            return

        if self.home_window is None:
            self.home_window = HomeWindow(
                self.home
            )

        self.home_window.showNormal()

        self.home_window.refresh()

        self.home_window.raise_()

        self.home_window.activateWindow()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.furniture_interaction is not None:
            self.furniture_interaction.stop()

        if self.home_window is not None:
            self.home_window.close()

        if self.home is not None:
            self.home.stop()

        super().shutdown()