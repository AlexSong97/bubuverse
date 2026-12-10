import random
import time

from copy import deepcopy
from datetime import date

from PySide6.QtCore import QObject, QTimer, Signal

from src.food import (
    FOODS,
    STARTING_COINS,
    DAILY_REWARD,
    STARTING_INVENTORY,
    is_favorite_food,
    get_food_dialogue
)

from src.storage import Storage


class LifeEngine(QObject):
    changed = Signal()

    def __init__(self, pets, interaction):
        super().__init__()

        self.pets = pets
        self.interaction = interaction
        self.storage = Storage()

        self.default_data = {
            "coins": STARTING_COINS,
            "inventory": deepcopy(STARTING_INVENTORY),
            "last_checkin": "",
            "cleanliness": {
                "bubu": 100.0,
                "dudu": 100.0
            },
            "care_count": {
                "bubu": 0,
                "dudu": 0
            }
        }

        self.data = self.storage.load(
            self.default_data
        )

        self.validate_data()

        self.last_time = time.monotonic()
        self.last_save = self.last_time

        self.last_clean_warning = {}

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(1000)

    def validate_data(self):
        coins = self.data.get(
            "coins",
            STARTING_COINS
        )

        if type(coins) is not int or coins < 0:
            coins = STARTING_COINS

        self.data["coins"] = coins

        inventory = self.data.get("inventory", {})

        if not isinstance(inventory, dict):
            inventory = {}

        clean_inventory = {}

        for food_id in FOODS:
            quantity = inventory.get(
                food_id,
                STARTING_INVENTORY.get(food_id, 0)
            )

            if type(quantity) is not int or quantity < 0:
                quantity = 0

            clean_inventory[food_id] = quantity

        self.data["inventory"] = clean_inventory

        for field in ("cleanliness", "care_count"):
            values = self.data.get(field, {})

            if not isinstance(values, dict):
                values = {}

            cleaned = {}

            for character in ("bubu", "dudu"):
                default = self.default_data[field][character]

                value = values.get(
                    character,
                    default
                )

                if type(value) not in (int, float):
                    value = default

                if field == "cleanliness":
                    value = max(0, min(100, value))
                else:
                    value = max(0, int(value))

                cleaned[character] = value

            self.data[field] = cleaned

        if not isinstance(
            self.data.get("last_checkin"),
            str
        ):
            self.data["last_checkin"] = ""

    def get_pet(self, character):
        for pet in self.pets:
            if pet.character == character:
                return pet

        return None

    def save(self):
        return self.storage.save(self.data)

    def commit(self, previous):
        if not self.save():
            self.data = previous
            return False

        self.changed.emit()

        return True

    def checkin(self):
        today = date.today().isoformat()

        if self.data["last_checkin"] == today:
            return False, "今天已经领取过啦！"

        previous = deepcopy(self.data)

        self.data["coins"] += DAILY_REWARD
        self.data["last_checkin"] = today

        if not self.commit(previous):
            return False, "存档失败，请稍后重试。"

        return True, f"签到成功！获得 {DAILY_REWARD} 金币。"

    def buy(self, food_id, quantity=1):
        if food_id not in FOODS:
            return False, "没有这种食物。"

        if type(quantity) is not int or quantity <= 0:
            return False, "购买数量无效。"

        food = FOODS[food_id]

        cost = food["price"] * quantity

        if self.data["coins"] < cost:
            return False, "金币不够啦！"

        previous = deepcopy(self.data)

        self.data["coins"] -= cost
        self.data["inventory"][food_id] += quantity

        if not self.commit(previous):
            return False, "存档失败，购买已取消。"

        return True, f"成功购买 {quantity} 份{food['name']}！"

    def can_care(self, pet):
        return (
            pet is not None
            and pet.isVisible()
            and not pet.physics.dragging
            and pet.physics.state != "fall"
        )

    def feed(self, character, food_id):
        if food_id not in FOODS:
            return False, "没有这种食物。"

        pet = self.get_pet(character)

        if not self.can_care(pet):
            return False, "宠物现在不方便吃东西。"

        if self.data["inventory"][food_id] <= 0:
            return False, "这种食物已经吃完啦！"

        previous = deepcopy(self.data)

        self.data["inventory"][food_id] -= 1
        self.data["care_count"][character] += 1

        if not self.commit(previous):
            return False, "存档失败，投喂已取消。"

        self.interaction.finish_interaction()

        self.apply_food(pet, food_id)

        self.changed.emit()

        return True, "投喂成功！"

    def feed_both(self, food_id):
        if food_id not in FOODS:
            return False, "没有这种食物。"

        if self.data["inventory"][food_id] < 2:
            return False, "一起吃饭需要两份食物哦！"

        if not all(
            self.can_care(pet)
            for pet in self.pets
        ):
            return False, "等两只宠物都有空再一起吃吧！"

        previous = deepcopy(self.data)

        self.data["inventory"][food_id] -= 2

        for pet in self.pets:
            self.data["care_count"][pet.character] += 1

        if not self.commit(previous):
            return False, "存档失败，投喂已取消。"

        self.interaction.finish_interaction()

        for pet in self.pets:
            self.apply_food(pet, food_id)

        self.changed.emit()

        return True, "一二布布一起吃饭啦！"

    def apply_food(self, pet, food_id):
        food = FOODS[food_id]

        stats = pet.behavior.stats

        favorite = is_favorite_food(
            pet.character,
            food_id
        )

        bonus = 10 if favorite else 0

        stats.hunger = stats.clamp(
            stats.hunger + food["hunger"]
        )

        stats.mood = stats.clamp(
            stats.mood + food["mood"] + bonus
        )

        stats.energy = stats.clamp(
            stats.energy + food["energy"]
        )

        stats.affection = stats.clamp(
            stats.affection + 2
        )

        pet.behavior.start_action("eat", 3)

        message = get_food_dialogue(
            pet.character,
            food_id
        )

        pet.say(message)

    def bathe(self, character):
        pet = self.get_pet(character)

        if not self.can_care(pet):
            return False, "宠物现在不方便洗澡。"

        if self.data["cleanliness"][character] >= 100:
            return False, "已经干干净净啦！"

        previous = deepcopy(self.data)

        self.data["cleanliness"][character] = 100
        self.data["care_count"][character] += 1

        if not self.commit(previous):
            return False, "存档失败，请稍后重试。"

        self.interaction.finish_interaction()

        stats = pet.behavior.stats

        stats.mood = stats.clamp(
            stats.mood + 10
        )

        stats.affection = stats.clamp(
            stats.affection + 3
        )

        pet.behavior.start_action("bath", 4)

        if character == "bubu":
            messages = [
                "臭臭熊终于洗白白啦！",
                "俺现在可以亲一二了吗？",
                "今天暂时不是臭臭熊啦！",
                "洗完澡还想吃螺蛳粉！"
            ]
        else:
            messages = [
                "香喷喷的小仙女回来啦！",
                "洗完澡要涂香香！",
                "今天也是精致的一二！",
                "布布不许把我弄臭哦！"
            ]

        pet.say(random.choice(messages))

        self.changed.emit()

        return True, "洗澡完成！"

    def rest(self, character):
        pet = self.get_pet(character)

        if not self.can_care(pet):
            return False, "宠物现在不方便休息。"

        self.interaction.finish_interaction()

        pet.behavior.sleep()

        return True, "晚安，做个好梦！"

    def update(self):
        now = time.monotonic()

        dt = min(
            now - self.last_time,
            2
        )

        self.last_time = now

        for pet in self.pets:
            if not pet.isVisible():
                continue

            if not pet.behavior.timer.isActive():
                continue

            character = pet.character

            cleanliness = self.data["cleanliness"][character]

            if pet.behavior.state == "sleep":
                rate = 0.01
            else:
                rate = 0.025

            cleanliness = max(
                0,
                cleanliness - rate * dt
            )

            self.data["cleanliness"][character] = cleanliness

            if cleanliness < 30:
                last = self.last_clean_warning.get(
                    character,
                    0
                )

                if (
                    now - last >= 120
                    and pet.behavior.state == "normal"
                    and not pet.physics.dragging
                    and pet.physics.state != "fall"
                ):
                    if character == "bubu":
                        pet.say(
                            "俺好像又变成臭臭熊啦！"
                        )
                    else:
                        pet.say(
                            "小仙女需要洗个香香澡！"
                        )

                    self.last_clean_warning[character] = now

        if now - self.last_save >= 30:
            self.save()

            self.last_save = now

        self.changed.emit()

    def snapshot(self):
        return deepcopy(self.data)

    def stop(self):
        self.timer.stop()

        return self.save()