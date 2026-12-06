import random
import time

from PySide6.QtCore import QTimer

from src.stats import PetStats


class BehaviorEngine:
    def __init__(self, pet):
        self.pet = pet
        self.stats = PetStats(pet.character)

        self.state = "normal"
        self.state_until = 0

        self.click_times = []
        self.last_time = time.monotonic()

        self.last_message = time.monotonic()

        self.timer = QTimer(pet)
        self.timer.timeout.connect(self.update)
        self.timer.start(1000)

    def update(self):
        now = time.monotonic()
        dt = min(now - self.last_time, 2)
        self.last_time = now

        if self.state == "normal":
            current_state = self.pet.physics.state
        else:
            current_state = self.state

        self.stats.update(dt, current_state)

        if self.pet.physics.dragging:
            return

        if self.state == "couple":
            return

        if self.state == "sleep":
            if self.stats.energy >= 90:
                self.finish_action()
                self.pet.say("睡饱啦！")
            return

        if self.state != "normal":
            if now >= self.state_until:
                self.finish_action()
            return

        if not self.pet.physics.enabled:
            return

        if self.pet.physics.state == "fall":
            return

        if self.stats.energy <= 25:
            self.sleep()
            return

        if now - self.last_message >= 25:
            self.last_message = now

            if self.stats.hunger < 30:
                self.pet.say("肚子饿扁啦！")

            elif self.stats.mood < 30:
                self.pet.say("可以陪陪我吗？")

            elif random.random() < 0.4:
                self.random_message()

    def start_action(self, state, duration):
        self.state = state

        self.state_until = (
            time.monotonic() + duration
        )

        self.pet.physics.behavior_locked = True

        self.pet.play_animation(state)

    def begin_interaction(self):
        self.state = "couple"

        self.state_until = 0

        self.pet.physics.behavior_locked = True
        self.pet.physics.velocity_y = 0

    def finish_action(self):
        self.state = "normal"
        self.state_until = 0

        self.pet.physics.behavior_locked = False

        self.pet.physics.state = "idle"
        self.pet.physics.state_time = 2

        self.pet.physics.sync_position()

        self.pet.play_animation("idle")

    def interrupt(self):
        if self.state != "normal":
            self.finish_action()

    def sleep(self):
        self.start_action("sleep", 0)
        self.pet.say("困困...晚安")

    def feed(self):
        self.stats.feed()

        self.start_action("eat", 3)

        self.pet.say(
            random.choice([
                "好好吃！",
                "还想再吃一口！",
                "谢谢投喂！",
                "幸福就是有东西吃！"
            ])
        )

    def on_click(self):
        now = time.monotonic()

        self.click_times = [
            t for t in self.click_times
            if now - t < 3
        ]

        self.click_times.append(now)

        if len(self.click_times) >= self.stats.patience:
            self.stats.annoy()

            self.start_action("angry", 4)

            self.pet.say("不要再戳我啦！")

            self.click_times.clear()
            return

        self.stats.pet()

        self.start_action("happy", 2)

        self.pet.say(
            random.choice([
                "嘿嘿！",
                "喜欢你！",
                "再摸一下嘛！",
                "抱抱！"
            ])
        )

    def random_message(self):
        if self.pet.character == "bubu":
            messages = [
                "今天吃什么好呢？",
                "想吃小蛋糕！",
                "偷偷休息一下。",
                "一二跑哪里去了？",
                "想和一二贴贴！"
            ]

        else:
            messages = [
                "布布在哪里呀？",
                "今天也要开心哦！",
                "想出去玩！",
                "快来陪我玩！",
                "布布怎么还不来找我！"
            ]

        self.pet.say(random.choice(messages))