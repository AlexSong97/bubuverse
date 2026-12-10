import math
import time

from copy import deepcopy

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QApplication

from src.furniture import FurnitureWidget

from src.furniture_config import (
    FURNITURE,
    ORIGINAL_FURNITURE_IDS,
    get_furniture_by_category
)


SEED_PRICE = 10
GROW_TIME = 1800
WATER_BOOST = 300
WATER_COOLDOWN = 300
HARVEST_AMOUNT = 5
HARVEST_COINS = 15


COLLECTIONS = {
    "first_home": {
        "name": "温暖的小家",
        "emoji": "🏠",
        "description": "购买第一件家具"
    },
    "sweet_couple": {
        "name": "甜蜜情侣",
        "emoji": "💗",
        "description": "情侣亲密度达到30"
    },
    "loving_owner": {
        "name": "最温柔的主人",
        "emoji": "🎀",
        "description": "累计照顾宠物20次"
    },
    "gardener": {
        "name": "草莓园丁",
        "emoji": "🍓",
        "description": "成功收获一次草莓"
    },
    "dream_home": {
        "name": "梦想中的家",
        "emoji": "🛋️",
        "description": "拥有全部六件基础家具"
    },
    "soulmates": {
        "name": "永远在一起",
        "emoji": "💌",
        "description": "情侣亲密度达到90"
    },
    "bubu_home": {
        "name": "臭臭熊的快乐老家",
        "emoji": "🧦",
        "description": "拥有全部八件布布家具"
    },
    "dudu_home": {
        "name": "小仙女的梦幻城堡",
        "emoji": "👑",
        "description": "拥有全部八件一二家具"
    },
    "couple_home": {
        "name": "永远幸福的小家",
        "emoji": "💕",
        "description": "拥有全部六件特色情侣家具"
    }
}


