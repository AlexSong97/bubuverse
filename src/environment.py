import random
import time

from datetime import datetime

from PySide6.QtCore import QTimer
from PySide6.QtGui import QCursor

from src.system_api import SystemAPI


class EnvironmentEngine:
    def __init__(self, pets, interaction):
        self.pets = pets
        self.interaction = interaction

        self.system = SystemAPI()

        self.enabled = True
        self.fullscreen_enabled = True
        self.fullscreen_hidden = False

        self.auto_sleeping = False
        self.sleeping_pets = []

        self.idle_threshold = 300
        self.rest_threshold = 3600
        self.battery_threshold = 20

        self.active_seconds = 0
        self.last_update = time.monotonic()

        self.last_battery_warning = None
        self.last_night_warning = None

        self.last_greeting = None
        self.greeting_date = None

        self.hover_started = {}
        self.hover_cooldown = {}

        self.timer = QTimer(pets[0])
        self.timer.timeout.connect(self.update)
        self.timer.start(1000)

    def update(self):
        now = time.monotonic()

        dt = min(now - self.last_update, 2)

        self.last_update = now

        if not self.enabled:
            return

        self.check_fullscreen()

        if self.fullscreen_hidden:
            return

        idle_seconds = self.system.get_idle_seconds()

        if idle_seconds is not None:
            self.check_user_activity(
                idle_seconds,
                dt
            )

        if self.auto_sleeping:
            return

        self.check_time()
        self.check_battery()
        self.check_cursor()

    def available_pets(self):
        return [
            pet for pet in self.pets
            if pet.isVisible()
            and not pet.physics.dragging
            and pet.behavior.state == "normal"
            and pet.physics.state != "fall"
        ]

    def speak(self, message):
        available = self.available_pets()

        if not available:
            return False

        pet = random.choice(available)

        pet.say(message)

        return True

    def check_time(self):
        current = datetime.now()
        today = current.date()
        hour = current.hour

        if self.greeting_date != today:
            self.greeting_date = today
            self.last_greeting = None

        greeting = None
        message = None

        if 6 <= hour < 11:
            greeting = "morning"
            message = "早安呀！今天也要开心哦！"

        elif 11 <= hour < 14:
            greeting = "noon"
            message = "中午啦！记得好好吃饭！"

        elif 17 <= hour < 22:
            greeting = "evening"
            message = "辛苦啦！今天过得怎么样？"

        if (
            greeting is not None
            and self.last_greeting != greeting
        ):
            if self.speak(message):
                self.last_greeting = greeting

        if hour >= 23 or hour < 5:
            now = time.monotonic()

            if (
                self.last_night_warning is None
                or now - self.last_night_warning >= 3600
            ):
                if self.speak(
                    "这么晚啦，早点睡觉好不好？"
                ):
                    self.last_night_warning = now

    def check_battery(self):
        battery = self.system.get_battery()

        if battery is None:
            return

        if battery["plugged"]:
            self.last_battery_warning = None
            return

        percent = battery["percent"]

        if percent > self.battery_threshold:
            return

        now = time.monotonic()

        if (
            self.last_battery_warning is not None
            and now - self.last_battery_warning < 900
        ):
            return

        message = (
            f"电脑只剩{int(percent)}%电量啦！"
            "快给它充电！"
        )

        if self.speak(message):
            self.last_battery_warning = now

    def check_user_activity(self, idle_seconds, dt):
        if idle_seconds >= self.idle_threshold:
            self.active_seconds = 0

            if not self.auto_sleeping:
                self.enter_idle_mode()

            return

        if self.auto_sleeping:
            if idle_seconds < 5:
                self.leave_idle_mode()

            return

        if idle_seconds < 60:
            self.active_seconds += dt

        elif idle_seconds >= 120:
            self.active_seconds = 0

        if self.active_seconds >= self.rest_threshold:
            if self.speak(
                "已经忙了好久啦，起来活动一下嘛！"
            ):
                self.active_seconds = 0

    def enter_idle_mode(self):
        if any(
            pet.physics.dragging
            for pet in self.pets
        ):
            return

        self.auto_sleeping = True

        self.interaction.finish_interaction()
        self.interaction.timer.stop()

        self.sleeping_pets.clear()

        for pet in self.pets:
            if pet.behavior.state != "sleep":
                pet.behavior.sleep()

                self.sleeping_pets.append(pet)

            pet.behavior.timer.stop()

    def leave_idle_mode(self):
        self.auto_sleeping = False

        for pet in self.pets:
            if pet in self.sleeping_pets:
                if pet.behavior.state == "sleep":
                    pet.behavior.finish_action()

            pet.behavior.last_time = time.monotonic()

            if not self.fullscreen_hidden:
                pet.behavior.timer.start(1000)

        self.sleeping_pets.clear()

        self.interaction.last_time = time.monotonic()

        self.interaction.next_interaction = (
            time.monotonic() + 10
        )

        if not self.fullscreen_hidden:
            self.interaction.timer.start(30)

        self.speak("你回来啦！好想你呀！")

    def check_fullscreen(self):
        if not self.fullscreen_enabled:
            if self.fullscreen_hidden:
                self.leave_fullscreen()

            return

        excluded = [
            int(pet.winId())
            for pet in self.pets
        ]

        fullscreen = self.system.is_fullscreen(
            excluded
        )

        if fullscreen and not self.fullscreen_hidden:
            self.enter_fullscreen()

        elif not fullscreen and self.fullscreen_hidden:
            self.leave_fullscreen()

    def enter_fullscreen(self):
        self.fullscreen_hidden = True

        self.interaction.finish_interaction()
        self.interaction.timer.stop()

        for pet in self.pets:
            pet.bubble.hide()

            pet.physics.timer.stop()
            pet.behavior.timer.stop()

            if pet.animation.movie is not None:
                pet.animation.movie.setPaused(True)

            pet.hide()

    def leave_fullscreen(self):
        self.fullscreen_hidden = False

        for pet in self.pets:
            pet.show()

            pet.physics.last_time = time.monotonic()
            pet.behavior.last_time = time.monotonic()

            pet.physics.timer.start()

            if not self.auto_sleeping:
                pet.behavior.timer.start(1000)

            if pet.animation.movie is not None:
                pet.animation.movie.setPaused(False)

        self.interaction.last_time = time.monotonic()

        self.interaction.next_interaction = (
            time.monotonic() + 10
        )

        if not self.auto_sleeping:
            self.interaction.timer.start(30)

    def check_cursor(self):
        cursor = QCursor.pos()
        now = time.monotonic()

        for pet in self.pets:
            name = pet.character

            area = pet.frameGeometry().adjusted(
                -40, -40, 40, 40
            )

            if not area.contains(cursor):
                self.hover_started.pop(name, None)
                continue

            if pet not in self.available_pets():
                self.hover_started.pop(name, None)
                continue

            if name not in self.hover_started:
                self.hover_started[name] = now

            if now - self.hover_started[name] < 2:
                continue

            last = self.hover_cooldown.get(name)

            if last is not None and now - last < 30:
                continue

            messages = [
                "嘿嘿，你在看我吗？",
                "发现你啦！",
                "快来摸摸我！",
                "想要抱抱！",
                "今天也喜欢你！"
            ]

            pet.say(random.choice(messages))

            self.hover_cooldown[name] = now

    def toggle(self):
        self.enabled = not self.enabled

        if not self.enabled:
            if self.fullscreen_hidden:
                self.leave_fullscreen()

            if self.auto_sleeping:
                self.leave_idle_mode()

        self.last_update = time.monotonic()

    def toggle_fullscreen(self):
        self.fullscreen_enabled = (
            not self.fullscreen_enabled
        )

        if (
            not self.fullscreen_enabled
            and self.fullscreen_hidden
        ):
            self.leave_fullscreen()

    def snapshot(self):
        return {
            "Enabled": self.enabled,
            "Idle Seconds": self.system.get_idle_seconds(),
            "Battery": self.system.get_battery(),
            "Fullscreen": self.fullscreen_hidden,
            "Auto Sleep": self.auto_sleeping,
            "Active Minutes": int(
                self.active_seconds / 60
            )
        }

    def stop(self):
        self.timer.stop()