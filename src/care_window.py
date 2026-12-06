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
    QScrollArea
)

from src.food import FOODS


class CareWindow(QWidget):
    def __init__(self, life):
        super().__init__()

        self.life = life

        self.pet_widgets = {}
        self.food_widgets = {}

        self.setWindowTitle(
            "Bubuverse - 一二布布的小世界"
        )

        self.resize(560, 760)

        self.setMinimumSize(460, 500)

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

            QComboBox {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 6px;
                padding: 8px;
            }

            QProgressBar {
                background-color: #F0E9E3;
                border: none;
                border-radius: 5px;
                min-height: 12px;
                text-align: center;
                font-size: 10px;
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

        title = QLabel("Bubuverse ♡")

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

        subtitle = QLabel("一二布布的小世界")

        layout.addWidget(subtitle)

        self.checkin_button = QPushButton(
            "每日签到 +100 金币"
        )

        self.checkin_button.clicked.connect(
            self.checkin
        )

        layout.addWidget(self.checkin_button)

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

        shop = QGroupBox("美食商店")

        shop_layout = QGridLayout(shop)

        shop_layout.addWidget(
            QLabel("食物"),
            0, 0
        )

        shop_layout.addWidget(
            QLabel("库存"),
            0, 1
        )

        shop_layout.addWidget(
            QLabel("价格"),
            0, 2
        )

        for row, (food_id, food) in enumerate(
            FOODS.items(),
            start=1
        ):
            name = QLabel(
                f"{food['emoji']} {food['name']}"
            )

            stock = QLabel("0")

            price = QLabel(
                str(food["price"])
            )

            buy = QPushButton("购买")

            buy.clicked.connect(
                lambda checked=False, f=food_id:
                    self.buy_food(f)
            )

            shop_layout.addWidget(name, row, 0)
            shop_layout.addWidget(stock, row, 1)
            shop_layout.addWidget(price, row, 2)
            shop_layout.addWidget(buy, row, 3)

            self.food_widgets[food_id] = {
                "stock": stock,
                "buy": buy
            }

        layout.addWidget(shop)

        feeding = QGroupBox("投喂宠物")

        feeding_layout = QVBoxLayout(feeding)

        self.food_selector = QComboBox()

        for food_id, food in FOODS.items():
            self.food_selector.addItem(
                f"{food['emoji']} {food['name']}",
                food_id
            )

        feeding_layout.addWidget(
            self.food_selector
        )

        buttons = QHBoxLayout()

        bubu_button = QPushButton("喂布布")
        dudu_button = QPushButton("喂一二")
        both_button = QPushButton("一起吃饭")

        bubu_button.clicked.connect(
            lambda: self.feed_pet("bubu")
        )

        dudu_button.clicked.connect(
            lambda: self.feed_pet("dudu")
        )

        both_button.clicked.connect(
            self.feed_both
        )

        buttons.addWidget(bubu_button)
        buttons.addWidget(dudu_button)
        buttons.addWidget(both_button)

        feeding_layout.addLayout(buttons)

        layout.addWidget(feeding)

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
            ("hunger", "饱腹值", "#E9B47B"),
            ("mood", "心情值", "#ECA7B8"),
            ("energy", "精力值", "#A0C8A0"),
            ("cleanliness", "清洁度", "#91C6DF"),
            ("affection", "好感度", "#BBA1D8")
        ]

        for key, label, color in attributes:
            layout.addWidget(
                QLabel(label)
            )

            bar = QProgressBar()

            bar.setRange(0, 100)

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
        self.show_result(
            self.life.buy(food_id)
        )

    def feed_pet(self, character):
        food_id = self.food_selector.currentData()

        self.show_result(
            self.life.feed(character, food_id)
        )

    def feed_both(self):
        food_id = self.food_selector.currentData()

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

    def refresh(self):
        from datetime import date

        data = self.life.snapshot()

        self.coin_label.setText(
            f"🪙 {data['coins']}"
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
                "每日签到 +100 金币"
            )

        for food_id, widgets in self.food_widgets.items():
            quantity = data["inventory"][food_id]

            widgets["stock"].setText(
                str(quantity)
            )

            widgets["buy"].setEnabled(
                data["coins"] >= FOODS[food_id]["price"]
            )

        for character, widgets in self.pet_widgets.items():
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
                int(data["cleanliness"][character])
            )

            widgets["care_count"].setText(
                f"照顾次数：{data['care_count'][character]}"
            )