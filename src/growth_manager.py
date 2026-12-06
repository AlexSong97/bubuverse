from src.persistence_manager import (
    PersistencePetManager
)

from src.growth import GrowthEngine

from src.growth_window import GrowthWindow


class GrowthPetManager(PersistencePetManager):
    def __init__(self):
        super().__init__()

        self.growth = None

        self.growth_window = None

    def start(self):
        super().start()

        self.growth = GrowthEngine(
            self.life,
            self.interaction
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+J",
                self.show_growth_window
            )

        if self.tray_menu is not None:
            actions = self.tray_menu.actions()

            growth_action = (
                self.tray_menu.addAction(
                    "Our Growth"
                )
            )

            growth_action.triggered.connect(
                self.show_growth_window
            )

            for action in actions:
                if action.text() == "Relationship":
                    self.tray_menu.insertAction(
                        action,
                        growth_action
                    )

                    break

    def show_growth_window(self):
        if self.growth is None:
            return

        if self.growth_window is None:
            self.growth_window = GrowthWindow(
                self.growth
            )

        self.growth.update()

        self.growth_window.refresh()

        self.growth_window.showNormal()

        self.growth_window.raise_()

        self.growth_window.activateWindow()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.growth_window is not None:
            self.growth_window.close()

        if self.growth is not None:
            self.growth.stop()

        super().shutdown()