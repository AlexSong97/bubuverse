from datetime import date

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QProgressBar,
    QComboBox,
    QScrollArea,
    QSpinBox
)

from src.food import FOODS, DAILY_REWARD


class CareWindow(QWidget):
    def __init__(self, life):
        super().__init__()

        self.life = life

        self.pet_widgets = {}
        self.food_widgets = {}
        self.inventory_widgets = {}

        self.setWindowTitle(
            "一二布布 · 投喂中心"
        )

        self.resize(640, 820)
        self.setMinimumSize(480, 500)

        self.setStyleSheet("""
            QWidget {
                background-color: #FFF7EF;
                color: #795548;
                font-family: "Microsoft YaHei UI";
                font-size: 13px;
            }

            QGroupBox {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 12px;
                margin-top: 14px;
                padding: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QPushButton {
                background-color: #F5DCE4;
                border: none;
                border-radius: 8px;
                padding: 9px;
                color: #795548;
            }

            QPushButton:hover {
                background-color: #EEC6D3;
            }

            QPushButton:pressed {
                background-color: #E5AFBF;
            }

            QPushButton:disabled {
                background-color: #E9E3DF;
                color: #AAA19A;
            }

            QComboBox, QSpinBox {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 6px;
                padding: 8px;
            }

            QProgressBar {
                background-color: #F0E9E3;
                border: none;
                border-radius: 5px;
                min-height: 16px;
                text-align: center;
                font-size: 11px;
            }

            QScrollArea {
                border: none;
            }
        """)

        self.build_ui()

        self.life.changed.connect(
            self.refresh
        )

        self.refresh()

    def build_ui(self):
        outer = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("投喂中心 ♡")

        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
        """)

        self.coin_label = QLabel()

        self.coin_label.setStyleSheet("""
            background-color: #FCE8BE;
            border-radius: 12px;
            padding: 10px;
            font-weight: bold;
        """)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.coin_label)

        layout.addLayout(header)

        subtitle = QLabel(
            "今天也要让一二布布吃得饱饱的！"
        )

        layout.addWidget(subtitle)

        self.checkin_button = QPushButton(
            f"每日签到 +{DAILY_REWARD} 金币"
        )

        self.checkin_button.clicked.connect(
            self.checkin
        )

        layout.addWidget(
            self.checkin_button
        )

        pet_layout = QHBoxLayout()

        for character, name in (
            ("bubu", "🐻 布布"),
            ("dudu", "🐼 一二")
        ):
            pet_layout.addWidget(
                self.create_pet_card(
                    character,
                    name
                )
            )

        layout.addLayout(pet_layout)

        layout.addWidget(
            self.create_inventory()
        )

        layout.addWidget(
            self.create_feeding()
        )

        layout.addWidget(
            self.create_shop()
        )

        self.message = QLabel(
            "今天也要好好照顾一二布布哦！"
        )

        self.message.setWordWrap(True)

        self.message.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.message.setStyleSheet("""
            background-color: #FBE5EB;
            border-radius: 10px;
            padding: 12px;
        """)

        layout.addWidget(self.message)

        layout.addStretch()

        scroll.setWidget(content)

        outer.addWidget(scroll)

    def create_pet_card(self, character, name):
        card = QGroupBox(name)

        layout = QVBoxLayout(card)

        widgets = {}

        attributes = [
            ("hunger", "饱腹度", "#E9B47B"),
            ("mood", "心情", "#ECA7B8"),
            ("energy", "体力", "#A0C8A0"),
            ("cleanliness", "清洁度", "#91C6DF"),
            ("affection", "好感度", "#BBA1D8")
        ]

        for key, label, color in attributes:
            layout.addWidget(
                QLabel(label)
            )

            bar = QProgressBar()

            bar.setRange(0, 100)

            bar.setFormat("%v/100")

            bar.setStyleSheet(f"""
                QProgressBar::chunk {{
                    background-color: {color};
                    border-radius: 5px;
                }}
            """)

            layout.addWidget(bar)

            widgets[key] = bar

        care_count = QLabel("照顾次数：0")

        layout.addWidget(care_count)

        widgets["care_count"] = care_count

        bath_button = QPushButton(
            "洗泡泡澡"
        )

        bath_button.clicked.connect(
            lambda: self.bathe(character)
        )

        sleep_button = QPushButton(
            "哄睡觉"
        )

        sleep_button.clicked.connect(
            lambda: self.rest(character)
        )

        layout.addWidget(bath_button)
        layout.addWidget(sleep_button)

        self.pet_widgets[character] = widgets

        return card

    def create_inventory(self):
        group = QGroupBox("食物背包")

        layout = QVBoxLayout(group)

        self.inventory_total = QLabel()

        layout.addWidget(
            self.inventory_total
        )

        grid = QGridLayout()

        grid.setSpacing(8)

        for index, (food_id, food) in enumerate(
            FOODS.items()
        ):
            card = QWidget()

            card.setStyleSheet("""
                background-color: #FFF7EF;
                border-radius: 10px;
            """)

            card_layout = QVBoxLayout(card)

            emoji = QLabel(food["emoji"])

            emoji.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            emoji.setStyleSheet(
                "font-size: 32px;"
            )

            name = QLabel(food["name"])

            name.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            quantity = QLabel("× 0")

            quantity.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            quantity.setStyleSheet(
                "font-weight: bold;"
            )

            card_layout.addWidget(emoji)
            card_layout.addWidget(name)
            card_layout.addWidget(quantity)

            grid.addWidget(
                card,
                index // 3,
                index % 3
            )

            self.inventory_widgets[food_id] = {
                "quantity": quantity,
                "card": card
            }

        layout.addLayout(grid)

        return group

    def create_feeding(self):
        group = QGroupBox("投喂宠物")

        layout = QVBoxLayout(group)

        self.food_selector = QComboBox()

        for food_id, food in FOODS.items():
            self.food_selector.addItem(
                f"{food['emoji']} {food['name']}",
                food_id
            )

        layout.addWidget(
            self.food_selector
        )

        self.food_effect = QLabel()

        self.food_effect.setWordWrap(True)

        self.food_effect.setStyleSheet("""
            background-color: #FFF7EF;
            border-radius: 8px;
            padding: 8px;
        """)

        layout.addWidget(
            self.food_effect
        )

        buttons = QHBoxLayout()

        self.bubu_button = QPushButton(
            "喂布布"
        )

        self.dudu_button = QPushButton(
            "喂一二"
        )

        self.both_button = QPushButton(
            "一起吃饭"
        )

        self.bubu_button.clicked.connect(
            lambda: self.feed_pet("bubu")
        )

        self.dudu_button.clicked.connect(
            lambda: self.feed_pet("dudu")
        )

        self.both_button.clicked.connect(
            self.feed_both
        )

        buttons.addWidget(
            self.bubu_button
        )

        buttons.addWidget(
            self.dudu_button
        )

        buttons.addWidget(
            self.both_button
        )

        layout.addLayout(buttons)

        self.feeding_hint = QLabel()

        self.feeding_hint.setWordWrap(True)

        layout.addWidget(
            self.feeding_hint
        )

        self.food_selector.currentIndexChanged.connect(
            self.refresh_feeding
        )

        return group

    def create_shop(self):
        group = QGroupBox("美食商店")

        layout = QVBoxLayout(group)

        description = QLabel(
            "挑选喜欢的食物，放进一二布布的背包。"
        )

        description.setWordWrap(True)

        layout.addWidget(description)

        for food_id, food in FOODS.items():
            card = QWidget()

            card.setStyleSheet("""
                background-color: #FFF7EF;
                border-radius: 10px;
            """)

            row = QHBoxLayout(card)

            emoji = QLabel(food["emoji"])

            emoji.setStyleSheet(
                "font-size: 30px;"
            )

            row.addWidget(emoji)

            details = QVBoxLayout()

            name = QLabel(food["name"])

            name.setStyleSheet(
                "font-weight: bold;"
            )

            effect = QLabel(
                self.format_effect(food)
            )

            effect.setWordWrap(True)

            stock = QLabel("库存：0")

            price = QLabel(
                f"单价：{food['price']} 金币"
            )

            details.addWidget(name)
            details.addWidget(effect)
            details.addWidget(stock)
            details.addWidget(price)

            row.addLayout(details, 1)

            purchase = QVBoxLayout()

            quantity = QSpinBox()

            quantity.setRange(1, 99)

            quantity.setValue(1)

            quantity.setToolTip(
                "选择购买数量"
            )

            buy = QPushButton("购买")

            buy.clicked.connect(
                lambda checked=False, f=food_id:
                    self.buy_food(f)
            )

            quantity.valueChanged.connect(
                lambda value, f=food_id:
                    self.refresh_shop_item(f)
            )

            purchase.addWidget(quantity)
            purchase.addWidget(buy)

            row.addLayout(purchase)

            self.food_widgets[food_id] = {
                "stock": stock,
                "quantity": quantity,
                "buy": buy
            }

            layout.addWidget(card)

        return group

    def format_effect(self, food):
        effects = []

        attributes = (
            ("hunger", "饱腹度"),
            ("mood", "心情"),
            ("energy", "体力")
        )

        for key, name in attributes:
            value = food.get(key, 0)

            if value > 0:
                effects.append(
                    f"{name} +{value}"
                )

            elif value < 0:
                effects.append(
                    f"{name} {value}"
                )

        if not effects:
            return "无额外属性效果"

        return " · ".join(effects)

    def show_result(self, result):
        success, message = result

        self.message.setText(message)

        if success:
            color = "#E5F0DF"

        else:
            color = "#FBE5EB"

        self.message.setStyleSheet(f"""
            background-color: {color};
            border-radius: 10px;
            padding: 12px;
        """)

        self.refresh()

    def checkin(self):
        self.show_result(
            self.life.checkin()
        )

    def buy_food(self, food_id):
        quantity = self.food_widgets[
            food_id
        ]["quantity"].value()

        self.show_result(
            self.life.buy(
                food_id,
                quantity
            )
        )

    def feed_pet(self, character):
        food_id = (
            self.food_selector.currentData()
        )

        self.show_result(
            self.life.feed(
                character,
                food_id
            )
        )

    def feed_both(self):
        food_id = (
            self.food_selector.currentData()
        )

        self.show_result(
            self.life.feed_both(food_id)
        )

    def bathe(self, character):
        self.show_result(
            self.life.bathe(character)
        )

    def rest(self, character):
        self.show_result(
            self.life.rest(character)
        )

    def refresh_inventory(self, data):
        inventory = data["inventory"]

        total = sum(
            inventory.get(food_id, 0)
            for food_id in FOODS
        )

        self.inventory_total.setText(
            f"当前共有 {total} 份食物"
        )

        for food_id, widgets in (
            self.inventory_widgets.items()
        ):
            quantity = inventory.get(
                food_id,
                0
            )

            widgets["quantity"].setText(
                f"× {quantity}"
            )

            if quantity > 0:
                color = "#795548"

            else:
                color = "#AAA19A"

            widgets["quantity"].setStyleSheet(
                f"color: {color};"
                "font-weight: bold;"
            )

    def refresh_feeding(self, index=None):
        food_id = (
            self.food_selector.currentData()
        )

        if food_id not in FOODS:
            self.bubu_button.setEnabled(False)
            self.dudu_button.setEnabled(False)
            self.both_button.setEnabled(False)
            return

        food = FOODS[food_id]

        quantity = self.life.data[
            "inventory"
        ].get(food_id, 0)

        self.food_effect.setText(
            self.format_effect(food)
        )

        bubu = self.life.get_pet("bubu")
        dudu = self.life.get_pet("dudu")

        bubu_available = self.life.can_care(
            bubu
        )

        dudu_available = self.life.can_care(
            dudu
        )

        self.bubu_button.setEnabled(
            quantity >= 1
            and bubu_available
        )

        self.dudu_button.setEnabled(
            quantity >= 1
            and dudu_available
        )

        self.both_button.setEnabled(
            quantity >= 2
            and bubu_available
            and dudu_available
        )

        if quantity == 0:
            message = (
                "这种食物已经吃完啦，"
                "快去美食商店补充吧！"
            )

        elif quantity == 1:
            message = (
                "剩余1份食物，"
                "只能投喂其中一只宠物。"
            )

        elif not (
            bubu_available
            and dudu_available
        ):
            message = (
                "宠物现在可能不方便吃饭，"
                "请稍等一下。"
            )

        else:
            message = (
                f"剩余 {quantity} 份食物，"
                "可以一起吃饭哦！"
            )

        self.feeding_hint.setText(message)

    def refresh_shop_item(self, food_id):
        widgets = self.food_widgets.get(
            food_id
        )

        if widgets is None:
            return

        food = FOODS[food_id]

        quantity = widgets[
            "quantity"
        ].value()

        cost = food["price"] * quantity

        coins = self.life.data["coins"]

        widgets["buy"].setText(
            f"购买 · {cost} 金币"
        )

        widgets["buy"].setEnabled(
            coins >= cost
        )

        stock = self.life.data[
            "inventory"
        ].get(food_id, 0)

        widgets["stock"].setText(
            f"库存：{stock} 份"
        )

    def refresh(self):
        data = self.life.snapshot()

        self.coin_label.setText(
            f"🪙 {data['coins']} 金币"
        )

        checked_in = (
            data["last_checkin"]
            == date.today().isoformat()
        )

        self.checkin_button.setEnabled(
            not checked_in
        )

        if checked_in:
            self.checkin_button.setText(
                "今日签到已完成 ♡"
            )

        else:
            self.checkin_button.setText(
                f"每日签到 +{DAILY_REWARD} 金币"
            )

        self.refresh_inventory(data)

        for food_id in self.food_widgets:
            self.refresh_shop_item(food_id)

        self.food_selector.blockSignals(True)

        try:
            for index in range(
                self.food_selector.count()
            ):
                food_id = (
                    self.food_selector.itemData(
                        index
                    )
                )

                food = FOODS[food_id]

                quantity = data[
                    "inventory"
                ].get(food_id, 0)

                self.food_selector.setItemText(
                    index,
                    f"{food['emoji']} "
                    f"{food['name']} "
                    f"· 剩余{quantity}份"
                )

        finally:
            self.food_selector.blockSignals(
                False
            )

        self.refresh_feeding()

        for character, widgets in (
            self.pet_widgets.items()
        ):
            pet = self.life.get_pet(character)

            if pet is None:
                continue

            stats = pet.behavior.stats

            widgets["hunger"].setValue(
                int(stats.hunger)
            )

            widgets["mood"].setValue(
                int(stats.mood)
            )

            widgets["energy"].setValue(
                int(stats.energy)
            )

            widgets["affection"].setValue(
                int(stats.affection)
            )

            widgets["cleanliness"].setValue(
                int(
                    data["cleanliness"][character]
                )
            )

            widgets["care_count"].setText(
                f"照顾次数："
                f"{data['care_count'][character]}"
            )