class HomeEngine(QObject):
    changed = Signal()

    def __init__(self, life, environment):
        super().__init__()

        self.life = life
        self.environment = environment

        self.widgets = {}

        self.initialize_data()

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update
        )

        self.timer.start(1000)

        self.restore_furniture()

    def initialize_data(self):
        home = self.life.data.get("home", {})

        if not isinstance(home, dict):
            home = {}

        furniture = home.get("furniture", {})

        if not isinstance(furniture, dict):
            furniture = {}

        cleaned = {}

        for furniture_id, item in furniture.items():
            if furniture_id not in FURNITURE:
                continue

            if not isinstance(item, dict):
                continue

            x = item.get("x", 100)
            y = item.get("y", 100)

            if type(x) is not int:
                x = 100

            if type(y) is not int:
                y = 100

            cleaned[furniture_id] = {
                "placed": item.get("placed") is True,
                "x": max(-100000, min(100000, x)),
                "y": max(-100000, min(100000, y))
            }

        garden = home.get("garden", {})

        if not isinstance(garden, dict):
            garden = {}

        planted_at = self.valid_number(
            garden.get("planted_at", 0)
        )

        last_watered = self.valid_number(
            garden.get("last_watered", 0)
        )

        bonus = self.valid_number(
            garden.get("bonus", 0)
        )

        harvests = garden.get("harvests", 0)

        if type(harvests) is not int or harvests < 0:
            harvests = 0

        collections = home.get("collections", [])

        if not isinstance(collections, list):
            collections = []

        collections = [
            item for item in COLLECTIONS
            if item in collections
        ]

        self.life.data["home"] = {
            **home,
            "furniture": cleaned,
            "garden": {
                **garden,
                "planted_at": planted_at,
                "last_watered": last_watered,
                "bonus": min(GROW_TIME, bonus),
                "harvests": harvests
            },
            "collections": collections
        }

    def valid_number(self, value):
        if type(value) not in (int, float):
            return 0

        if not math.isfinite(value):
            return 0

        return max(0, value)

    @property
    def data(self):
        return self.life.data["home"]

    def commit(self, previous):
        if not self.life.commit(previous):
            return False

        self.changed.emit()

        return True

    def owns_furniture(self, furniture_id):
        return furniture_id in self.data["furniture"]

    def is_placed(self, furniture_id):
        item = self.data["furniture"].get(
            furniture_id
        )

        return (
            item is not None
            and item["placed"]
        )

    def owned_count(self, category=None):
        owned = self.data["furniture"]

        if category is None:
            return len(owned)

        return sum(
            1
            for furniture_id in owned
            if FURNITURE[furniture_id]["category"]
            == category
        )

    def placed_count(self):
        return sum(
            1
            for item in self.data["furniture"].values()
            if item["placed"]
        )

    def owns_category(self, category):
        items = get_furniture_by_category(
            category
        )

        if not items:
            return False

        return all(
            self.owns_furniture(furniture_id)
            for furniture_id in items
        )

    def default_position(self, furniture_id):
        item = FURNITURE[furniture_id]

        screen = QApplication.primaryScreen()

        if screen is None:
            return 100, 100

        area = screen.availableGeometry()

        count = len(
            self.data["furniture"]
        )

        available_width = max(
            1,
            area.width() - item["width"] - 40
        )

        offset = (
            count * 65
        ) % available_width

        x = area.left() + 20 + offset

        y = (
            area.bottom()
            - item["height"]
            - 20
        )

        x = max(
            area.left(),
            min(
                x,
                area.right() - item["width"] + 1
            )
        )

        y = max(
            area.top(),
            min(
                y,
                area.bottom() - item["height"] + 1
            )
        )

        return x, y

    def buy_furniture(self, furniture_id):
        if furniture_id not in FURNITURE:
            return False, "没有这种家具。"

        if self.owns_furniture(furniture_id):
            return False, "已经拥有这件家具啦！"

        item = FURNITURE[furniture_id]

        if self.life.data["coins"] < item["price"]:
            return False, "金币不够啦！"

        previous = deepcopy(self.life.data)

        x, y = self.default_position(
            furniture_id
        )

        self.life.data["coins"] -= item["price"]

        self.data["furniture"][furniture_id] = {
            "placed": False,
            "x": x,
            "y": y
        }

        if not self.commit(previous):
            return False, "存档失败，购买已取消。"

        self.check_collections()

        return True, f"成功购买{item['name']}！"

    def create_widget(self, furniture_id):
        if furniture_id in self.widgets:
            return self.widgets[furniture_id]

        widget = FurnitureWidget(
            furniture_id
        )

        widget.position_changed.connect(
            self.save_position
        )

        widget.hide_requested.connect(
            self.hide_furniture
        )

        self.widgets[furniture_id] = widget

        return widget

    def place_furniture(self, furniture_id):
        if not self.owns_furniture(furniture_id):
            return False, "请先购买这件家具。"

        if self.is_placed(furniture_id):
            self.show_furniture(furniture_id)

            return True, "这件家具已经摆放啦！"

        previous = deepcopy(self.life.data)

        self.data["furniture"][furniture_id]["placed"] = True

        if not self.commit(previous):
            return False, "无法保存家具位置。"

        self.show_furniture(furniture_id)

        if self.environment.fullscreen_hidden:
            return True, "家具将在退出全屏后显示。"

        return True, "家具已经摆放到桌面啦！"

    def show_furniture(self, furniture_id):
        if self.environment.fullscreen_hidden:
            return

        if not self.is_placed(furniture_id):
            return

        item = self.data["furniture"][furniture_id]

        widget = self.create_widget(
            furniture_id
        )

        widget.move(
            item["x"],
            item["y"]
        )

        widget.clamp_position()

        widget.show()

        for pet in self.life.pets:
            if pet.isVisible():
                pet.raise_()

    def hide_furniture(self, furniture_id):
        if not self.owns_furniture(furniture_id):
            return False, "尚未拥有这件家具。"

        if not self.is_placed(furniture_id):
            return True, "这件家具已经收起来啦！"

        previous = deepcopy(self.life.data)

        self.data["furniture"][furniture_id]["placed"] = False

        if not self.commit(previous):
            return False, "无法保存家具状态。"

        widget = self.widgets.pop(
            furniture_id,
            None
        )

        if widget is not None:
            widget.hide()
            widget.close()
            widget.deleteLater()

        return True, "家具已经收起来啦！"

    def save_position(self, furniture_id, x, y):
        if not self.owns_furniture(furniture_id):
            return

        if not self.is_placed(furniture_id):
            return

        item = self.data["furniture"][furniture_id]

        if item["x"] == x and item["y"] == y:
            return

        previous = deepcopy(self.life.data)

        item["x"] = x
        item["y"] = y

        if not self.commit(previous):
            old = self.data["furniture"][furniture_id]

            widget = self.widgets.get(
                furniture_id
            )

            if widget is not None:
                widget.move(
                    old["x"],
                    old["y"]
                )

    def restore_furniture(self):
        for furniture_id, item in self.data["furniture"].items():
            if item["placed"]:
                self.show_furniture(
                    furniture_id
                )

    def visible_furniture(self):
        return {
            furniture_id: widget
            for furniture_id, widget in self.widgets.items()
            if (
                self.is_placed(furniture_id)
                and widget.isVisible()
            )
        }

    def plant_seed(self):
        garden = self.data["garden"]

        if garden["planted_at"] > 0:
            return False, "已经有草莓在成长啦！"

        if self.life.data["coins"] < SEED_PRICE:
            return False, "金币不够啦！"

        previous = deepcopy(self.life.data)

        self.life.data["coins"] -= SEED_PRICE

        garden["planted_at"] = time.time()
        garden["last_watered"] = 0
        garden["bonus"] = 0

        if not self.commit(previous):
            return False, "存档失败，播种已取消。"

        return True, "草莓种子已经种下啦！"

    def growth_progress(self):
        garden = self.data["garden"]

        if garden["planted_at"] <= 0:
            return 0

        elapsed = max(
            0,
            time.time() - garden["planted_at"]
        )

        progress = (
            elapsed + garden["bonus"]
        ) / GROW_TIME

        return min(1, progress)

    def water_remaining(self):
        last = self.data["garden"]["last_watered"]

        if last <= 0:
            return 0

        elapsed = max(
            0,
            time.time() - last
        )

        return max(
            0,
            math.ceil(WATER_COOLDOWN - elapsed)
        )

    def water(self):
        garden = self.data["garden"]

        if garden["planted_at"] <= 0:
            return False, "请先种下草莓种子。"

        if self.growth_progress() >= 1:
            return False, "草莓已经成熟，可以收获啦！"

        remaining = self.water_remaining()

        if remaining > 0:
            return False, f"请再等待{remaining}秒。"

        previous = deepcopy(self.life.data)

        garden["bonus"] = min(
            GROW_TIME,
            garden["bonus"] + WATER_BOOST
        )

        garden["last_watered"] = time.time()

        if not self.commit(previous):
            return False, "存档失败，请稍后重试。"

        return True, "浇水成功！成长加速5分钟。"

    def harvest(self):
        if self.growth_progress() < 1:
            return False, "草莓还没有成熟哦！"

        previous = deepcopy(self.life.data)

        self.life.data["inventory"]["strawberry"] += (
            HARVEST_AMOUNT
        )

        self.life.data["coins"] += HARVEST_COINS

        garden = self.data["garden"]

        garden["planted_at"] = 0
        garden["last_watered"] = 0
        garden["bonus"] = 0
        garden["harvests"] += 1

        if not self.commit(previous):
            return False, "存档失败，收获已取消。"

        self.check_collections()

        return True, (
            f"收获{HARVEST_AMOUNT}颗草莓，"
            f"获得{HARVEST_COINS}金币！"
        )

    def check_collections(self):
        furniture_count = len(
            self.data["furniture"]
        )

        care_count = sum(
            self.life.data["care_count"].values()
        )

        affection = self.life.interaction.affection

        harvests = self.data["garden"]["harvests"]

        conditions = {
            "first_home": furniture_count >= 1,

            "sweet_couple": affection >= 30,

            "loving_owner": care_count >= 20,

            "gardener": harvests >= 1,

            "dream_home": all(
                self.owns_furniture(furniture_id)
                for furniture_id in ORIGINAL_FURNITURE_IDS
            ),

            "soulmates": affection >= 90,

            "bubu_home": self.owns_category("bubu"),

            "dudu_home": self.owns_category("dudu"),

            "couple_home": self.owns_category("couple")
        }

        unlocked = self.data["collections"]

        new_items = [
            item
            for item, condition in conditions.items()
            if condition and item not in unlocked
        ]

        if not new_items:
            return

        previous = deepcopy(self.life.data)

        unlocked.extend(new_items)

        if not self.commit(previous):
            return

        for pet in self.life.pets:
            if (
                pet.isVisible()
                and pet.behavior.state == "normal"
                and not pet.physics.dragging
            ):
                name = COLLECTIONS[new_items[0]]["name"]

                pet.say(
                    f"解锁新收藏：{name}！"
                )

                break

    def available_beds(self):
        beds = []

        for furniture_id in (
            "heart_bed",
            "bed"
        ):
            if not self.is_placed(furniture_id):
                continue

            widget = self.widgets.get(
                furniture_id
            )

            if (
                widget is not None
                and widget.isVisible()
            ):
                beds.append(widget)

        return beds

    def sleep_in_bed(self):
        if self.environment.fullscreen_hidden:
            return False, "退出全屏后再一起睡觉吧！"

        beds = self.available_beds()

        if not beds:
            return False, (
                "请先购买并摆放情侣小床"
                "或爱心双人床。"
            )

        if len(self.life.pets) != 2:
            return False, "需要一二布布一起睡觉哦！"

        if not all(
            self.life.can_care(pet)
            and pet.behavior.timer.isActive()
            for pet in self.life.pets
        ):
            return False, "等一二布布都有空再睡觉吧！"

        total_width = sum(
            pet.width()
            for pet in self.life.pets
        )

        bed = next(
            (
                widget
                for widget in beds
                if widget.width() >= total_width
            ),
            None
        )

        if bed is None:
            return False, "宠物太大啦，请先缩小宠物尺寸。"

        screen = QApplication.screenAt(
            bed.frameGeometry().center()
        )

        if screen is None:
            screen = QApplication.primaryScreen()

        if screen is None:
            return False, "无法获取桌面位置。"

        area = screen.availableGeometry()

        if total_width > area.width():
            return False, "桌面空间不足。"

        self.life.interaction.finish_interaction()

        x = bed.x() + (
            bed.width() - total_width
        ) // 2

        x = max(
            area.left(),
            min(
                x,
                area.right() - total_width + 1
            )
        )

        for pet in self.life.pets:
            y = max(
                area.top(),
                bed.y() + bed.height() - pet.height()
            )

            y = max(
                area.top(),
                min(
                    y,
                    area.bottom() - pet.height() + 1
                )
            )

            pet.move(x, y)

            pet.physics.sync_position()

            pet.behavior.sleep()

            pet.raise_()

            if pet.character == "bubu":
                pet.say(
                    "老婆晚安，俺要抱着老婆睡觉！"
                )
            else:
                pet.say(
                    "晚安布布，不许偷偷抢被子哦！"
                )

            x += pet.width()

        return True, "一二布布一起睡觉啦！"

    def update(self):
        hidden = self.environment.fullscreen_hidden

        for furniture_id, item in self.data["furniture"].items():
            widget = self.widgets.get(
                furniture_id
            )

            if not item["placed"]:
                if widget is not None:
                    self.widgets.pop(
                        furniture_id,
                        None
                    )

                    widget.hide()
                    widget.close()
                    widget.deleteLater()

                continue

            if hidden:
                if (
                    widget is not None
                    and widget.isVisible()
                ):
                    widget.hide()

                continue

            if (
                widget is None
                or not widget.isVisible()
            ):
                self.show_furniture(
                    furniture_id
                )

        self.check_collections()

        self.changed.emit()

    def snapshot(self):
        return deepcopy(self.data)

    def stop(self):
        self.timer.stop()

        for widget in list(self.widgets.values()):
            widget.close()
            widget.deleteLater()

        self.widgets.clear()