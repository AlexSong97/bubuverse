import time

from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtWidgets import QApplication

from src.couple_animation import CoupleAnimation
from src.couple_mapping import choose_scene_animation


MAX_COUPLE_DISTANCE = 450
DEFAULT_DURATION = 16.0
MAX_DURATION = 40.0


class CoupleController(QObject):
    started = Signal(str)
    finished = Signal(str)

    def __init__(self, pets, environment=None, interaction=None):
        super().__init__()

        self.pets = list(pets)
        self.environment = environment
        self.interaction = interaction

        self.window = CoupleAnimation()

        self.active = False
        self.saved_states = []

        self.current_animation = None
        self.previous_animation = None

        self.started_at = 0.0
        self.ends_at = 0.0

        self.stopped = False

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.complete)

        self.window.interrupted.connect(
            self.interrupt
        )

        self.window.playback_failed.connect(
            self.playback_failed
        )

    def environment_available(self):
        if self.stopped:
            return False

        if self.environment is not None:
            if self.environment.fullscreen_hidden:
                return False

            if self.environment.auto_sleeping:
                return False

        if self.interaction is not None:
            if self.interaction.state != "idle":
                return False

        return True

    def pet_available(self, pet):
        return (
            pet.isVisible()
            and pet.physics.enabled
            and not pet.physics.dragging
            and not pet.physics.behavior_locked
            and pet.physics.state != "fall"
            and pet.behavior.state == "normal"
            and pet.physics.timer.isActive()
            and pet.behavior.timer.isActive()
            and not pet.bubble.isVisible()
        )

    def get_screen(self):
        if len(self.pets) != 2:
            return None

        first, second = self.pets

        first_screen = QApplication.screenAt(
            first.geometry().center()
        )

        second_screen = QApplication.screenAt(
            second.geometry().center()
        )

        if first_screen is None:
            return None

        if first_screen != second_screen:
            return None

        return first_screen

    def distance(self):
        if len(self.pets) != 2:
            return float("inf")

        first, second = self.pets

        a = first.geometry().center()
        b = second.geometry().center()

        return (
            (a.x() - b.x()) ** 2
            + (a.y() - b.y()) ** 2
        ) ** 0.5

    def can_start(self):
        if self.active:
            return False

        if len(self.pets) != 2:
            return False

        if not self.environment_available():
            return False

        if not all(
            self.pet_available(pet)
            for pet in self.pets
        ):
            return False

        if self.get_screen() is None:
            return False

        if self.distance() > MAX_COUPLE_DISTANCE:
            return False

        return True

    def capture_states(self):
        self.saved_states = []

        for pet in self.pets:
            self.saved_states.append({
                "pet": pet,
                "position": pet.pos(),
                "visible": pet.isVisible(),

                "physics_running":
                    pet.physics.timer.isActive(),

                "behavior_running":
                    pet.behavior.timer.isActive(),

                "behavior_locked":
                    pet.physics.behavior_locked
            })

    def suspend_pets(self):
        for state in self.saved_states:
            pet = state["pet"]

            pet.physics.timer.stop()
            pet.behavior.timer.stop()

            pet.physics.behavior_locked = True

            pet.bubble.hide()

            pet.hide()

    def restore_pets(self):
        states = self.saved_states
        self.saved_states = []

        fullscreen = (
            self.environment is not None
            and self.environment.fullscreen_hidden
        )

        sleeping = (
            self.environment is not None
            and self.environment.auto_sleeping
        )

        now = time.monotonic()

        for state in states:
            pet = state["pet"]

            pet.move(state["position"])

            pet.physics.sync_position()

            pet.physics.behavior_locked = (
                state["behavior_locked"]
            )

            pet.physics.last_time = now
            pet.behavior.last_time = now

            if fullscreen:
                pet.hide()
                continue

            if state["visible"]:
                pet.show()
                pet.raise_()

            if state["physics_running"]:
                pet.physics.timer.start()

            if state["behavior_running"] and not sleeping:
                pet.behavior.timer.start()

    def reserve_interaction(self, duration):
        if self.interaction is None:
            return

        reserved_until = (
            time.monotonic() + duration + 2
        )

        self.interaction.next_interaction = max(
            self.interaction.next_interaction,
            reserved_until
        )

    def start_scene(self, scene, duration=DEFAULT_DURATION):
        if not self.can_start():
            return False

        animation = choose_scene_animation(
            scene,
            previous=self.previous_animation
        )

        if animation is None:
            return False

        return self.play(animation, duration)

    def play(self, animation, duration=DEFAULT_DURATION):
        if not self.can_start():
            return False

        duration = max(
            1.0,
            min(MAX_DURATION, float(duration))
        )

        screen = self.get_screen()

        first, second = self.pets

        center_x = (
            first.geometry().center().x()
            + second.geometry().center().x()
        ) // 2

        bottom_y = max(
            first.geometry().bottom(),
            second.geometry().bottom()
        )

        pet_size = max(
            first.width(),
            second.width()
        )

        self.capture_states()

        self.active = True

        self.current_animation = animation
        self.started_at = time.monotonic()
        self.ends_at = self.started_at + duration

        try:
            self.suspend_pets()

            success = self.window.play(
                animation,
                center_x - pet_size // 2,
                bottom_y - pet_size,
                pet_size=pet_size,
                screen=screen
            )

            if not success:
                self.finish("playback_failed")
                return False

            if not self.active:
                return False

            self.window.clamp_position(
                center_x - self.window.width() // 2,
                bottom_y - self.window.height() + 1,
                screen
            )

            self.previous_animation = animation

            self.reserve_interaction(duration)

            self.timer.start(
                int(duration * 1000)
            )

            self.started.emit(animation)

            return True

        except Exception:
            self.finish("error")
            raise

    def update(self):
        if not self.active:
            return

        if not self.environment_available():
            self.finish("environment_changed")
            return

        if not self.window.active:
            self.finish("animation_stopped")
            return

        if any(
            pet.isVisible()
            for pet in self.pets
        ):
            self.finish("pet_visibility_changed")
            return

        if time.monotonic() >= self.ends_at:
            self.complete()

    def complete(self):
        self.finish("completed")

    def interrupt(self):
        self.finish("interrupted")

    def playback_failed(self):
        self.finish("playback_failed")

    def finish(self, reason="completed"):
        if not self.active:
            return

        self.active = False

        self.timer.stop()

        try:
            self.window.stop()

        finally:
            self.restore_pets()

            self.current_animation = None

            self.started_at = 0.0
            self.ends_at = 0.0

            self.finished.emit(reason)

    def snapshot(self):
        return {
            "active": self.active,

            "animation": self.current_animation,

            "previous_animation":
                self.previous_animation,

            "remaining_seconds": (
                max(
                    0.0,
                    self.ends_at - time.monotonic()
                )
                if self.active
                else 0.0
            ),

            "saved_pets": len(self.saved_states),

            "window": self.window.snapshot()
        }

    def stop(self):
        self.stopped = True

        self.finish("shutdown")

        self.timer.stop()
        self.window.close()
