from copy import deepcopy
from uuid import uuid4

from PySide6.QtCore import QObject, Signal


GAMES = {
    "catch": {
        "name": "接草莓",
        "emoji": "🍓",
        "reward": 2,
        "max_score": 200,
        "description": "移动篮子接住草莓"
    },
    "memory": {
        "name": "情侣翻牌",
        "emoji": "💗",
        "reward": 5,
        "max_score": 8,
        "description": "寻找相同的卡片"
    },
    "whack": {
        "name": "戳戳布布",
        "emoji": "🐻",
        "reward": 2,
        "max_score": 200,
        "description": "快速点击出现的布布"
    },
    "rhythm": {
        "name": "甜蜜节奏",
        "emoji": "🎵",
        "reward": 2,
        "max_score": 200,
        "description": "使用 ASDF 命中音符"
    }
}


MAX_REWARD = 100


class GameEngine(QObject):
    changed = Signal()

    def __init__(self, life):
        super().__init__()

        self.life = life
        self.active_session = None

        self.initialize_data()

    def initialize_data(self):
        games = self.life.data.get(
            "games",
            {}
        )

        if not isinstance(games, dict):
            games = {}

        cleaned = {}

        for game_id in GAMES:
            record = games.get(
                game_id,
                {}
            )

            if not isinstance(record, dict):
                record = {}

            cleaned[game_id] = {}

            for field in (
                "high_score",
                "plays",
                "total_score",
                "earned_coins"
            ):
                value = record.get(
                    field,
                    0
                )

                if type(value) is not int or value < 0:
                    value = 0

                cleaned[game_id][field] = value

        self.life.data["games"] = cleaned

    @property
    def data(self):
        return self.life.data["games"]

    def start_session(self, game_id):
        if game_id not in GAMES:
            return None

        if self.active_session is not None:
            return None

        session_id = uuid4().hex

        self.active_session = {
            "id": session_id,
            "game_id": game_id
        }

        return session_id

    def cancel_session(self, session_id):
        if self.active_session is None:
            return

        if self.active_session["id"] == session_id:
            self.active_session = None

    def finish_session(self, session_id, score):
        session = self.active_session

        if session is None:
            return False, "没有正在进行的游戏。"

        if session["id"] != session_id:
            return False, "游戏会话无效。"

        game_id = session["game_id"]

        if type(score) is not int:
            return False, "分数无效。"

        if not 0 <= score <= GAMES[game_id]["max_score"]:
            return False, "分数超出有效范围。"

        reward = min(
            MAX_REWARD,
            score * GAMES[game_id]["reward"]
        )

        previous = deepcopy(
            self.life.data
        )

        record = self.data[game_id]

        new_record = (
            score > record["high_score"]
        )

        record["high_score"] = max(
            record["high_score"],
            score
        )

        record["plays"] += 1
        record["total_score"] += score
        record["earned_coins"] += reward

        self.life.data["coins"] += reward

        self.active_session = None

        if not self.life.commit(previous):
            return False, "存档失败，本局奖励未发放。"

        self.changed.emit()

        for pet in self.life.pets:
            stats = pet.behavior.stats

            stats.mood = stats.clamp(
                stats.mood + 5
            )

        if new_record:
            message = (
                f"新纪录！得分 {score}，"
                f"获得 {reward} 金币！"
            )

        else:
            message = (
                f"游戏结束！得分 {score}，"
                f"获得 {reward} 金币。"
            )

        return True, message

    def snapshot(self):
        return deepcopy(self.data)

    def stop(self):
        self.active_session = None