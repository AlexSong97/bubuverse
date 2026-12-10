import math
import random
import time

from PySide6.QtCore import QObject
from PySide6.QtWidgets import QApplication

from src.furniture_dialogues import (
    get_furniture_dialogue
)


CHECK_INTERVAL = 1.0
TRIGGER_DISTANCE = 100
PARTNER_DISTANCE = 450

LINE_INTERVAL = 4.0

GLOBAL_COOLDOWN = 90
FURNITURE_COOLDOWN = 300
STARTUP_DELAY = 20

TRIGGER_CHANCE = 0.20


class FurnitureInteractionEngine(QObject):
    def __init__(self, home):
        super().__init__(home)

        self.home = home
        self.life = home.life
        self.environment = home.environment
        self.interaction = self.life.interaction

        self.enabled = True

        self.active_furniture = None
        self.active_lines = []

        self.line_index = 0
        self.next_line_at = 0

        self.last_check = 0

        self.next_trigger_at = (
            time.monotonic() + STARTUP_DELAY
        )

        self.furniture_cooldowns = {}

        self.last_speaker = None
        self.reserved_until = 0

        self.home.timer.timeout.connect(
            self.update
        )

    @property
    def active(self):
        return self.active_furniture is not None

    def get_pet(self, character):
        for pet in self.life.pets:
            if pet.character == character:
                return pet

        return None

    def pet_available(self, pet):
        if pet is None:
            return False

        return (
            pet.isVisible()
            and pet.physics.enabled
            and not pet.physics.dragging
            and not pet.physics.behavior_locked
            and pet.physics.state != "fall"
            and pet.behavior.state == "normal"
            and pet.behavior.timer.isActive()
        )

    def environment_available(self):
        return (
            self.enabled
            and not self.environment.fullscreen_hidden
            and not self.environment.auto_sleeping
            and self.interaction.state == "idle"
        )

    def same_screen(self, first, second):
        first_screen = QApplication.screenAt(
            first.frameGeometry().center()
        )

        second_screen = QApplication.screenAt(
            second.frameGeometry().center()
        )

        return (
            first_screen is not None
            and first_screen == second_screen
        )

    def distance(self, first, second):
        a = first.frameGeometry()
        b = second.frameGeometry()

        dx = max(
            a.left() - b.right(),
            b.left() - a.right(),
            0
        )

        dy = max(
            a.top() - b.bottom(),
            b.top() - a.bottom(),
            0
        )

        return math.hypot(dx, dy)

    def nearby_pets(self, widget):
        nearby = []

        for pet in self.life.pets:
            if not self.pet_available(pet):
                continue

            if not self.same_screen(pet, widget):
                continue

            distance = self.distance(
                pet,
                widget
            )

            if distance <= TRIGGER_DISTANCE:
                nearby.append(pet)

        return nearby

    def normalize_dialogue(self, dialogue):
        if not isinstance(dialogue, (list, tuple)):
            return []

        lines = []

        for item in dialogue:
            if not isinstance(item, (list, tuple)):
                continue

            if len(item) != 2:
                continue

            character, message = item

            if character not in ("bubu", "dudu"):
                continue

            if not isinstance(message, str):
                continue

            message = message.strip()

            if not message:
                continue

            lines.append(
                (character, message)
            )

        return lines[:8]

    def speakers_available(self, lines, widget):
        characters = {
            character
            for character, _ in lines
        }

        for character in characters:
            pet = self.get_pet(character)

            if not self.pet_available(pet):
                return False

            if not self.same_screen(pet, widget):
                return False

            if self.distance(
                pet,
                widget
            ) > PARTNER_DISTANCE:
                return False

        return True

    def speakers_busy(self, lines):
        characters = {
            character
            for character, _ in lines
        }

        for character in characters:
            pet = self.get_pet(character)

            if pet is None:
                return True

            if pet.bubble.isVisible():
                return True

        return False

    def find_candidates(self, now):
        candidates = []

        for furniture_id, widget in (
            self.home.visible_furniture().items()
        ):
            cooldown = self.furniture_cooldowns.get(
                furniture_id,
                0
            )

            if now < cooldown:
                continue

            if not self.nearby_pets(widget):
                continue

            dialogue = get_furniture_dialogue(
                furniture_id
            )

            lines = self.normalize_dialogue(
                dialogue
            )

            if not lines:
                continue

            if not self.speakers_available(
                lines,
                widget
            ):
                continue

            if self.speakers_busy(lines):
                continue

            candidates.append(
                (furniture_id, lines)
            )

        return candidates

    def reserve_interaction_time(self, now):
        duration = (
            len(self.active_lines) * LINE_INTERVAL
            + 2
        )

        self.reserved_until = now + duration

        self.interaction.next_interaction = max(
            self.interaction.next_interaction,
            self.reserved_until
        )

    def start_dialogue(
        self,
        furniture_id,
        lines,
        now
    ):
        if self.active:
            return False

        if not self.environment_available():
            return False

        widget = self.home.visible_furniture().get(
            furniture_id
        )

        if widget is None:
            return False

        lines = self.normalize_dialogue(lines)

        if not lines:
            return False

        if not self.nearby_pets(widget):
            return False

        if not self.speakers_available(
            lines,
            widget
        ):
            return False

        if self.speakers_busy(lines):
            return False

        self.active_furniture = furniture_id
        self.active_lines = lines

        self.line_index = 0
        self.next_line_at = now

        self.last_speaker = None

        self.next_trigger_at = (
            now + GLOBAL_COOLDOWN
        )

        self.furniture_cooldowns[
            furniture_id
        ] = now + FURNITURE_COOLDOWN

        self.reserve_interaction_time(now)

        self.advance_dialogue(now)

        return True

    def valid_dialogue(self):
        if not self.environment_available():
            return False

        widget = self.home.visible_furniture().get(
            self.active_furniture
        )

        if widget is None:
            return False

        return self.speakers_available(
            self.active_lines,
            widget
        )

    def advance_dialogue(self, now):
        if not self.active:
            return

        if not self.valid_dialogue():
            self.finish_dialogue()
            return

        if now < self.next_line_at:
            return

        if self.line_index >= len(
            self.active_lines
        ):
            self.finish_dialogue()
            return

        character, message = self.active_lines[
            self.line_index
        ]

        pet = self.get_pet(character)

        if not self.pet_available(pet):
            self.finish_dialogue()
            return

        if pet.bubble.isVisible():
            self.finish_dialogue()
            return

        pet.say(message)

        self.last_speaker = character

        self.line_index += 1

        self.next_line_at = (
            now + LINE_INTERVAL
        )

    def finish_dialogue(self):
        self.active_furniture = None
        self.active_lines = []

        self.line_index = 0
        self.next_line_at = 0

        self.last_speaker = None
        self.reserved_until = 0

    def update(self):
        now = time.monotonic()

        if now - self.last_check < CHECK_INTERVAL:
            return

        self.last_check = now

        if self.active:
            self.advance_dialogue(now)
            return

        if not self.environment_available():
            return

        if now < self.next_trigger_at:
            return

        if random.random() >= TRIGGER_CHANCE:
            return

        candidates = self.find_candidates(now)

        if not candidates:
            return

        furniture_id, lines = random.choice(
            candidates
        )

        self.start_dialogue(
            furniture_id,
            lines,
            now
        )

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)

        if not self.enabled:
            self.finish_dialogue()

    def snapshot(self):
        now = time.monotonic()

        return {
            "enabled": self.enabled,
            "active": self.active,
            "furniture": self.active_furniture,
            "line_index": self.line_index,
            "line_count": len(self.active_lines),
            "cooldown": max(
                0,
                math.ceil(
                    self.next_trigger_at - now
                )
            )
        }

    def stop(self):
        self.enabled = False

        self.finish_dialogue()

        try:
            self.home.timer.timeout.disconnect(
                self.update
            )

        except (RuntimeError, TypeError):
            pass