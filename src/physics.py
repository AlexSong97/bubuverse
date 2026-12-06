import random
import time

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from src.config import (
    FRAME_INTERVAL,
    GRAVITY,
    MAX_FALL_SPEED,
    MIN_WALK_SPEED,
    MAX_WALK_SPEED,
    MIN_WALK_TIME,
    MAX_WALK_TIME,
    MIN_IDLE_TIME,
    MAX_IDLE_TIME,
    SCREEN_MARGIN
)


class PhysicsEngine:
    def __init__(self, pet):
        self.pet = pet

        self.enabled = True
        self.dragging = False
        self.behavior_locked = False

        self.x = 0.0
        self.y = 0.0

        self.velocity_y = 0.0
        self.direction = random.choice([-1, 1])

        self.speed = random.uniform(
            MIN_WALK_SPEED,
            MAX_WALK_SPEED
        )

        self.state = "idle"

        self.state_time = random.uniform(
            MIN_IDLE_TIME,
            MAX_IDLE_TIME
        )

        self.last_time = time.monotonic()

        self.timer = QTimer(pet)
        self.timer.timeout.connect(self.update)
        self.timer.start(FRAME_INTERVAL)

    def sync_position(self):
        self.x = float(self.pet.x())
        self.y = float(self.pet.y())

    def start_drag(self):
        self.dragging = True
        self.velocity_y = 0

    def end_drag(self):
        self.dragging = False
        self.sync_position()
        self.velocity_y = 0

    def toggle(self):
        self.enabled = not self.enabled
        self.sync_position()
        self.velocity_y = 0
        self.last_time = time.monotonic()

    def change_state(self, state):
        if self.state == state:
            return

        self.state = state
        self.pet.play_animation(state)

    def update(self):
        now = time.monotonic()
        dt = min(now - self.last_time, 0.05)
        self.last_time = now

        if not self.pet.isVisible():
            return

        if (
            not self.enabled
            or self.dragging
            or self.behavior_locked
        ):
            self.sync_position()
            return

        screen = QApplication.screenAt(
            self.pet.frameGeometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

        geometry = screen.availableGeometry()

        left = geometry.x()
        top = geometry.y()

        right = max(
            left,
            geometry.x() + geometry.width()
            - self.pet.width()
        )

        ground = max(
            top,
            geometry.y() + geometry.height()
            - self.pet.height()
            - SCREEN_MARGIN
        )

        self.y = max(top, self.y)

        if self.y < ground:
            self.velocity_y = min(
                self.velocity_y + GRAVITY * dt,
                MAX_FALL_SPEED
            )

            self.y += self.velocity_y * dt

            if self.y >= ground:
                self.y = ground
                self.velocity_y = 0

                self.change_state("idle")

                self.state_time = random.uniform(
                    MIN_IDLE_TIME,
                    MAX_IDLE_TIME
                )

            else:
                self.change_state("fall")

        else:
            self.y = ground
            self.velocity_y = 0

            if self.state == "fall":
                self.change_state("idle")

                self.state_time = random.uniform(
                    MIN_IDLE_TIME,
                    MAX_IDLE_TIME
                )

            self.state_time -= dt

            if self.state_time <= 0:
                if self.state == "idle":
                    self.change_state("walk")

                    self.direction = random.choice([-1, 1])

                    self.speed = random.uniform(
                        MIN_WALK_SPEED,
                        MAX_WALK_SPEED
                    )

                    self.state_time = random.uniform(
                        MIN_WALK_TIME,
                        MAX_WALK_TIME
                    )

                else:
                    self.change_state("idle")

                    self.state_time = random.uniform(
                        MIN_IDLE_TIME,
                        MAX_IDLE_TIME
                    )

            if self.state == "walk":
                self.x += (
                    self.direction * self.speed * dt
                )

        if self.x <= left:
            self.x = left
            self.direction = 1

        elif self.x >= right:
            self.x = right
            self.direction = -1

        self.pet.move(
            round(self.x),
            round(self.y)
        )