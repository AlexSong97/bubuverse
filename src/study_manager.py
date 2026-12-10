import time

from copy import deepcopy

from src.settings_manager import SettingsPetManager
from src.study_config import validate_study_settings
from src.study_engine import StudyEngine
from src.study_window import StudyWindow


class StudyPetManager(SettingsPetManager):
    def __init__(self):
        super().__init__()

        self.study = None
        self.study_window = None
        self.study_action = None

    def start(self):
        super().start()

        self.study = StudyEngine(
            settings=self.life.data.get("study_settings"),
            speaker=self.study_speak,
            can_speak=self.can_study_speak
        )

        self.environment.timer.timeout.connect(
            self.update_study
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+T",
                self.show_study_window
            )

        self.add_study_menu()

    def add_study_menu(self):
        if self.tray_menu is None:
            return

        actions = self.tray_menu.actions()

        self.study_action = self.tray_menu.addAction(
            "学习陪伴"
        )

        self.study_action.triggered.connect(
            self.show_study_window
        )

        for action in actions:
            if action.text() == "设置中心":
                self.tray_menu.insertAction(
                    action,
                    self.study_action
                )

                break

    def get_study_pet(self, character):
        for pet in self.pets:
            if pet.character == character:
                return pet

        return None

    def can_study_speak(self, character):
        if self.shutting_down:
            return False

        if self.environment is None:
            return False

        if self.environment.fullscreen_hidden:
            return False

        if self.environment.auto_sleeping:
            return False

        if self.interaction.state != "idle":
            return False

        furniture = getattr(
            self,
            "furniture_interaction",
            None
        )

        if furniture is not None:
            if furniture.active:
                return False

        pet = self.get_study_pet(character)

        if pet is None:
            return False

        if not pet.isVisible():
            return False

        if not pet.physics.enabled:
            return False

        if pet.physics.dragging:
            return False

        if pet.physics.behavior_locked:
            return False

        if pet.physics.state == "fall":
            return False

        if pet.behavior.state != "normal":
            return False

        if not pet.behavior.timer.isActive():
            return False

        if pet.bubble.isVisible():
            return False

        return True

    def reserve_study_time(self, seconds):
        now = time.monotonic()

        reserved_until = now + seconds

        self.interaction.next_interaction = max(
            self.interaction.next_interaction,
            reserved_until
        )

        furniture = getattr(
            self,
            "furniture_interaction",
            None
        )

        if furniture is not None:
            furniture.next_trigger_at = max(
                furniture.next_trigger_at,
                reserved_until
            )

    def study_speak(self, character, message):
        if not self.can_study_speak(character):
            return False

        pet = self.get_study_pet(character)

        if pet is None:
            return False

        pet.say(message)

        self.reserve_study_time(5)

        return True

    def update_study(self):
        if self.study is None:
            return

        if self.shutting_down:
            return

        self.study.set_fullscreen(
            self.environment.fullscreen_hidden
        )

        if self.study.scene_active:
            self.reserve_study_time(5)

        self.study.update()

        if self.study.scene_active:
            self.reserve_study_time(5)

    def save_study_settings(self, settings):
        settings = validate_study_settings(
            settings
        )

        previous = deepcopy(
            self.life.data
        )

        self.life.data["study_settings"] = (
            deepcopy(settings)
        )

        return self.life.commit(previous)

    def show_study_window(self):
        if self.study is None:
            return

        if self.study_window is None:
            self.study_window = StudyWindow(
                engine=self.study,
                save_settings=self.save_study_settings
            )

        self.study_window.showNormal()

        self.study_window.refresh(
            force=True
        )

        self.study_window.raise_()

        self.study_window.activateWindow()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.environment is not None:
            try:
                self.environment.timer.timeout.disconnect(
                    self.update_study
                )

            except (RuntimeError, TypeError):
                pass

        if self.study_window is not None:
            self.study_window.close()

        if self.study is not None:
            self.study.stop()

        super().shutdown()