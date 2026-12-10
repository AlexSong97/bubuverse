import time

from collections import deque

from PySide6.QtCore import QObject, Signal

from src.couple_dialogues import (
    get_couple_scene,
    get_random_couple_scene
)


LINE_INTERVAL = 3.0
SCENE_TIMEOUT = 40.0
SCENE_COOLDOWN = 20.0
STARTUP_DELAY = 5.0
HISTORY_LIMIT = 10


class CoupleEngine(QObject):
    changed = Signal()

    def __init__(
        self,
        speaker=None,
        can_speak=None,
        can_start=None,
        parent=None
    ):
        super().__init__(parent)

        self.speaker = speaker
        self.can_speak = can_speak
        self.can_start = can_start

        self.enabled = True
        self.stopped = False

        self.current_scene = None
        self.line_index = 0

        self.started_at = 0.0
        self.next_line_at = 0.0

        self.next_scene_at = (
            time.monotonic() + STARTUP_DELAY
        )

        self.history = deque(
            maxlen=HISTORY_LIMIT
        )

        self.completed_count = 0
        self.cancelled_count = 0

        self.last_scene_id = None
        self.last_scene_title = None
        self.last_cancel_reason = None

    @property
    def active(self):
        return self.current_scene is not None

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)

        if not self.enabled:
            self.cancel_scene("disabled")

        self.changed.emit()

    def environment_available(self):
        if self.stopped or not self.enabled:
            return False

        if self.can_start is not None:
            return bool(self.can_start())

        return True

    def speaker_available(self, character):
        if self.can_speak is None:
            return True

        return bool(
            self.can_speak(character)
        )

    def both_available(self):
        return (
            self.speaker_available("bubu")
            and self.speaker_available("dudu")
        )

    def choose_scene(self, category=None):
        selected = get_random_couple_scene(
            category=category,
            exclude_ids=self.history
        )

        if selected is None:
            selected = get_random_couple_scene(
                category=category
            )

        return selected

    def start_scene(
        self,
        scene_id=None,
        category=None,
        now=None
    ):
        if now is None:
            now = time.monotonic()

        if self.active:
            return False

        if not self.environment_available():
            return False

        if not self.both_available():
            return False

        if self.speaker is None:
            return False

        if scene_id is not None:
            selected = get_couple_scene(
                scene_id
            )
        else:
            selected = self.choose_scene(
                category
            )

        if selected is None:
            return False

        if not selected.get("lines"):
            return False

        self.current_scene = selected
        self.line_index = 0

        self.started_at = now
        self.next_line_at = now

        self.last_cancel_reason = None

        self.advance_scene(now)

        if not self.active:
            return False

        self.history.append(
            selected["id"]
        )

        self.changed.emit()

        return True

    def advance_scene(self, now):
        if not self.active:
            return

        if not self.environment_available():
            self.cancel_scene(
                "environment_unavailable",
                now
            )
            return

        if now - self.started_at >= SCENE_TIMEOUT:
            self.cancel_scene(
                "timeout",
                now
            )
            return

        if now < self.next_line_at:
            return

        lines = self.current_scene["lines"]

        if self.line_index >= len(lines):
            self.finish_scene(now)
            return

        character, message = lines[
            self.line_index
        ]

        if not self.speaker_available(character):
            return

        if self.speaker is None:
            self.cancel_scene(
                "speaker_missing",
                now
            )
            return

        result = self.speaker(
            character,
            message
        )

        if result is False:
            return

        self.line_index += 1

        self.next_line_at = (
            now + LINE_INTERVAL
        )

        self.changed.emit()

    def finish_scene(self, now=None):
        if not self.active:
            return

        if now is None:
            now = time.monotonic()

        self.last_scene_id = (
            self.current_scene["id"]
        )

        self.last_scene_title = (
            self.current_scene["title"]
        )

        self.completed_count += 1

        self.clear_scene(now)

    def cancel_scene(
        self,
        reason="cancelled",
        now=None
    ):
        if not self.active:
            return

        if now is None:
            now = time.monotonic()

        self.cancelled_count += 1

        self.last_cancel_reason = reason

        self.clear_scene(now)

    def clear_scene(self, now):
        self.current_scene = None
        self.line_index = 0

        self.started_at = 0.0
        self.next_line_at = 0.0

        self.next_scene_at = (
            now + SCENE_COOLDOWN
        )

        self.changed.emit()

    def update(self, now=None):
        if self.stopped:
            return

        if now is None:
            now = time.monotonic()

        if self.active:
            self.advance_scene(now)
            return

        if not self.environment_available():
            return

        if now < self.next_scene_at:
            return

        if not self.start_scene(now=now):
            self.next_scene_at = now + 2.0

    def snapshot(self, now=None):
        if now is None:
            now = time.monotonic()

        selected = self.current_scene

        return {
            "enabled": self.enabled,
            "active": self.active,

            "scene_id": (
                selected["id"]
                if selected else None
            ),

            "scene_title": (
                selected["title"]
                if selected else None
            ),

            "category": (
                selected["category"]
                if selected else None
            ),

            "animation": (
                selected["animation"]
                if selected else None
            ),

            "line_index": self.line_index,

            "line_count": (
                len(selected["lines"])
                if selected else 0
            ),

            "completed_count": (
                self.completed_count
            ),

            "cancelled_count": (
                self.cancelled_count
            ),

            "recent_scenes": list(
                self.history
            ),

            "cooldown": max(
                0,
                int(self.next_scene_at - now)
            ),

            "last_scene_id": (
                self.last_scene_id
            ),

            "last_scene_title": (
                self.last_scene_title
            ),

            "last_cancel_reason": (
                self.last_cancel_reason
            )
        }

    def stop(self):
        self.stopped = True
        self.enabled = False

        self.cancel_scene("shutdown")

        self.changed.emit()
