from copy import deepcopy

from PySide6.QtCore import QObject, Signal, Qt

from src.settings_config import (
    default_settings,
    validate_settings
)

from src.startup import StartupManager


class SettingsEngine(QObject):
    changed = Signal()

    def __init__(self, manager):
        super().__init__()

        self.manager = manager
        self.life = manager.life

        self.startup = StartupManager()
        self.last_error = ""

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

        self.sync_startup()

        self.apply()

    @property
    def data(self):
        return self.life.data["settings"]

    def snapshot(self):
        return deepcopy(self.data)

    def sync_startup(self):
        try:
            self.data["auto_start"] = (
                self.startup.is_enabled()
            )

        except OSError as error:
            self.last_error = str(error)

    def save(self, settings):
        self.last_error = ""

        previous = deepcopy(self.life.data)

        validated = validate_settings(settings)

        try:
            old_startup = self.startup.is_enabled()

        except OSError as error:
            self.last_error = str(error)

            return False

        new_startup = validated["auto_start"]

        startup_changed = (
            old_startup != new_startup
        )

        if startup_changed:
            if not self.startup.set_enabled(
                new_startup
            ):
                self.last_error = (
                    self.startup.last_error
                )

                return False

        self.life.data["settings"] = validated

        if not self.life.commit(previous):
            self.last_error = (
                "无法保存设置，请检查存档状态。"
            )

            if startup_changed:
                restored = (
                    self.startup.set_enabled(
                        old_startup
                    )
                )

                if not restored:
                    self.last_error += (
                        "\n开机启动状态恢复失败："
                        + self.startup.last_error
                    )

                    self.sync_startup()

            return False

        self.apply()

        self.changed.emit()

        return True

    def reset(self):
        return self.save(
            default_settings()
        )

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
                pet.resize_pet(
                    config["size"]
                )

            flag = (
                Qt.WindowType.WindowStaysOnTopHint
            )

            current = bool(
                pet.windowFlags() & flag
            )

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
        self.sync_startup()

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