import json

from copy import deepcopy
from datetime import date
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

PRIVATE_DIR = BASE_DIR / "private"

CONFIG_FILE = PRIVATE_DIR / "love.json"


DEFAULT_CONFIG = {
    "sender": "Someone who loves you",
    "recipient": "My favorite person",
    "relationship_start": "",
    "special_dates": [],
    "letters": [
        "今天也要开开心心的哦！",
        "累了就休息一下，一二布布陪着你。",
        "希望你的每一天都有一点小幸福。",
        "记得好好吃饭，好好睡觉。"
    ],
    "photos": [],
    "voices": [],
    "secret_code": "",
    "secret_message": "你发现了一个隐藏的小惊喜！",
    "morning_messages": [
        "早安！今天也要元气满满！",
        "新的一天开始啦！"
    ],
    "night_messages": [
        "晚安，做个甜甜的梦。",
        "今天辛苦啦，早点休息哦。"
    ]
}


class LoveConfig:
    def __init__(self):
        self.data = deepcopy(DEFAULT_CONFIG)
        self.error = ""

        self.load()

    def load(self):
        if not CONFIG_FILE.exists():
            return

        try:
            with CONFIG_FILE.open(
                "r",
                encoding="utf-8-sig"
            ) as file:
                raw = json.load(file)

            if not isinstance(raw, dict):
                raise ValueError("Invalid configuration")

            for key, default in DEFAULT_CONFIG.items():
                value = raw.get(key, default)

                if isinstance(value, type(default)):
                    self.data[key] = value

            for key in (
                "letters",
                "morning_messages",
                "night_messages"
            ):
                self.data[key] = [
                    item.strip()
                    for item in self.data[key]
                    if isinstance(item, str)
                    and item.strip()
                ]

            for key in (
                "special_dates",
                "photos",
                "voices"
            ):
                self.data[key] = [
                    item
                    for item in self.data[key]
                    if isinstance(item, dict)
                ]

        except (OSError, ValueError, TypeError) as error:
            self.error = str(error)

            self.data = deepcopy(DEFAULT_CONFIG)

    def get(self, key):
        return self.data.get(key)

    def parse_date(self, value):
        if not isinstance(value, str):
            return None

        try:
            return date.fromisoformat(value)

        except ValueError:
            return None

    def relationship_date(self):
        return self.parse_date(
            self.get("relationship_start")
        )

    def media_path(self, folder, filename):
        if folder not in ("photos", "voices"):
            return None

        if not isinstance(filename, str):
            return None

        try:
            root = (
                PRIVATE_DIR / folder
            ).resolve()

            path = (
                root / filename
            ).resolve()

            if not path.is_relative_to(root):
                return None

            if not path.is_file():
                return None

            return path

        except (OSError, ValueError, RuntimeError):
            return None