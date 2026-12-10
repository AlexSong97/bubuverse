from datetime import date

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QProgressBar,
    QComboBox,
    QScrollArea,
    QTabWidget,
    QSpinBox,
    QFrame
)

from src.food import (
    FOODS,
    FOOD_CATEGORIES,
    DAILY_REWARD,
    is_favorite_food
)


class CareWindow(QWidget):
    def __init__(self, life):
        super().__init__()

        self.life = life

        self.pet_widgets = {}
        self.food_widgets = {}

        self.setWindowTitle("一二布布 · 美食小屋")

        self.resize(640, 820)
        self.setMinimumSize(480, 560)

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
                margin-top: 16px;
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

            QComboBox QAbstractItemView {
                background-color: white;
                selection-background-color: #F5DCE4;
                selection-color: #795548;
            }

            QProgressBar {
                background-color: #F0E9E3;
                border: none;
                border-radius: 5px;
                min-height: 14px;
                text-align: center;
                font-size: 10px;
            }

            QScrollArea {
                border: none;
            }

            QTabWidget::pane {
                border: 1px solid #EBD9CC;
                border-radius: 8px;
                background-color: #FFF7EF;
            }

            QTabBar::tab {
                background-color: #F2E5DB;
                border-radius: 6px;
                padding: 10px 12px;
                margin-right: 3px;
            }

            QTabBar::tab:selected {
                background-color: #F5DCE4;
                font-weight: bold;
            }

            QTabBar::tab:hover {
                background-color: #F0D2D9;
            }

            QToolTip {
                background-color: #FFF7EF;
                color: #795548;
                border: 1px solid #EBD9CC;
                padding: 5px;
            }
        """)

        self.build_ui()

        self.life.changed.connect(self.refresh)

        self.refresh()

    def build_ui(self):
        outer = QVBoxLayout(self)

        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setSpacing(12)

        layout.addLayout(self.create_header())

        self.checkin_button = QPushButton(
            f"每日签到 +{DAILY_REWARD} 金币"
        )

        self.checkin_button.clicked.connect(
            self.checkin
        )

        layout.addWidget(self.checkin_button)

        pet_layout = QHBoxLayout()
        pet_layout.setSpacing(10)

        pet_layout.addWidget(
            self.create_pet_card(
                "bubu",
                "🐻 布布"
            )
        )

        pet_layout.addWidget(
            self.create_pet_card(
                "dudu",
                "🐼 一二"
            )
        )

        layout.addLayout(pet_layout)

        layout.addWidget(
            self.create_shop()
        )

        layout.addWidget(
            self.create_feeding_panel()
        )

        layout.addStretch()

        scroll.setWidget(content)

        outer.addWidget(scroll)

        self.message = QLabel(
            "今天也要把一二布布喂得饱饱的哦！"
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

        outer.addWidget(self.message)

    def create_header(self):
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("一二布布 · 美食小屋")

        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #795548;
        """)

        subtitle = QLabel(
            "臭臭熊与小仙女的幸福食堂 ♡"
        )

        subtitle.setStyleSheet("""
            color: #A58B82;
            font-size: 12px;
        """)

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        self.coin_label = QLabel("🪙 0")

        self.coin_label.setStyleSheet("""
            background-color: #FCE8BE;
            border-radius: 12px;
            padding: 12px;
            font-size: 16px;
            font-weight: bold;
        """)

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.coin_label)

        return header

    def create_pet_card(self, character, name):
        card = QGroupBox(name)

        layout = QVBoxLayout(card)
        layout.setSpacing(6)

        widgets = {}

        if character == "bubu":
            personality = QLabel(
                "臭臭熊 · 无辣不欢"
            )

            personality.setStyleSheet("""
                color: #A47551;
                font-size: 11px;
            """)

        else:
            personality = QLabel(
                "小仙女 · 精致漂亮饭"
            )

            personality.setStyleSheet("""
                color: #D18DA4;
                font-size: 11px;
            """)

        layout.addWidget(personality)

        attributes = [
            ("hunger", "饱腹度", "#E9B47B"),
            ("mood", "心情", "#ECA7B8"),
            ("energy", "体力", "#A0C8A0"),
            ("cleanliness", "清洁度", "#91C6DF"),
            ("affection", "好感度", "#BBA1D8")
        ]

        for key, label, color in attributes:
            layout.addWidget(QLabel(label))

            bar = QProgressBar()

            bar.setRange(0, 100)
            bar.setFormat("%v / 100")

            bar.setStyleSheet(f"""
                QProgressBar::chunk {{
                    background-color: {color};
                    border-radius: 5px;
                }}
            """)

            layout.addWidget(bar)

            widgets[key] = bar

        care_count = QLabel("照顾次数：0")

        care_count.setStyleSheet("""
            color: #A58B82;
            font-size: 11px;
        """)

        layout.addWidget(care_count)

        widgets["care_count"] = care_count

        bath_button = QPushButton("洗泡泡澡")

        bath_button.clicked.connect(
            lambda: self.bathe(character)
        )

        sleep_button = QPushButton("哄睡觉")

        sleep_button.clicked.connect(
            lambda: self.rest(character)
        )

        layout.addWidget(bath_button)
        layout.addWidget(sleep_button)

        self.pet_widgets[character] = widgets

        return card

    def create_shop(self):
        shop = QGroupBox("美食商店")

        layout = QVBoxLayout(shop)

        description = QLabel(
            "给臭臭熊买点重口味，"
            "给小仙女买点漂亮饭！"
        )

        description.setWordWrap(True)

        description.setStyleSheet("""
            color: #A58B82;
            font-weight: normal;
        """)

        layout.addWidget(description)

        quantity_layout = QHBoxLayout()

        quantity_layout.addWidget(
            QLabel("每次购买数量：")
        )

        self.quantity_selector = QSpinBox()

        self.quantity_selector.setRange(1, 20)
        self.quantity_selector.setValue(1)

        self.quantity_selector.valueChanged.connect(
            self.refresh_shop
        )

        quantity_layout.addWidget(
            self.quantity_selector
        )

        quantity_layout.addStretch()

        layout.addLayout(quantity_layout)

        self.shop_tabs = QTabWidget()

        self.shop_tabs.setMinimumHeight(310)

        tab_names = {
            "common": "日常零食",
            "bubu": "布布食堂",
            "dudu": "一二餐厅"
        }

        descriptions = {
            "common": "甜甜的小零食，分享快乐！",
            "bubu": "臭臭辣辣，越臭越香！",
            "dudu": "东北美食与小仙女漂亮饭！"
        }

        for category in FOOD_CATEGORIES:
            page = self.create_food_page(
                category,
                descriptions.get(category, "")
            )

            self.shop_tabs.addTab(
                page,
                tab_names.get(
                    category,
                    FOOD_CATEGORIES[category]
                )
            )

        layout.addWidget(self.shop_tabs)

        return shop

    def create_food_page(
        self,
        category,
        description
    ):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(6, 8, 6, 6)
        layout.setSpacing(6)

        title = QLabel(
            FOOD_CATEGORIES[category]
        )

        title.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
        """)

        subtitle = QLabel(description)

        subtitle.setWordWrap(True)

        subtitle.setStyleSheet("""
            color: #A58B82;
            font-size: 11px;
            font-weight: normal;
        """)

        layout.addWidget(title)
        layout.addWidget(subtitle)

        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setMinimumHeight(230)
        scroll.setMaximumHeight(320)

        content = QWidget()

        food_layout = QVBoxLayout(content)

        food_layout.setContentsMargins(0, 0, 4, 0)
        food_layout.setSpacing(6)

        for food_id, food in FOODS.items():
            if food["category"] != category:
                continue

            food_layout.addWidget(
                self.create_food_card(
                    food_id,
                    food
                )
            )

        food_layout.addStretch()

        scroll.setWidget(content)

        layout.addWidget(scroll)

        return page

    def create_food_card(self, food_id, food):
        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 10px;
            }

            QLabel {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(card)

        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        emoji = QLabel(food["emoji"])

        emoji.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        emoji.setFixedWidth(40)

        emoji.setStyleSheet("""
            font-size: 28px;
        """)

        layout.addWidget(emoji)

        info = QVBoxLayout()
        info.setSpacing(3)

        name = QLabel(food["name"])

        name.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
        """)

        info.addWidget(name)

        if is_favorite_food("bubu", food_id):
            favorite = QLabel("♡ 布布最爱")

            favorite.setStyleSheet("""
                color: #A47551;
                font-size: 11px;
            """)

            info.addWidget(favorite)

        if is_favorite_food("dudu", food_id):
            favorite = QLabel("♡ 一二最爱")

            favorite.setStyleSheet("""
                color: #D18DA4;
                font-size: 11px;
            """)

            info.addWidget(favorite)

        effects = QLabel(
            f"饱腹 +{food['hunger']}  "
            f"心情 +{food['mood']}  "
            f"体力 +{food['energy']}"
        )

        effects.setWordWrap(True)

        effects.setStyleSheet("""
            color: #A58B82;
            font-size: 11px;
            font-weight: normal;
        """)

        info.addWidget(effects)

        stock = QLabel("库存：0")

        stock.setStyleSheet("""
            color: #795548;
            font-size: 11px;
        """)

        info.addWidget(stock)

        layout.addLayout(info, 1)

        purchase = QVBoxLayout()

        price = QLabel(
            f"🪙 {food['price']}"
        )

        price.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        price.setStyleSheet("""
            font-weight: bold;
            color: #B18A42;
        """)

        buy = QPushButton("购买")

        buy.setMinimumWidth(70)

        buy.clicked.connect(
            lambda checked=False, f=food_id:
                self.buy_food(f)
        )

        purchase.addWidget(price)
        purchase.addWidget(buy)

        layout.addLayout(purchase)

        self.food_widgets[food_id] = {
            "stock": stock,
            "price": price,
            "buy": buy
        }

        return card

    def create_feeding_panel(self):
        feeding = QGroupBox("投喂宠物")

        layout = QVBoxLayout(feeding)

        description = QLabel(
            "选择背包中的食物，"
            "喂给你最喜欢的小熊！"
        )

        description.setWordWrap(True)

        description.setStyleSheet("""
            color: #A58B82;
            font-weight: normal;
        """)

        layout.addWidget(description)

        self.food_selector = QComboBox()

        self.food_selector.setMaxVisibleItems(12)

        for food_id, food in FOODS.items():
            self.food_selector.addItem(
                f"{food['emoji']} {food['name']}",
                food_id
            )

        layout.addWidget(self.food_selector)

        self.food_details = QLabel()

        self.food_details.setWordWrap(True)

        self.food_details.setStyleSheet("""
            background-color: #FFF1E7;
            border-radius: 8px;
            padding: 10px;
            font-size: 12px;
            font-weight: normal;
        """)

        layout.addWidget(self.food_details)

        buttons = QHBoxLayout()

        self.bubu_button = QPushButton(
            "🐻 喂布布"
        )

        self.dudu_button = QPushButton(
            "🐼 喂一二"
        )

        self.both_button = QPushButton(
            "♡ 一起吃饭"
        )

        self.bubu_button.setStyleSheet("""
            QPushButton {
                background-color: #EAD1BB;
            }

            QPushButton:hover {
                background-color: #DFC0A4;
            }

            QPushButton:disabled {
                background-color: #E9E3DF;
                color: #AAA19A;
            }
        """)

        self.bubu_button.clicked.connect(
            lambda: self.feed_pet("bubu")
        )

        self.dudu_button.clicked.connect(
            lambda: self.feed_pet("dudu")
        )

        self.both_button.clicked.connect(
            self.feed_both
        )

        buttons.addWidget(self.bubu_button)
        buttons.addWidget(self.dudu_button)
        buttons.addWidget(self.both_button)

        layout.addLayout(buttons)

        self.food_selector.currentIndexChanged.connect(
            self.refresh_feeding
        )

        return feeding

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
        quantity = self.quantity_selector.value()

        result = self.life.buy(
            food_id,
            quantity
        )

        if result[0]:
            index = self.food_selector.findData(
                food_id
            )

            if index >= 0:
                self.food_selector.setCurrentIndex(
                    index
                )

        self.show_result(result)

    def feed_pet(self, character):
        food_id = self.food_selector.currentData()

        if food_id is None:
            return

        self.show_result(
            self.life.feed(
                character,
                food_id
            )
        )

    def feed_both(self):
        food_id = self.food_selector.currentData()

        if food_id is None:
            return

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

    def refresh_shop(self, *_):
        data = self.life.data

        coins = data["coins"]

        quantity = self.quantity_selector.value()

        inventory = data["inventory"]

        for food_id, widgets in self.food_widgets.items():
            stock = inventory.get(food_id, 0)

            price = FOODS[food_id]["price"]

            total = price * quantity

            stock_text = f"库存：{stock}"

            if widgets["stock"].text() != stock_text:
                widgets["stock"].setText(stock_text)

            price_text = f"🪙 {total}"

            if widgets["price"].text() != price_text:
                widgets["price"].setText(price_text)

            widgets["buy"].setEnabled(
                coins >= total
            )

            widgets["buy"].setToolTip(
                f"购买 {quantity} 份，"
                f"共 {total} 金币"
            )

    def refresh_food_selector(self):
        inventory = self.life.data["inventory"]

        previous = self.food_selector.blockSignals(
            True
        )

        try:
            for index in range(
                self.food_selector.count()
            ):
                food_id = self.food_selector.itemData(
                    index
                )

                food = FOODS[food_id]

                quantity = inventory.get(
                    food_id,
                    0
                )

                text = (
                    f"{food['emoji']} "
                    f"{food['name']} "
                    f"（库存 {quantity}）"
                )

                if (
                    self.food_selector.itemText(index)
                    != text
                ):
                    self.food_selector.setItemText(
                        index,
                        text
                    )

        finally:
            self.food_selector.blockSignals(
                previous
            )

    def refresh_feeding(self, *_):
        food_id = self.food_selector.currentData()

        if food_id not in FOODS:
            self.food_details.setText(
                "请选择一种食物。"
            )

            self.bubu_button.setEnabled(False)
            self.dudu_button.setEnabled(False)
            self.both_button.setEnabled(False)

            return

        food = FOODS[food_id]

        stock = self.life.data["inventory"].get(
            food_id,
            0
        )

        bubu_favorite = is_favorite_food(
            "bubu",
            food_id
        )

        dudu_favorite = is_favorite_food(
            "dudu",
            food_id
        )

        bubu_bonus = 10 if bubu_favorite else 0
        dudu_bonus = 10 if dudu_favorite else 0

        bubu_mood = food["mood"] + bubu_bonus
        dudu_mood = food["mood"] + dudu_bonus

        bubu_text = (
            f"🐻 布布：心情 +{bubu_mood}"
        )

        dudu_text = (
            f"🐼 一二：心情 +{dudu_mood}"
        )

        if bubu_favorite:
            bubu_text += "（最爱奖励）"

        if dudu_favorite:
            dudu_text += "（最爱奖励）"

        details = (
            f"{food['emoji']} {food['name']}"
            f" · 库存 {stock}\n"
            f"饱腹 +{food['hunger']}  "
            f"体力 +{food['energy']}\n"
            f"{bubu_text}\n"
            f"{dudu_text}"
        )

        if self.food_details.text() != details:
            self.food_details.setText(details)

        bubu = self.life.get_pet("bubu")
        dudu = self.life.get_pet("dudu")

        bubu_available = self.life.can_care(bubu)
        dudu_available = self.life.can_care(dudu)

        self.bubu_button.setEnabled(
            stock >= 1 and bubu_available
        )

        self.dudu_button.setEnabled(
            stock >= 1 and dudu_available
        )

        self.both_button.setEnabled(
            stock >= 2
            and bubu_available
            and dudu_available
        )

    def refresh_pet_cards(self):
        data = self.life.data

        for character, widgets in self.pet_widgets.items():
            pet = self.life.get_pet(character)

            if pet is None:
                continue

            stats = pet.behavior.stats

            values = {
                "hunger": int(stats.hunger),
                "mood": int(stats.mood),
                "energy": int(stats.energy),
                "affection": int(stats.affection),
                "cleanliness": int(
                    data["cleanliness"][character]
                )
            }

            for key, value in values.items():
                if widgets[key].value() != value:
                    widgets[key].setValue(value)

            care_text = (
                f"照顾次数："
                f"{data['care_count'][character]}"
            )

            if widgets["care_count"].text() != care_text:
                widgets["care_count"].setText(
                    care_text
                )

    def refresh(self):
        if not self.isVisible():
            return

        data = self.life.data

        coin_text = f"🪙 {data['coins']}"

        if self.coin_label.text() != coin_text:
            self.coin_label.setText(coin_text)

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

        self.refresh_shop()

        self.refresh_food_selector()

        self.refresh_feeding()

        self.refresh_pet_cards()

    def showEvent(self, event):
        super().showEvent(event)

        self.refresh()