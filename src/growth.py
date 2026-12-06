import random
import time

from copy import deepcopy
from datetime import date, datetime

from PySide6.QtCore import QObject, QTimer, Signal

from src.growth_config import (
    QUESTS,
    SKILLS,
    DESTINATIONS,
    RANDOM_EVENTS,
    SEASON_MESSAGES,
    HOLIDAYS,
    DAILY_QUEST_COUNT,
    EVENT_INTERVAL,
    MAX_DIARY_ENTRIES,
    get_level,
    get_title,
    required_xp
)


class GrowthEngine(QObject):
    changed = Signal()

    def __init__(self, life, interaction):
        super().__init__()

        self.life = life
        self.interaction = interaction

        self.last_event = time.monotonic()

        self.initialize_data()

        self.refresh_daily_quests()

        self.timer = QTimer(self)

        self.timer.timeout.connect(self.update)

        self.timer.start(5000)

    @property
    def data(self):
        return self.life.data["growth"]

    def initialize_data(self):
        defaults = {
            "xp": 0,
            "created_at": date.today().isoformat(),
            "quest_date": "",
            "quests": {},
            "diary": [],
            "souvenirs": {},
            "travel": None,
            "completed_quests": 0,
            "events": {},
            "last_counters": {}
        }

        saved = self.life.data.get("growth")

        if not isinstance(saved, dict):
            saved = {}

        for key, value in defaults.items():
            if key not in saved:
                saved[key] = deepcopy(value)

        for key in (
            "quests",
            "souvenirs",
            "events",
            "last_counters"
        ):
            if not isinstance(saved[key], dict):
                saved[key] = {}

        if not isinstance(saved["diary"], list):
            saved["diary"] = []

        if type(saved["xp"]) is not int:
            saved["xp"] = 0

        saved["xp"] = max(0, saved["xp"])

        if type(saved["completed_quests"]) is not int:
            saved["completed_quests"] = 0

        saved["completed_quests"] = max(
            0,
            saved["completed_quests"]
        )

        if not isinstance(saved["travel"], dict):
            saved["travel"] = None

        self.life.data["growth"] = saved

    def commit(self, previous):
        if not self.life.commit(previous):
            return False

        self.changed.emit()

        return True

    def level(self):
        return get_level(self.data["xp"])[0]

    def add_diary(self, message):
        self.data["diary"].append({
            "time": datetime.now().isoformat(
                timespec="seconds"
            ),
            "message": message
        })

        self.data["diary"] = (
            self.data["diary"][-MAX_DIARY_ENTRIES:]
        )

    def add_xp(self, amount):
        old_level = self.level()

        self.data["xp"] += max(0, int(amount))

        new_level = self.level()

        if new_level > old_level:
            self.add_diary(
                f"成长等级提升到了 Lv. {new_level}！"
            )

        return new_level > old_level

    def say(self, message):
        pets = [
            pet
            for pet in self.life.pets
            if pet.isVisible()
            and not pet.physics.dragging
            and pet.behavior.state == "normal"
        ]

        if pets:
            random.choice(pets).say(message)

    def counters(self):
        data = self.life.data

        care = sum(
            data.get("care_count", {}).values()
        )

        games = sum(
            record.get("plays", 0)
            for record in data.get(
                "games", {}
            ).values()
        )

        home = data.get("home", {})

        garden = home.get("garden", {})

        harvests = garden.get("harvests", 0)

        checkin = int(
            data.get("last_checkin")
            == date.today().isoformat()
        )

        return {
            "care": care,
            "play": games,
            "interaction": (
                self.interaction.interaction_count
            ),
            "harvest": harvests,
            "checkin": checkin
        }

    def refresh_daily_quests(self):
        today = date.today().isoformat()

        if self.data["quest_date"] == today:
            return

        previous = deepcopy(self.life.data)

        selected = random.sample(
            list(QUESTS),
            DAILY_QUEST_COUNT
        )

        counters = self.counters()

        self.data["quest_date"] = today

        self.data["quests"] = {
            quest_id: {
                "progress": (
                    counters["checkin"]
                    if quest_id == "checkin"
                    else 0
                ),
                "claimed": False
            }
            for quest_id in selected
        }

        self.data["last_counters"] = counters

        self.add_diary("新的一天开始啦！")

        self.commit(previous)

    def update_progress(self):
        current = self.counters()

        previous_counters = self.data[
            "last_counters"
        ]

        previous = deepcopy(self.life.data)

        changed = False

        for quest_id, quest in (
            self.data["quests"].items()
        ):
            if quest_id not in QUESTS:
                continue

            if quest.get("claimed"):
                continue

            old = previous_counters.get(
                quest_id,
                current[quest_id]
            )

            if quest_id == "checkin":
                increase = max(
                    0,
                    current[quest_id]
                    - quest["progress"]
                )

            else:
                increase = max(
                    0,
                    current[quest_id] - old
                )

            target = QUESTS[quest_id]["target"]

            progress = min(
                target,
                quest["progress"] + increase
            )

            if progress != quest["progress"]:
                quest["progress"] = progress
                changed = True

        if current != previous_counters:
            self.data["last_counters"] = current
            changed = True

        if changed:
            self.commit(previous)

    def claim_quest(self, quest_id):
        self.refresh_daily_quests()
        self.update_progress()

        quest = self.data["quests"].get(
            quest_id
        )

        if quest is None or quest_id not in QUESTS:
            return False, "任务不存在。"

        config = QUESTS[quest_id]

        if quest.get("claimed"):
            return False, "已经领取过奖励啦！"

        if quest["progress"] < config["target"]:
            return False, "任务还没有完成哦！"

        previous = deepcopy(self.life.data)

        quest["claimed"] = True

        self.life.data["coins"] += config["coins"]

        self.data["completed_quests"] += 1

        leveled_up = self.add_xp(config["xp"])

        self.add_diary(
            f"完成任务：{config['name']}"
        )

        if not self.commit(previous):
            return False, "存档失败，请稍后重试。"

        if leveled_up:
            self.say(
                f"升级啦！Lv. {self.level()}"
            )

        return True, (
            f"获得 {config['coins']} 金币"
            f"和 {config['xp']} XP！"
        )

    def start_travel(self, destination_id):
        if destination_id not in DESTINATIONS:
            return False, "旅行地点不存在。"

        if self.data["travel"] is not None:
            return False, "已经有旅行正在进行啦！"

        destination = DESTINATIONS[
            destination_id
        ]

        if self.level() < destination["level"]:
            return False, "成长等级还不够哦！"

        if self.life.data["coins"] < destination["cost"]:
            return False, "金币不够啦！"

        previous = deepcopy(self.life.data)

        self.life.data["coins"] -= (
            destination["cost"]
        )

        now = time.time()

        self.data["travel"] = {
            "destination": destination_id,
            "started_at": now,
            "return_at": (
                now + destination["duration"]
            )
        }

        self.add_diary(
            f"开始旅行：{destination['name']}"
        )

        if not self.commit(previous):
            return False, "存档失败。"

        self.say("出发去旅行啦！")

        return True, "旅行已经开始！"

    def travel_remaining(self):
        travel = self.data["travel"]

        if travel is None:
            return 0

        return max(
            0,
            int(travel["return_at"] - time.time())
        )

    def finish_travel(self):
        travel = self.data["travel"]

        if travel is None:
            return False

        if time.time() < travel["return_at"]:
            return False

        destination = DESTINATIONS.get(
            travel["destination"]
        )

        if destination is None:
            return False

        items = destination["items"]

        weights = [
            item[2]
            for item in items
        ]

        name, rarity, weight = random.choices(
            items,
            weights=weights,
            k=1
        )[0]

        previous = deepcopy(self.life.data)

        souvenirs = self.data["souvenirs"]

        if name not in souvenirs:
            souvenirs[name] = {
                "rarity": rarity,
                "quantity": 0
            }

        souvenirs[name]["quantity"] += 1

        self.data["travel"] = None

        self.add_xp(25)

        self.add_diary(
            f"旅行归来，带回了{name}！"
        )

        if not self.commit(previous):
            return False

        self.say(
            f"回来啦！带回了{name}！"
        )

        return True

    def get_season(self):
        month = datetime.now().month

        if month in (3, 4, 5):
            return "Spring"

        if month in (6, 7, 8):
            return "Summer"

        if month in (9, 10, 11):
            return "Autumn"

        return "Winter"

    def get_day_period(self):
        hour = datetime.now().hour

        if 6 <= hour < 12:
            return "Morning"

        if 12 <= hour < 18:
            return "Afternoon"

        if 18 <= hour < 22:
            return "Evening"

        return "Night"

    def check_calendar(self):
        today = date.today()

        today_text = today.isoformat()

        holiday = HOLIDAYS.get(
            (today.month, today.day)
        )

        season = self.get_season()

        season_key = f"{today.year}-{season}"

        previous = deepcopy(self.life.data)

        messages = []

        if (
            self.data["events"].get("season")
            != season_key
        ):
            self.data["events"]["season"] = (
                season_key
            )

            message = SEASON_MESSAGES[season]

            self.add_diary(message)

            messages.append(message)

        if holiday and (
            self.data["events"].get("holiday")
            != today_text
        ):
            self.data["events"]["holiday"] = (
                today_text
            )

            self.life.data["coins"] += 30

            self.add_xp(20)

            self.add_diary(holiday)

            messages.append(holiday)

        if messages and self.commit(previous):
            self.say(messages[-1])

    def random_event(self):
        now = time.monotonic()

        if now - self.last_event < EVENT_INTERVAL:
            return

        self.last_event = now

        if random.random() > 0.35:
            return

        previous = deepcopy(self.life.data)

        message = random.choice(RANDOM_EVENTS)

        self.add_diary(message)

        self.add_xp(5)

        if self.commit(previous):
            self.say(message)

    def unlocked_skills(self):
        level = self.level()

        return [
            skill_id
            for skill_id, skill in SKILLS.items()
            if level >= skill["level"]
        ]

    def use_skill(self, skill_id):
        if skill_id not in self.unlocked_skills():
            return False, "技能尚未解锁。"

        messages = {
            "explorer": "世界那么大，一起去看看！",
            "sweetheart": "最喜欢你啦，抱抱！",
            "adventurer": "今天也要勇敢冒险！",
            "collector": "每一份回忆都值得收藏！",
            "romantic": "今天比昨天更爱你！",
            "forever": "永远永远不分开！"
        }

        message = messages[skill_id]

        self.say(message)

        return True, message

    def snapshot(self):
        level, xp = get_level(
            self.data["xp"]
        )

        try:
            created = date.fromisoformat(
                self.data["created_at"]
            )

            days = max(
                1,
                (date.today() - created).days + 1
            )

        except (ValueError, TypeError):
            days = 1

        return {
            "level": level,
            "xp": xp,
            "required_xp": required_xp(level),
            "total_xp": self.data["xp"],
            "title": get_title(level),
            "days": days,
            "season": self.get_season(),
            "period": self.get_day_period(),
            "completed_quests": (
                self.data["completed_quests"]
            ),
            "skills": self.unlocked_skills()
        }

    def update(self):
        self.refresh_daily_quests()

        self.update_progress()

        self.finish_travel()

        self.check_calendar()

        self.random_event()

        self.changed.emit()

    def stop(self):
        self.timer.stop()

        self.refresh_daily_quests()

        self.update_progress()

        return self.life.save()