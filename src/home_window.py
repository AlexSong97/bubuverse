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
    QScrollArea,
    QCheckBox,
    QFrame
)

from src.furniture_config import (
    FURNITURE,
    FURNITURE_CATEGORIES,
    get_furniture_by_category
)

from src.home import (
    COLLECTIONS,
    GROW_TIME,
    SEED_PRICE,
    HARVEST_AMOUNT,
    HARVEST_COINS
)


CATEGORY_NAMES = {
    "common": "基础家具",
    "bubu": "臭臭窝",
    "dudu": "仙女屋",
    "couple": "情侣家"
}


CATEGORY_DESCRIPTIONS = {
    "common": "打造温暖小家的基础家具。",
    "bubu": "臭烘烘的布布，拥有臭烘烘的小窝！",
    "dudu": "香喷喷的小仙女，当然要住漂亮的房间！",
    "couple": "属于一二布布的甜蜜共同生活。"
}


CATEGORY_COLORS = {
    "common": "#D9C0A8",
    "bubu": "#C5AE91",
    "dudu": "#ECA7C0",
    "couple": "#D6B8E0"
}


class HomeWindow(QWidget):
    def __init__(self, home):
        super().__init__()

        self.home = home

        self.furniture_widgets = {}
        self.collection_widgets = {}
        self.category_widgets = {}

        self.category_ids = list(
            FURNITURE_CATEGORIES
        )

        self.setWindowTitle(
            "一二布布 · 幸福小家"
        )

        self.resize(680, 760)
        self.setMinimumSize(500, 500)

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
                padding: 10px;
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

            QTabWidget::pane {
                border: 1px solid #EBD9CC;
                border-radius: 8px;
            }

            QTabBar::tab {
                background-color: #F2E5DB;
                padding: 10px 12px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 3px;
            }

            QTabBar::tab:selected {
                background-color: #F5DCE4;
                font-weight: bold;
            }

            QTabBar::tab:hover {
                background-color: #F0D2D9;
            }

            QProgressBar {
                background-color: #F0E9E3;
                border: none;
                border-radius: 6px;
                min-height: 16px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #D9A7BA;
                border-radius: 6px;
            }

            QScrollArea {
                border: none;
            }

            QCheckBox {
                spacing: 8px;
                padding: 4px;
            }

            QToolTip {
                background-color: #FFF7EF;
                color: #795548;
                border: 1px solid #EBD9CC;
                padding: 5px;
            }
        """)

        self.build_ui()

        self.home.changed.connect(
            self.refresh
        )

        self.home.life.changed.connect(
            self.refresh
        )

        self.tabs.currentChanged.connect(
            self.refresh
        )

        self.furniture_tabs.currentChanged.connect(
            self.refresh
        )

        self.owned_only.stateChanged.connect(
            self.refresh
        )

        self.refresh()

    def set_text(self, widget, text):
        if widget.text() != text:
            widget.setText(text)

    def set_enabled(self, widget, enabled):
        enabled = bool(enabled)

        if widget.isEnabled() != enabled:
            widget.setEnabled(enabled)

    def set_progress(self, widget, value):
        if widget.value() != value:
            widget.setValue(value)

    def build_ui(self):
        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            16, 16, 16, 16
        )

        layout.setSpacing(12)

        layout.addLayout(
            self.create_header()
        )

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_furniture_tab(),
            "家具商店"
        )

        self.tabs.addTab(
            self.create_garden_tab(),
            "草莓花园"
        )

        self.tabs.addTab(
            self.create_collection_tab(),
            "收藏图鉴"
        )

        layout.addWidget(self.tabs, 1)

        self.message = QLabel(
            "欢迎来到臭臭熊与小仙女的幸福小家！"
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

    def create_header(self):
        header = QHBoxLayout()

        titles = QVBoxLayout()

        title = QLabel(
            "一二布布 · 幸福小家"
        )

        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
        """)

        subtitle = QLabel(
            "臭臭熊与小仙女的温馨生活 ♡"
        )

        subtitle.setStyleSheet("""
            color: #A58B82;
            font-size: 12px;
        """)

        titles.addWidget(title)
        titles.addWidget(subtitle)

        self.coins = QLabel("🪙 0")

        self.coins.setStyleSheet("""
            background-color: #FCE8BE;
            border-radius: 10px;
            padding: 12px;
            font-size: 16px;
            font-weight: bold;
        """)

        header.addLayout(titles)
        header.addStretch()
        header.addWidget(self.coins)

        return header

    def scroll_page(self, content):
        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        scroll.setWidget(content)

        return scroll

    def create_furniture_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(10)

        summary = QGroupBox(
            "我的家具收藏"
        )

        summary_layout = QVBoxLayout(summary)

        summary_row = QHBoxLayout()

        self.owned_count_label = QLabel(
            "已拥有：0 / 28"
        )

        self.placed_count_label = QLabel(
            "已摆放：0"
        )

        summary_row.addWidget(
            self.owned_count_label
        )

        summary_row.addStretch()

        summary_row.addWidget(
            self.placed_count_label
        )

        summary_layout.addLayout(
            summary_row
        )

        self.furniture_progress = QProgressBar()

        self.furniture_progress.setRange(
            0,
            len(FURNITURE)
        )

        self.furniture_progress.setFormat(
            "%v / %m"
        )

        summary_layout.addWidget(
            self.furniture_progress
        )

        layout.addWidget(summary)

        self.owned_only = QCheckBox(
            "只显示已拥有的家具"
        )

        layout.addWidget(
            self.owned_only
        )

        self.furniture_tabs = QTabWidget()

        for category in self.category_ids:
            category_page = (
                self.create_category_page(category)
            )

            self.furniture_tabs.addTab(
                category_page,
                CATEGORY_NAMES[category]
            )

        layout.addWidget(
            self.furniture_tabs,
            1
        )

        self.sleep_button = QPushButton(
            "♡ 一二布布一起睡觉"
        )

        self.sleep_button.setStyleSheet("""
            QPushButton {
                background-color: #EFC6D7;
                font-weight: bold;
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #E8AFC5;
            }

            QPushButton:disabled {
                background-color: #E9E3DF;
                color: #AAA19A;
            }
        """)

        self.sleep_button.clicked.connect(
            self.sleep_in_bed
        )

        layout.addWidget(
            self.sleep_button
        )

        self.bed_status = QLabel(
            "购买并摆放情侣小床或爱心双人床。"
        )

        self.bed_status.setWordWrap(True)

        self.bed_status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.bed_status.setStyleSheet("""
            color: #A58B82;
            font-size: 11px;
        """)

        layout.addWidget(
            self.bed_status
        )

        return page

    def create_category_page(self, category):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(
            8, 10, 8, 8
        )

        layout.setSpacing(8)

        title = QLabel(
            FURNITURE_CATEGORIES[category]
        )

        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        description = QLabel(
            CATEGORY_DESCRIPTIONS[category]
        )

        description.setWordWrap(True)

        description.setStyleSheet("""
            color: #A58B82;
            font-size: 12px;
        """)

        layout.addWidget(description)

        items = get_furniture_by_category(
            category
        )

        progress = QProgressBar()

        progress.setRange(
            0,
            len(items)
        )

        progress.setFormat(
            "收藏进度：%v / %m"
        )

        color = CATEGORY_COLORS[category]

        progress.setStyleSheet(f"""
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 6px;
            }}
        """)

        layout.addWidget(progress)

        content = QWidget()

        content_layout = QVBoxLayout(content)

        content_layout.setContentsMargins(
            0, 0, 4, 0
        )

        content_layout.setSpacing(8)

        for furniture_id, item in items.items():
            card = self.create_furniture_card(
                furniture_id,
                item
            )

            content_layout.addWidget(card)

        empty_label = QLabel(
            "这里还没有收藏家具哦！\n"
            "取消筛选，就可以浏览全部商品啦。"
        )

        empty_label.setWordWrap(True)

        empty_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        empty_label.setStyleSheet("""
            color: #A58B82;
            padding: 24px;
        """)

        empty_label.hide()

        content_layout.addWidget(
            empty_label
        )

        content_layout.addStretch()

        layout.addWidget(
            self.scroll_page(content),
            1
        )

        self.category_widgets[category] = {
            "progress": progress,
            "empty": empty_label
        }

        return page

    def create_furniture_card(
        self,
        furniture_id,
        item
    ):
        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 12px;
            }

            QLabel {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(card)

        layout.setContentsMargins(
            12, 10, 12, 10
        )

        layout.setSpacing(10)

        emoji = QLabel(
            item["emoji"]
        )

        emoji.setFixedWidth(52)

        emoji.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        emoji.setStyleSheet("""
            font-size: 34px;
        """)

        layout.addWidget(emoji)

        info = QVBoxLayout()

        info.setSpacing(4)

        name = QLabel(
            item["name"]
        )

        name.setWordWrap(True)

        name.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
        """)

        info.addWidget(name)

        description = QLabel(
            item["description"]
        )

        description.setWordWrap(True)

        description.setStyleSheet("""
            color: #A58B82;
            font-size: 11px;
        """)

        info.addWidget(description)

        status = QLabel(
            "尚未拥有"
        )

        status.setWordWrap(True)

        status.setStyleSheet("""
            font-size: 11px;
            color: #A58B82;
        """)

        info.addWidget(status)

        layout.addLayout(info, 1)

        actions = QVBoxLayout()

        price = QLabel(
            f"🪙 {item['price']}"
        )

        price.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        price.setStyleSheet("""
            color: #B18A42;
            font-weight: bold;
        """)

        button = QPushButton(
            "购买"
        )

        button.setMinimumWidth(76)

        button.clicked.connect(
            lambda checked=False, f=furniture_id:
                self.furniture_action(f)
        )

        actions.addWidget(price)
        actions.addWidget(button)

        layout.addLayout(actions)

        self.furniture_widgets[furniture_id] = {
            "card": card,
            "status": status,
            "price": price,
            "button": button
        }

        return card

    def create_garden_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(12)

        title = QLabel(
            "一二布布的草莓园"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        subtitle = QLabel(
            "种下一颗小草莓，收获满满的甜蜜！"
        )

        subtitle.setWordWrap(True)

        subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle.setStyleSheet("""
            color: #A58B82;
        """)

        layout.addWidget(subtitle)

        self.plant_icon = QLabel("🪴")

        self.plant_icon.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.plant_icon.setStyleSheet(
            "font-size: 100px;"
        )

        layout.addWidget(
            self.plant_icon
        )

        self.garden_status = QLabel()

        self.garden_status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.garden_status
        )

        self.progress = QProgressBar()

        self.progress.setRange(0, 100)

        self.progress.setStyleSheet("""
            QProgressBar::chunk {
                background-color: #A0C8A0;
                border-radius: 6px;
            }
        """)

        layout.addWidget(
            self.progress
        )

        self.remaining = QLabel()

        self.remaining.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.remaining
        )

        self.plant_button = QPushButton(
            f"播种（{SEED_PRICE} 金币）"
        )

        self.plant_button.clicked.connect(
            self.plant_seed
        )

        self.water_button = QPushButton(
            "浇水 · 加速5分钟"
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

        layout.addWidget(
            self.plant_button
        )

        layout.addWidget(
            self.water_button
        )

        layout.addWidget(
            self.harvest_button
        )

        reward = QLabel(
            f"收获奖励：{HARVEST_AMOUNT}颗草莓"
            f" + {HARVEST_COINS}金币"
        )

        reward.setWordWrap(True)

        reward.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(reward)

        self.harvest_count = QLabel()

        self.harvest_count.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.harvest_count
        )

        layout.addStretch()

        return self.scroll_page(page)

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

        self.collection_progress = QProgressBar()

        self.collection_progress.setRange(
            0,
            len(COLLECTIONS)
        )

        self.collection_progress.setFormat(
            "%v / %m"
        )

        layout.addWidget(
            self.collection_progress
        )

        grid = QGridLayout()

        grid.setSpacing(10)

        for index, (collection_id, item) in enumerate(
            COLLECTIONS.items()
        ):
            card = QGroupBox(
                item["name"]
            )

            card_layout = QVBoxLayout(card)

            icon = QLabel("🔒")

            icon.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            icon.setStyleSheet(
                "font-size: 38px;"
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

            status.setStyleSheet(
                "color: #AAA19A;"
            )

            card_layout.addWidget(icon)

            card_layout.addWidget(
                description
            )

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

        self.set_text(
            self.message,
            message
        )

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
        if not self.home.owns_furniture(
            furniture_id
        ):
            result = self.home.buy_furniture(
                furniture_id
            )

        elif self.home.is_placed(
            furniture_id
        ):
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

    def refresh(self, *_):
        if not self.isVisible():
            return

        data = self.home.data

        coins = self.home.life.data["coins"]

        self.set_text(
            self.coins,
            f"🪙 {coins}"
        )

        index = self.tabs.currentIndex()

        if index == 0:
            self.refresh_furniture(
                data,
                coins
            )

        elif index == 1:
            self.refresh_garden(
                data,
                coins
            )

        elif index == 2:
            self.refresh_collections(
                data
            )

    def refresh_furniture(self, data, coins):
        owned_count = self.home.owned_count()

        placed_count = self.home.placed_count()

        self.set_text(
            self.owned_count_label,
            f"已拥有：{owned_count} / {len(FURNITURE)}"
        )

        self.set_text(
            self.placed_count_label,
            f"已摆放：{placed_count}"
        )

        self.set_progress(
            self.furniture_progress,
            owned_count
        )

        for index, category in enumerate(
            self.category_ids
        ):
            count = self.home.owned_count(
                category
            )

            total = len(
                get_furniture_by_category(
                    category
                )
            )

            tab_text = (
                f"{CATEGORY_NAMES[category]}"
                f" {count}/{total}"
            )

            if (
                self.furniture_tabs.tabText(index)
                != tab_text
            ):
                self.furniture_tabs.setTabText(
                    index,
                    tab_text
                )

            self.set_progress(
                self.category_widgets[category]["progress"],
                count
            )

        index = self.furniture_tabs.currentIndex()

        if 0 <= index < len(self.category_ids):
            category = self.category_ids[index]

            self.refresh_category(
                category,
                data,
                coins
            )

        beds = self.home.available_beds()

        total_width = sum(
            pet.width()
            for pet in self.home.life.pets
        )

        suitable_beds = [
            bed
            for bed in beds
            if bed.width() >= total_width
        ]

        if not beds:
            bed_text = (
                "购买并摆放情侣小床"
                "或爱心双人床后即可一起睡觉。"
            )

        elif not suitable_beds:
            bed_text = (
                "当前床铺太小，请缩小宠物尺寸。"
            )

        else:
            bed_name = FURNITURE[
                suitable_beds[0].furniture_id
            ]["name"]

            bed_text = (
                f"今晚一起睡在{bed_name}上吧！"
            )

        self.set_text(
            self.bed_status,
            bed_text
        )

        self.set_enabled(
            self.sleep_button,
            bool(suitable_beds)
            and len(self.home.life.pets) == 2
            and not self.home.environment.fullscreen_hidden
        )

    def refresh_category(
        self,
        category,
        data,
        coins
    ):
        owned_only = self.owned_only.isChecked()

        visible_count = 0

        items = get_furniture_by_category(
            category
        )

        for furniture_id, info in items.items():
            widgets = self.furniture_widgets[
                furniture_id
            ]

            item = data["furniture"].get(
                furniture_id
            )

            visible = (
                not owned_only
                or item is not None
            )

            card = widgets["card"]

            if card.isHidden() == visible:
                card.setVisible(visible)

            if not visible:
                continue

            visible_count += 1

            if item is None:
                status = "尚未拥有"

                price = f"🪙 {info['price']}"

                button_text = "购买"

                enabled = (
                    coins >= info["price"]
                )

                if not enabled:
                    status = "尚未拥有 · 金币不足"

            elif item["placed"]:
                status = "已拥有 · 桌面已摆放"

                price = "♡ 已拥有"

                button_text = "收起"

                enabled = True

            else:
                status = "已拥有 · 尚未摆放"

                price = "♡ 已拥有"

                button_text = "摆放"

                enabled = True

            self.set_text(
                widgets["status"],
                status
            )

            self.set_text(
                widgets["price"],
                price
            )

            self.set_text(
                widgets["button"],
                button_text
            )

            self.set_enabled(
                widgets["button"],
                enabled
            )

        empty = self.category_widgets[
            category
        ]["empty"]

        empty.setVisible(
            visible_count == 0
        )

    def refresh_garden(self, data, coins):
        garden = data["garden"]

        planted = garden["planted_at"] > 0

        progress = self.home.growth_progress()

        mature = planted and progress >= 1

        self.set_progress(
            self.progress,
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

        self.set_text(
            self.plant_icon,
            icon
        )

        self.set_text(
            self.garden_status,
            status
        )

        if planted and not mature:
            seconds = math.ceil(
                GROW_TIME * (1 - progress)
            )

            minutes, seconds = divmod(
                seconds,
                60
            )

            remaining = (
                f"距离成熟：{minutes}分{seconds}秒"
            )

        else:
            remaining = ""

        self.set_text(
            self.remaining,
            remaining
        )

        self.set_enabled(
            self.plant_button,
            not planted
            and coins >= SEED_PRICE
        )

        cooldown = self.home.water_remaining()

        self.set_enabled(
            self.water_button,
            planted
            and not mature
            and cooldown == 0
        )

        if cooldown > 0 and planted and not mature:
            water_text = (
                f"浇水冷却：{cooldown}秒"
            )

        else:
            water_text = "浇水 · 加速5分钟"

        self.set_text(
            self.water_button,
            water_text
        )

        self.set_enabled(
            self.harvest_button,
            mature
        )

        self.set_text(
            self.harvest_count,
            f"累计收获：{garden['harvests']}次"
        )

    def refresh_collections(self, data):
        unlocked = set(
            data["collections"]
        )

        self.set_text(
            self.collection_count,
            f"收藏图鉴 {len(unlocked)}/{len(COLLECTIONS)}"
        )

        self.set_progress(
            self.collection_progress,
            len(unlocked)
        )

        for collection_id, widgets in self.collection_widgets.items():
            if collection_id in unlocked:
                icon = COLLECTIONS[
                    collection_id
                ]["emoji"]

                status = "已解锁"

                color = "#62966A"

            else:
                icon = "🔒"

                status = "未解锁"

                color = "#AAA19A"

            self.set_text(
                widgets["icon"],
                icon
            )

            if widgets["status"].text() != status:
                widgets["status"].setText(
                    status
                )

                widgets["status"].setStyleSheet(
                    f"color: {color};"
                )

    def showEvent(self, event):
        super().showEvent(event)

        self.refresh()