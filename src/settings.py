from copy import deepcopy

from PySide6.QtCore import QObject, Signal, Qt

from src.settings_config import (
    default_settings,
    validate_settings
)


class SettingsEngine(QObject):
    changed = Signal()

    def __init__(self, manager):
        super().__init__()

        self.manager = manager
        self.life = manager.life

        raw = self.life.data.get("settings")

        if not isinstance(raw, dict):
            raw = default_settings()

            for pet in self.manager.pets:
                raw["pets"][pet.character]["size"] = (
                    pet.pet_size
                )

        self.life.data["settings"] = (
            validate_settings(raw)
        )

        self.apply()

    @property
    def data(self):
        return self.life.data["settings"]

    def snapshot(self):
        return deepcopy(self.data)

    def save(self, settings):
        previous = deepcopy(self.life.data)

        self.life.data["settings"] = (
            validate_settings(settings)
        )

        if not self.life.commit(previous):
            return False

        self.apply()

        self.changed.emit()

        return True

    def reset(self):
        return self.save(default_settings())

    def apply(self):
        settings = self.data

        environment = self.manager.environment

        if (
            environment.enabled
            != settings["environment_enabled"]
        ):
            environment.toggle()

        if (
            environment.fullscreen_enabled
            != settings["fullscreen_enabled"]
        ):
            environment.toggle_fullscreen()

        if self.manager.environment_action is not None:
            self.manager.environment_action.setChecked(
                environment.enabled
            )

        if self.manager.fullscreen_action is not None:
            self.manager.fullscreen_action.setChecked(
                environment.fullscreen_enabled
            )

        for pet in self.manager.pets:
            config = settings["pets"][pet.character]

            if pet.pet_size != config["size"]:
                pet.resize_pet(config["size"])

            flag = Qt.WindowType.WindowStaysOnTopHint

            current = bool(pet.windowFlags() & flag)

            if current != settings["always_on_top"]:
                visible = pet.isVisible()
                position = pet.pos()

                pet.setWindowFlag(
                    flag,
                    settings["always_on_top"]
                )

                pet.move(position)

                if visible:
                    pet.show()

    def sync_runtime(self):
        self.data["environment_enabled"] = (
            self.manager.environment.enabled
        )

        self.data["fullscreen_enabled"] = (
            self.manager.environment.fullscreen_enabled
        )

        for pet in self.manager.pets:
            self.data["pets"][pet.character]["size"] = (
                pet.pet_size
            )