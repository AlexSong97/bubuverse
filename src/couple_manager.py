import time
import logging

from copy import deepcopy

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from src.study_manager import StudyPetManager
from src.couple_session import CoupleSession
from src.couple_guard import CoupleGuard


class CouplePetManager(StudyPetManager):
    def __init__(self):
        super().__init__()

        self.couple = None
        self.couple_guard = None

        self.couple_menu = None
        self.couple_enabled_action = None
        self.couple_start_action = None
        self.couple_stop_action = None

        self.couple_shutting_down = False
        self.manual_requested = False
        self.last_block_reason = None

    def start(self):
        super().start()

        self.couple = CoupleSession(
            self.pets,
            environment=self.environment,
            interaction=self.interaction,
            can_start=self.can_start_couple,
            can_continue=self.can_continue_couple
        )

        enabled = self.life.data.get(
            "couple_enabled", True
        )

        if not isinstance(enabled, bool):
            enabled = True

        if not enabled:
            self.couple.set_enabled(False)

        self.couple_guard = CoupleGuard(self)
        self.couple_guard.install()

        self.couple.changed.connect(
            self.refresh_couple_menu
        )

        self.environment.timer.timeout.connect(
            self.update_couple
        )

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+K",
                self.start_couple_now
            )

        self.add_couple_menu()

        if self.couple.enabled:
            self.couple.engine.next_scene_at = (
                time.monotonic() + 5
            )

            self.reserve_couple_time(15)

        print("[Couple] System initialized", flush=True)

    def add_couple_menu(self):
        if self.tray_menu is None:
            return

        self.couple_menu = self.tray_menu.addMenu(
            "情侣互动"
        )

        for action in self.tray_menu.actions():
            if action.text() == "设置中心":
                self.tray_menu.insertMenu(
                    action,
                    self.couple_menu
                )
                break

        self.couple_enabled_action = (
            self.couple_menu.addAction("自动情侣互动")
        )

        self.couple_enabled_action.setCheckable(True)

        self.couple_enabled_action.toggled.connect(
            self.toggle_couple
        )

        self.couple_start_action = (
            self.couple_menu.addAction("立即互动")
        )

        self.couple_start_action.triggered.connect(
            self.start_couple_now
        )

        self.couple_stop_action = (
            self.couple_menu.addAction("结束当前互动")
        )

        self.couple_stop_action.triggered.connect(
            self.stop_couple_now
        )

        self.couple_menu.aboutToShow.connect(
            self.refresh_couple_menu
        )

        self.refresh_couple_menu()

    def refresh_couple_menu(self):
        if self.couple is None:
            return

        if self.couple_enabled_action is not None:
            previous = (
                self.couple_enabled_action.blockSignals(True)
            )

            self.couple_enabled_action.setChecked(
                self.couple.enabled
            )

            self.couple_enabled_action.blockSignals(
                previous
            )

        if self.couple_start_action is not None:
            self.couple_start_action.setEnabled(
                self.couple.enabled
                and not self.couple.active
                and not self.manual_requested
            )

        if self.couple_stop_action is not None:
            self.couple_stop_action.setEnabled(
                self.couple.active
                or self.manual_requested
            )

    def has_active_modal(self):
        return QApplication.activeModalWidget() is not None

    def get_common_block_reason(self):
        if self.shutting_down or self.couple_shutting_down:
            return "shutdown"

        if self.environment is None:
            return "environment_missing"

        if self.environment.fullscreen_hidden:
            return "fullscreen"

        if self.environment.auto_sleeping:
            return "auto_sleep"

        if self.has_active_modal():
            return "modal_window"

        if self.couple_guard is not None:
            windows = self.couple_guard.get_open_windows()

            if windows:
                names = [
                    type(window).__name__
                    for window in windows
                ]

                return "open_windows: " + ", ".join(names)

        if self.interaction.state != "idle":
            return "legacy_interaction"

        furniture = getattr(
            self, "furniture_interaction", None
        )

        if furniture is not None and furniture.active:
            return "furniture_interaction"

        if self.study is not None and self.study.scene_active:
            return "study_interaction"

        return None

    def common_couple_guard(self):
        return self.get_common_block_reason() is None

    def get_start_block_reason(self):
        reason = self.get_common_block_reason()

        if reason is not None:
            return reason

        for pet in self.pets:
            name = pet.character

            if not pet.isVisible():
                return name + ": hidden"

            if not pet.physics.enabled:
                return name + ": physics_disabled"

            if pet.physics.dragging:
                return name + ": dragging"

            if pet.physics.behavior_locked:
                return name + ": behavior_locked"

            if pet.physics.state == "fall":
                return name + ": falling"

            if pet.behavior.state != "normal":
                return name + ": " + pet.behavior.state

            if not pet.physics.timer.isActive():
                return name + ": physics_timer_stopped"

            if not pet.behavior.timer.isActive():
                return name + ": behavior_timer_stopped"

            if pet.bubble.isVisible():
                return name + ": speaking"

        controller = self.couple.controller

        if controller.get_screen() is None:
            return "different_screens"

        if controller.distance() > 450:
            return "pets_too_far"

        return None

    def report_block(self, reason):
        if reason == self.last_block_reason:
            return

        self.last_block_reason = reason

        if reason is not None:
            print(
                "[Couple] Waiting:",
                reason,
                flush=True
            )

    def can_start_couple(self):
        reason = self.get_start_block_reason()
        self.report_block(reason)

        return reason is None

    def can_continue_couple(self):
        return self.common_couple_guard()

    def couple_due_soon(self):
        if self.couple is None:
            return False

        if not self.couple.enabled:
            return False

        if self.couple.active or self.manual_requested:
            return True

        remaining = (
            self.couple.engine.next_scene_at
            - time.monotonic()
        )

        return remaining <= 10

    def can_study_speak(self, character):
        if self.couple is not None:
            if self.couple.active:
                return False

            if self.couple_due_soon():
                if self.study is not None:
                    if not self.study.scene_active:
                        return False

        return super().can_study_speak(character)

    def reserve_couple_time(self, seconds=5):
        reserved_until = time.monotonic() + seconds

        self.interaction.next_interaction = max(
            self.interaction.next_interaction,
            reserved_until
        )

        furniture = getattr(
            self, "furniture_interaction", None
        )

        if furniture is not None:
            furniture.next_trigger_at = max(
                furniture.next_trigger_at,
                reserved_until
            )

    def update_couple(self):
        if self.couple is None:
            return

        if self.shutting_down or self.couple_shutting_down:
            return

        if not self.couple.enabled:
            return

        try:
            was_active = self.couple.active

            if self.couple.active:
                self.reserve_couple_time(5)

            elif self.couple_due_soon():
                reason = self.get_start_block_reason()

                if reason not in (
                    "fullscreen",
                    "auto_sleep",
                    "modal_window",
                    "different_screens",
                    "pets_too_far"
                ):
                    if not (
                        reason
                        and reason.startswith("open_windows:")
                    ):
                        self.reserve_couple_time(15)

            if self.manual_requested:
                if not self.couple.active:
                    self.couple.engine.next_scene_at = (
                        time.monotonic()
                    )

            self.couple.update()

            if self.couple.active:
                self.reserve_couple_time(5)

                if not was_active:
                    self.manual_requested = False
                    self.last_block_reason = None

                    print(
                        "[Couple] Started:",
                        self.couple.controller.current_animation,
                        flush=True
                    )

            elif was_active:
                print(
                    "[Couple] Finished:",
                    self.couple.last_reason,
                    flush=True
                )

            self.refresh_couple_menu()

        except Exception:
            logging.exception("Couple interaction failed")

            self.manual_requested = False
            self.couple.set_enabled(False)
            self.refresh_couple_menu()

    def start_couple_now(self):
        if self.couple is None:
            return

        if self.shutting_down or self.couple_shutting_down:
            return

        if self.couple.active or not self.couple.enabled:
            return

        self.manual_requested = True

        self.couple.engine.next_scene_at = time.monotonic()

        print(
            "[Couple] Manual interaction requested",
            flush=True
        )

        self.refresh_couple_menu()

        QTimer.singleShot(300, self.update_couple)

    def stop_couple_now(self):
        if self.couple is None:
            return

        self.manual_requested = False

        if self.couple.active:
            self.couple.interrupt()
        else:
            self.couple.engine.next_scene_at = (
                time.monotonic() + 20
            )

        self.refresh_couple_menu()

    def toggle_couple(self, enabled):
        if self.couple is None:
            return

        if self.couple_shutting_down:
            return

        enabled = bool(enabled)

        previous = deepcopy(self.life.data)

        self.life.data["couple_enabled"] = enabled

        if not self.life.commit(previous):
            self.refresh_couple_menu()

            self.show_message(
                "情侣互动",
                "无法保存情侣互动设置。",
                True
            )

            return

        self.manual_requested = False

        self.couple.set_enabled(enabled)

        if enabled:
            self.reserve_couple_time(15)

        self.refresh_couple_menu()

    def shutdown(self):
        if self.shutting_down or self.couple_shutting_down:
            return

        self.couple_shutting_down = True
        self.manual_requested = False

        if self.environment is not None:
            try:
                self.environment.timer.timeout.disconnect(
                    self.update_couple
                )

            except (RuntimeError, TypeError):
                pass

        if self.couple_guard is not None:
            self.couple_guard.stop()

        if self.couple is not None:
            self.couple.stop()

        super().shutdown()