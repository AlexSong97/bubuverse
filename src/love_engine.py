import calendar
import hashlib
import random
import time

from copy import deepcopy
from datetime import date, datetime

from PySide6.QtCore import (
    QObject,
    QTimer,
    Signal,
    QUrl
)

from PySide6.QtMultimedia import (
    QMediaPlayer,
    QAudioOutput
)

from src.love_config import LoveConfig


SURPRISE_INTERVAL = 300
SURPRISE_CHANCE = 0.20
SECRET_REWARD = 50


class LoveEngine(QObject):
    changed = Signal()

    def __init__(self, life):
        super().__init__()

        self.life = life

        self.config = LoveConfig()

        self.last_surprise = time.monotonic()

        self.initialize_data()

        self.audio = QAudioOutput(self)
        self.audio.setVolume(0.5)

        self.player = QMediaPlayer(self)

        self.player.setAudioOutput(
            self.audio
        )

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update
        )

        self.timer.start(5000)

    def initialize_data(self):
        raw = self.life.data.get("love", {})

        if not isinstance(raw, dict):
            raw = {}

        inbox = raw.get("inbox", [])

        if not isinstance(inbox, list):
            inbox = []

        inbox = [
            item
            for item in inbox
            if isinstance(item, dict)
            and isinstance(item.get("id"), str)
            and isinstance(item.get("received_at"), str)
        ]

        events = raw.get("events", {})

        if not isinstance(events, dict):
            events = {}

        events = {
            key: value
            for key, value in events.items()
            if isinstance(key, str)
            and isinstance(value, str)
        }

        self.life.data["love"] = {
            "inbox": inbox,
            "events": events,
            "secret_unlocked": (
                raw.get("secret_unlocked") is True
            )
        }

    @property
    def data(self):
        return self.life.data["love"]

    def commit(self, previous):
        if not self.life.commit(previous):
            return False

        self.changed.emit()

        return True

    def relationship_days(self):
        start = self.config.relationship_date()

        if start is None:
            return None

        today = date.today()

        if start > today:
            return None

        return (today - start).days

    def annual_date(self, original, year):
        last_day = calendar.monthrange(
            year,
            original.month
        )[1]

        return date(
            year,
            original.month,
            min(original.day, last_day)
        )

    def next_anniversary(self, original):
        today = date.today()

        target = self.annual_date(
            original,
            today.year
        )

        if target < today:
            target = self.annual_date(
                original,
                today.year + 1
            )

        return target

    def special_dates(self):
        today = date.today()

        result = []

        start = self.config.relationship_date()

        if start is not None and start <= today:
            target = self.next_anniversary(start)

            result.append({
                "name": "恋爱纪念日",
                "date": target,
                "days": (target - today).days
            })

        for item in self.config.get("special_dates"):
            name = item.get("name")
            original = self.config.parse_date(
                item.get("date")
            )

            if not isinstance(name, str):
                continue

            if original is None:
                continue

            if item.get("annual", True) is True:
                target = self.next_anniversary(
                    original
                )

            else:
                target = original

                if target < today:
                    continue

            result.append({
                "name": name,
                "date": target,
                "days": (target - today).days
            })

        return sorted(
            result,
            key=lambda item: item["days"]
        )

    def available_pets(self):
        return [
            pet
            for pet in self.life.pets
            if pet.isVisible()
            and pet.behavior.state == "normal"
            and not pet.physics.dragging
            and pet.physics.state != "fall"
        ]

    def say(self, message):
        pets = self.available_pets()

        if not pets:
            return False

        pet = random.choice(pets)

        pet.say(message)

        return True

    def letter_id(self, message):
        return hashlib.sha256(
            message.encode("utf-8")
        ).hexdigest()

    def unread_letters(self):
        received = {
            item["id"]
            for item in self.data["inbox"]
        }

        return [
            message
            for message in self.config.get("letters")
            if self.letter_id(message) not in received
        ]

    def receive_letter(self):
        letters = self.unread_letters()

        if not letters:
            return False, "暂时没有新的情书啦！"

        message = random.choice(letters)

        previous = deepcopy(
            self.life.data
        )

        self.data["inbox"].append({
            "id": self.letter_id(message),
            "received_at": datetime.now().isoformat(
                timespec="seconds"
            )
        })

        if not self.commit(previous):
            return False, "情书保存失败。"

        self.say("收到一封新的情书啦！")

        return True, message

    def inbox(self):
        letters = {
            self.letter_id(message): message
            for message in self.config.get("letters")
        }

        result = []

        for item in reversed(self.data["inbox"]):
            message = letters.get(item["id"])

            if message is None:
                continue

            result.append({
                "message": message,
                "received_at": item["received_at"]
            })

        return result

    def photos(self):
        result = []

        for item in self.config.get("photos"):
            path = self.config.media_path(
                "photos",
                item.get("file")
            )

            if path is None:
                continue

            if path.suffix.lower() not in (
                ".png",
                ".jpg",
                ".jpeg",
                ".webp"
            ):
                continue

            result.append({
                "path": path,
                "title": str(
                    item.get("title", "我们的回忆")
                ),
                "description": str(
                    item.get("description", "")
                )
            })

        return result

    def voices(self):
        result = []

        for item in self.config.get("voices"):
            path = self.config.media_path(
                "voices",
                item.get("file")
            )

            if path is None:
                continue

            if path.suffix.lower() not in (
                ".mp3",
                ".wav",
                ".m4a",
                ".ogg"
            ):
                continue

            result.append({
                "path": path,
                "title": str(
                    item.get("title", "专属语音")
                )
            })

        return result

    def play_voice(self, index):
        voices = self.voices()

        if not 0 <= index < len(voices):
            return False, "没有找到语音文件。"

        voice = voices[index]

        self.player.stop()

        self.player.setSource(
            QUrl.fromLocalFile(
                str(voice["path"])
            )
        )

        self.player.play()

        return True, f"正在尝试播放：{voice['title']}"

    def stop_voice(self):
        self.player.stop()

    def unlock_secret(self, code):
        expected = self.config.get("secret_code")

        if not expected:
            return False, "暂时没有设置秘密口令。"

        if code.strip().casefold() != expected.strip().casefold():
            return False, "口令不正确，再想想哦！"

        if self.data["secret_unlocked"]:
            return True, self.config.get("secret_message")

        previous = deepcopy(
            self.life.data
        )

        self.data["secret_unlocked"] = True

        self.life.data["coins"] += SECRET_REWARD

        if not self.commit(previous):
            return False, "彩蛋解锁失败。"

        self.say("你发现了隐藏彩蛋！")

        return True, (
            self.config.get("secret_message")
            + f"\n\n获得 {SECRET_REWARD} 金币！"
        )

    def trigger_daily_event(self, event_id, message):
        today = date.today().isoformat()

        if self.data["events"].get(event_id) == today:
            return

        if not self.available_pets():
            return

        previous = deepcopy(
            self.life.data
        )

        self.data["events"][event_id] = today

        if self.commit(previous):
            self.say(message)

    def check_greetings(self):
        hour = datetime.now().hour

        if 6 <= hour < 10:
            messages = self.config.get(
                "morning_messages"
            )

            if messages:
                self.trigger_daily_event(
                    "morning",
                    random.choice(messages)
                )

        elif 21 <= hour < 24:
            messages = self.config.get(
                "night_messages"
            )

            if messages:
                self.trigger_daily_event(
                    "night",
                    random.choice(messages)
                )

    def check_anniversaries(self):
        for item in self.special_dates():
            if item["days"] == 0:
                event_id = (
                    "special:"
                    + item["name"]
                )

                self.trigger_daily_event(
                    event_id,
                    f"今天是{item['name']}！要开心哦！"
                )

    def check_surprise(self):
        now = time.monotonic()

        if now - self.last_surprise < SURPRISE_INTERVAL:
            return

        if not self.available_pets():
            return

        self.last_surprise = now

        if random.random() >= SURPRISE_CHANCE:
            return

        if self.unread_letters():
            self.receive_letter()

        else:
            self.say(
                random.choice([
                    "有人正在偷偷想你哦！",
                    "今天也值得被好好爱着。",
                    "送你一个大大的抱抱！"
                ])
            )

    def update(self):
        self.check_greetings()

        self.check_anniversaries()

        self.check_surprise()

    def stop(self):
        self.timer.stop()

        self.player.stop()