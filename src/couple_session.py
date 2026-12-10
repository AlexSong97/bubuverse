import time

from PySide6.QtCore import QObject, Signal

from src.couple_engine import (
    CoupleEngine,
    SCENE_TIMEOUT,
    SCENE_COOLDOWN,
    LINE_INTERVAL
)

from src.couple_controller import CoupleController
from src.couple_bubble import CoupleBubble
from src.couple_dialogues import get_couple_scene


class CoupleSession(QObject):
    changed = Signal()

    def __init__(
        self,
        pets,
        environment=None,
        interaction=None,
        can_start=None,
        can_continue=None,
        parent=None
    ):
        super().__init__(parent)

        self.stopped = False
        self.enabled = True
        self.finishing = False

        self.start_guard = can_start
        self.continue_guard = can_continue

        self.last_reason = None

        self.controller = CoupleController(
            pets,
            environment=environment,
            interaction=interaction
        )

        self.bubble = CoupleBubble(
            self.controller.window
        )

        self.engine = CoupleEngine(
            speaker=self.speak,
            can_speak=self.can_speak,
            can_start=self.environment_available,
            parent=self
        )

        self.controller.finished.connect(
            self.on_controller_finished
        )

        self.engine.changed.connect(
            self.changed.emit
        )

    @property
    def active(self):
        return (
            self.controller.active
            or self.engine.active
        )

    def environment_available(self):
        if self.stopped or not self.enabled:
            return False

        if not self.controller.environment_available():
            return False

        if self.controller.active:
            if self.continue_guard is not None:
                return bool(self.continue_guard())

        return True

    def can_start(self):
        if self.active or self.finishing:
            return False

        if not self.environment_available():
            return False

        if self.start_guard is not None:
            if not self.start_guard():
                return False

        return self.controller.can_start()

    def can_speak(self, character):
        if character not in ("bubu", "dudu"):
            return False

        return (
            self.environment_available()
            and self.controller.active
            and self.controller.window.active
            and self.controller.window.isVisible()
        )

    def speak(self, character, message):
        if not self.can_speak(character):
            return False

        return self.bubble.say(
            character,
            message,
            duration=int(LINE_INTERVAL * 1000) - 500
        )

    def start_scene(
        self,
        scene_id=None,
        category=None
    ):
        if not self.can_start():
            return False

        if scene_id is not None:
            scene = get_couple_scene(scene_id)

        else:
            scene = self.engine.choose_scene(
                category
            )

        if scene is None:
            return False

        if not scene.get("lines"):
            return False

        self.last_reason = None

        try:
            success = self.controller.start_scene(
                scene,
                duration=SCENE_TIMEOUT
            )

            if not success:
                self.finish("animation_start_failed")
                return False

            success = self.engine.start_scene(
                scene_id=scene["id"]
            )

            if not success:
                self.finish("dialogue_start_failed")
                return False

            if self.engine.line_index == 0:
                self.finish("first_line_failed")
                return False

            self.changed.emit()

            return True

        except Exception:
            self.finish("start_error")
            raise

    def update(self):
        if self.stopped or not self.enabled:
            return

        now = time.monotonic()

        if self.active:
            try:
                self.update_active(now)

            except Exception:
                self.finish("update_error")
                raise

            return

        if now < self.engine.next_scene_at:
            return

        if not self.can_start():
            self.engine.next_scene_at = now + 2
            return

        if not self.start_scene():
            self.engine.next_scene_at = (
                time.monotonic() + 2
            )

    def update_active(self, now):
        if not self.environment_available():
            self.finish("environment_changed")
            return

        self.controller.update()

        if not self.active:
            return

        if not self.controller.active:
            self.finish("animation_stopped")
            return

        if not self.engine.active:
            self.finish("dialogue_stopped")
            return

        completed_before = (
            self.engine.completed_count
        )

        self.engine.advance_scene(now)

        if self.engine.active:
            return

        if (
            self.engine.completed_count
            > completed_before
        ):
            self.finish("completed")

        else:
            self.finish(
                self.engine.last_cancel_reason
                or "dialogue_cancelled"
            )

    def on_controller_finished(self, reason):
        if self.finishing:
            return

        if reason == "completed":
            if self.engine.active:
                reason = "animation_timeout"

        self.finish(reason)

    def finish(self, reason="completed"):
        if self.finishing:
            return

        self.finishing = True

        try:
            self.last_reason = reason

            self.bubble.clear()

            if self.engine.active:
                self.engine.cancel_scene(reason)

            if self.controller.active:
                self.controller.finish(reason)

            self.engine.next_scene_at = (
                time.monotonic()
                + SCENE_COOLDOWN
            )

        finally:
            self.finishing = False

        self.changed.emit()

    def interrupt(self):
        if self.active:
            self.finish("interrupted")

    def set_enabled(self, enabled):
        if self.stopped:
            return

        self.enabled = bool(enabled)

        if not self.enabled:
            if self.active:
                self.finish("disabled")

        self.engine.set_enabled(
            self.enabled
        )

        if self.enabled:
            self.engine.next_scene_at = (
                time.monotonic() + 2
            )

        self.changed.emit()

    def snapshot(self):
        return {
            "enabled": self.enabled,
            "active": self.active,
            "stopped": self.stopped,
            "last_reason": self.last_reason,

            "dialogue": self.engine.snapshot(),

            "animation": self.controller.snapshot(),

            "bubble": self.bubble.snapshot()
        }

    def stop(self):
        if self.stopped:
            return

        self.stopped = True
        self.enabled = False

        if self.active:
            self.finish("shutdown")

        self.engine.stop()
        self.bubble.stop()
        self.controller.stop()

        self.changed.emit()
