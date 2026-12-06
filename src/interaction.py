import random
import time

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication


class InteractionEngine:
    def __init__(self, pets):
        self.pets = pets

        self.affection = 0
        self.interaction_count = 0

        self.state = "idle"
        self.event = None

        self.actor = None
        self.target = None

        self.speed = 110
        self.position_x = 0.0

        self.action_until = 0
        self.approach_until = 0

        self.next_interaction = (
            time.monotonic() + 8
        )

        self.last_time = time.monotonic()

        self.timer = QTimer(pets[0])
        self.timer.timeout.connect(self.update)
        self.timer.start(30)

    def update(self):
        now = time.monotonic()
        dt = min(now - self.last_time, 0.05)
        self.last_time = now

        if self.state == "idle":
            if now >= self.next_interaction:
                self.try_interaction()

        elif self.state == "approach":
            self.approach_target(dt)

        elif self.state == "interacting":
            if not self.valid_interaction():
                self.finish_interaction()
                return

            if now >= self.action_until:
                self.complete_interaction()

    def available(self, pet):
        return (
            pet.isVisible()
            and pet.physics.enabled
            and not pet.physics.dragging
            and not pet.physics.behavior_locked
            and pet.physics.state != "fall"
            and pet.behavior.state == "normal"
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

    def try_interaction(self):
        self.next_interaction = (
            time.monotonic() + 5
        )

        first, second = self.pets

        if not self.same_screen(first, second):
            return

        if (
            self.available(first)
            and second.behavior.state == "sleep"
            and not second.physics.dragging
        ):
            self.start_interaction(
                first, second, "comfort"
            )
            return

        if (
            self.available(second)
            and first.behavior.state == "sleep"
            and not first.physics.dragging
        ):
            self.start_interaction(
                second, first, "comfort"
            )
            return

        if not (
            self.available(first)
            and self.available(second)
        ):
            return

        actor, target = random.sample(
            self.pets, 2
        )

        event = random.choices(
            ["hug", "kiss", "chase", "fight"],
            weights=[35, 30, 25, 10],
            k=1
        )[0]

        self.start_interaction(
            actor, target, event
        )

    def start_interaction(self, actor, target, event):
        self.actor = actor
        self.target = target
        self.event = event

        self.state = "approach"
        self.position_x = float(actor.x())

        self.approach_until = (
            time.monotonic() + 30
        )

        actor.behavior.begin_interaction()

        if event not in ("chase", "comfort"):
            target.behavior.begin_interaction()

        actor.play_animation("walk")

        messages = {
            "hug": "抱抱！我来啦！",
            "kiss": "嘿嘿，偷偷过去...",
            "chase": "别跑！抓到你啦！",
            "fight": "哼！我要找你算账！",
            "comfort": "我来陪你睡觉。"
        }

        actor.say(messages[event])

        if event == "chase":
            target.say("来抓我呀！")

            target.physics.change_state("walk")

            target.physics.state_time = 30

            if target.x() >= actor.x():
                target.physics.direction = 1
            else:
                target.physics.direction = -1

    def valid_interaction(self):
        if self.actor is None or self.target is None:
            return False

        for pet in (self.actor, self.target):
            if not pet.isVisible():
                return False

            if pet.physics.dragging:
                return False

            if not pet.physics.enabled:
                return False

        if not self.same_screen(
            self.actor, self.target
        ):
            return False

        if self.actor.behavior.state != "couple":
            return False

        if self.event == "comfort":
            return self.target.behavior.state == "sleep"

        if (
            self.event == "chase"
            and self.state == "approach"
        ):
            return (
                self.target.behavior.state == "normal"
                and self.target.physics.state != "fall"
            )

        return self.target.behavior.state == "couple"

    def approach_target(self, dt):
        if not self.valid_interaction():
            self.finish_interaction()
            return

        if time.monotonic() >= self.approach_until:
            self.finish_interaction()
            return

        actor = self.actor
        target = self.target

        screen = QApplication.screenAt(
            actor.frameGeometry().center()
        )

        if screen is None:
            self.finish_interaction()
            return

        area = screen.availableGeometry()

        left = area.x()

        right = max(
            left,
            area.x() + area.width() - actor.width()
        )

        spacing = 8

        left_position = (
            target.x() - actor.width() + spacing
        )

        right_position = (
            target.x() + target.width() - spacing
        )

        candidates = [
            x for x in (left_position, right_position)
            if left <= x <= right
        ]

        if not candidates:
            self.finish_interaction()
            return

        destination = min(
            candidates,
            key=lambda x: abs(x - self.position_x)
        )

        distance = destination - self.position_x

        step = self.speed * dt

        if abs(distance) <= step + 2:
            self.position_x = float(destination)

            actor.move(
                round(self.position_x),
                actor.y()
            )

            actor.physics.sync_position()

            self.perform_interaction()
            return

        if distance > 0:
            self.position_x += step
        else:
            self.position_x -= step

        self.position_x = max(
            left,
            min(right, self.position_x)
        )

        actor.move(
            round(self.position_x),
            actor.y()
        )

        actor.physics.sync_position()

    def perform_interaction(self):
        self.state = "interacting"

        if self.event == "chase":
            self.target.behavior.begin_interaction()

        events = {
            "hug": {
                "actor": "最喜欢抱抱你啦！",
                "target": "再抱一会儿嘛！",
                "animation": "hug",
                "duration": 4
            },
            "kiss": {
                "actor": "啵唧！",
                "target": "哎呀！害羞啦！",
                "animation": "kiss",
                "duration": 3
            },
            "chase": {
                "actor": "抓到你啦！",
                "target": "下次肯定跑得更快！",
                "animation": "happy",
                "duration": 3
            },
            "fight": {
                "actor": "哼！不理你了！",
                "target": "明明就是你的错！",
                "animation": "angry",
                "duration": 4
            },
            "comfort": {
                "actor": "晚安，我在这里陪你。",
                "target": None,
                "animation": "idle",
                "duration": 8
            }
        }

        action = events[self.event]

        self.actor.play_animation(
            action["animation"]
        )

        self.actor.say(action["actor"])

        if self.event != "comfort":
            self.target.play_animation(
                action["animation"]
            )

            self.target.say(action["target"])

        self.action_until = (
            time.monotonic() + action["duration"]
        )

    def complete_interaction(self):
        rewards = {
            "hug": 5,
            "kiss": 8,
            "chase": 3,
            "comfort": 6,
            "reconcile": 4
        }

        if self.event == "fight":
            self.actor.behavior.stats.annoy()
            self.target.behavior.stats.annoy()

            self.event = "reconcile"

            self.actor.say("对不起嘛，抱抱好不好？")
            self.target.say("好吧，原谅你啦！")

            self.actor.play_animation("happy")
            self.target.play_animation("happy")

            self.action_until = (
                time.monotonic() + 4
            )

            return

        reward = rewards.get(self.event, 0)

        self.affection = min(
            100,
            self.affection + reward
        )

        self.interaction_count += 1

        for pet in (self.actor, self.target):
            stats = pet.behavior.stats

            stats.mood = stats.clamp(
                stats.mood + reward
            )

        self.finish_interaction()

    def finish_interaction(self):
        for pet in (self.actor, self.target):
            if pet is None:
                continue

            if pet.behavior.state == "couple":
                pet.behavior.finish_action()

        self.actor = None
        self.target = None
        self.event = None

        self.state = "idle"

        self.next_interaction = (
            time.monotonic()
            + random.uniform(15, 35)
        )

    def stop(self):
        self.timer.stop()
        self.finish_interaction()

    def snapshot(self):
        return {
            "Affection": self.affection,
            "Interactions": self.interaction_count
        }