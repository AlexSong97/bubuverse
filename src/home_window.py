import math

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
    QTabWidget,
    QScrollArea
)

from src.furniture import FURNITURE

from src.home import (
    COLLECTIONS,
    GROW_TIME,
    SEED_PRICE,
    HARVEST_AMOUNT,
    HARVEST_COINS
)


class HomeWindow(QWidget):
    def __init__(self, home):
        super().__init__()

        self.home = home

        self.furniture_widgets = {}
        self.collection_widgets = {}

        self.setWindowTitle(
            "Bubuverse - 一二布布的小家"
        )

        self.resize(600, 650)
        self.setMinimumSize(480, 450)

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
                padding: 10px;
            }

            QPushButton:hover {
                background-color: #EEC6D3;
            }

            QPushButton:disabled {
                background-color: #E9E3DF;
                color: #AAA19A;
            }

            QTabWidget::pane {
                border: 1px solid #EBD9CC;
                border-radius: 8px;
            }

            QTabBar::tab {
                background-color: #FFFFFF;
                padding: 12px 25px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }

            QTabBar::tab:selected {
                background-color: #F5DCE4;
            }

            QProgressBar {
                background-color: #F0E9E3;
                border: none;
                border-radius: 8px;
                min-height: 20px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #A0C8A0;
                border-radius: 8px;
            }

            QScrollArea {
                border: none;
            }
        """)

        self.build_ui()

        self.home.changed.connect(
            self.refresh
        )

        self.home.life.changed.connect(
            self.refresh
        )

        self.refresh()

    def build_ui(self):
        layout = QVBoxLayout(self)

        header = QHBoxLayout()

        title = QLabel("一二布布的小家 ♡")

        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
        """)

        self.coins = QLabel()

        self.coins.setStyleSheet("""
            background-color: #FCE8BE;
            border-radius: 10px;
            padding: 10px;
            font-weight: bold;
        """)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.coins)

        layout.addLayout(header)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_furniture_tab(),
            "家具"
        )

        self.tabs.addTab(
            self.create_garden_tab(),
            "种植"
        )

        self.tabs.addTab(
            self.create_collection_tab(),
            "收藏"
        )

        layout.addWidget(self.tabs)

        self.message = QLabel(
            "欢迎来到一二布布的小家！"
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

    def scroll_page(self, content):
        scroll = QScrollArea()

        scroll.setWidgetResizable(True)
        scroll.setWidget(content)

        return scroll

    def create_furniture_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        description = QLabel(
            "购买家具，打造属于一二布布的小家。"
        )

        description.setWordWrap(True)

        layout.addWidget(description)

        for furniture_id, item in FURNITURE.items():
            card = QGroupBox(item["name"])

            row = QHBoxLayout(card)

            emoji = QLabel(item["emoji"])

            emoji.setStyleSheet(
                "font-size: 30px;"
            )

            status = QLabel()

            status.setWordWrap(True)

            button = QPushButton("购买")

            button.clicked.connect(
                lambda checked=False, f=furniture_id:
                    self.furniture_action(f)
            )

            row.addWidget(emoji)
            row.addWidget(status, 1)
            row.addWidget(button)

            self.furniture_widgets[furniture_id] = {
                "status": status,
                "button": button
            }

            layout.addWidget(card)

        self.sleep_button = QPushButton(
            "一起睡觉 ♡"
        )

        self.sleep_button.clicked.connect(
            self.sleep_in_bed
        )

        layout.addWidget(self.sleep_button)

        layout.addStretch()

        return self.scroll_page(page)

    def create_garden_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        title = QLabel("一二布布的草莓园")

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        self.plant_icon = QLabel("🪴")

        self.plant_icon.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.plant_icon.setStyleSheet(
            "font-size: 100px;"
        )

        layout.addWidget(self.plant_icon)

        self.garden_status = QLabel()

        self.garden_status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.garden_status)

        self.progress = QProgressBar()

        self.progress.setRange(0, 100)

        layout.addWidget(self.progress)

        self.remaining = QLabel()

        self.remaining.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.remaining)

        self.plant_button = QPushButton(
            f"播种 ({SEED_PRICE} 金币)"
        )

        self.plant_button.clicked.connect(
            self.plant_seed
        )

        self.water_button = QPushButton(
            "浇水"
        )

        self.water_button.clicked.connect(
            self.water
        )

        self.harvest_button = QPushButton(
            "收获草莓"
        )

        self.harvest_button.clicked.connect(
            self.harvest
        )

        layout.addWidget(self.plant_button)
        layout.addWidget(self.water_button)
        layout.addWidget(self.harvest_button)

        reward = QLabel(
            f"收获奖励：{HARVEST_AMOUNT}颗草莓"
            f" + {HARVEST_COINS}金币"
        )

        reward.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(reward)

        self.harvest_count = QLabel()

        self.harvest_count.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.harvest_count)

        layout.addStretch()

        return page

    def create_collection_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        self.collection_count = QLabel()

        self.collection_count.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.collection_count.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
        """)

        layout.addWidget(
            self.collection_count
        )

        grid = QGridLayout()

        for index, (collection_id, item) in enumerate(
            COLLECTIONS.items()
        ):
            card = QGroupBox(item["name"])

            card_layout = QVBoxLayout(card)

            icon = QLabel("🔒")

            icon.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            icon.setStyleSheet(
                "font-size: 40px;"
            )

            description = QLabel(
                item["description"]
            )

            description.setWordWrap(True)

            description.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            status = QLabel("未解锁")

            status.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            card_layout.addWidget(icon)
            card_layout.addWidget(description)
            card_layout.addWidget(status)

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

            self.collection_widgets[collection_id] = {
                "icon": icon,
                "status": status
            }

        layout.addLayout(grid)

        layout.addStretch()

        return self.scroll_page(page)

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

    def furniture_action(self, furniture_id):
        item = self.home.data["furniture"].get(
            furniture_id
        )

        if item is None:
            result = self.home.buy_furniture(
                furniture_id
            )

        elif item["placed"]:
            result = self.home.hide_furniture(
                furniture_id
            )

        else:
            result = self.home.place_furniture(
                furniture_id
            )

        self.show_result(result)

    def sleep_in_bed(self):
        self.show_result(
            self.home.sleep_in_bed()
        )

    def plant_seed(self):
        self.show_result(
            self.home.plant_seed()
        )

    def water(self):
        self.show_result(
            self.home.water()
        )

    def harvest(self):
        self.show_result(
            self.home.harvest()
        )

    def refresh(self):
        data = self.home.snapshot()

        coins = self.home.life.data["coins"]

        self.coins.setText(
            f"🪙 {coins}"
        )

        self.refresh_furniture(
            data,
            coins
        )

        self.refresh_garden(
            data,
            coins
        )

        self.refresh_collections(data)

    def refresh_furniture(self, data, coins):
        for furniture_id, widgets in self.furniture_widgets.items():
            item = data["furniture"].get(
                furniture_id
            )

            if item is None:
                price = FURNITURE[furniture_id]["price"]

                widgets["status"].setText(
                    f"{price} 金币 · 未拥有"
                )

                widgets["button"].setText("购买")

                widgets["button"].setEnabled(
                    coins >= price
                )

            elif item["placed"]:
                widgets["status"].setText(
                    "已拥有 · 已摆放"
                )

                widgets["button"].setText("收起")
                widgets["button"].setEnabled(True)

            else:
                widgets["status"].setText(
                    "已拥有 · 未摆放"
                )

                widgets["button"].setText("摆放")
                widgets["button"].setEnabled(True)

        bed = data["furniture"].get("bed")

        self.sleep_button.setEnabled(
            bed is not None and bed["placed"]
        )

    def refresh_garden(self, data, coins):
        garden = data["garden"]

        planted = garden["planted_at"] > 0

        progress = self.home.growth_progress()

        mature = planted and progress >= 1

        self.progress.setValue(
            int(progress * 100)
        )

        if not planted:
            icon = "🪴"
            status = "等待播种"

        elif progress < 0.25:
            icon = "🌱"
            status = "种子正在发芽"

        elif progress < 0.65:
            icon = "🌿"
            status = "小草莓正在成长"

        elif progress < 1:
            icon = "🌸"
            status = "草莓开花啦"

        else:
            icon = "🍓"
            status = "草莓成熟啦！"

        self.plant_icon.setText(icon)
        self.garden_status.setText(status)

        if planted and not mature:
            seconds = math.ceil(
                GROW_TIME * (1 - progress)
            )

            minutes, seconds = divmod(
                seconds,
                60
            )

            self.remaining.setText(
                f"距离成熟：{minutes}分{seconds}秒"
            )

        else:
            self.remaining.setText("")

        self.plant_button.setEnabled(
            not planted and coins >= SEED_PRICE
        )

        cooldown = self.home.water_remaining()

        self.water_button.setEnabled(
            planted
            and not mature
            and cooldown == 0
        )

        if cooldown > 0 and planted and not mature:
            self.water_button.setText(
                f"浇水冷却：{cooldown}秒"
            )

        else:
            self.water_button.setText(
                "浇水 · 加速5分钟"
            )

        self.harvest_button.setEnabled(mature)

        self.harvest_count.setText(
            f"累计收获：{garden['harvests']}次"
        )

    def refresh_collections(self, data):
        unlocked = data["collections"]

        self.collection_count.setText(
            f"收藏图鉴 {len(unlocked)}/{len(COLLECTIONS)}"
        )

        for collection_id, widgets in self.collection_widgets.items():
            if collection_id in unlocked:
                widgets["icon"].setText(
                    COLLECTIONS[collection_id]["emoji"]
                )

                widgets["status"].setText("已解锁")

                widgets["status"].setStyleSheet(
                    "color: #62966A;"
                )

            else:
                widgets["icon"].setText("🔒")

                widgets["status"].setText("未解锁")

                widgets["status"].setStyleSheet(
                    "color: #AAA19A;"
                )