from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QProgressBar,
    QListWidget,
    QComboBox,
    QMessageBox
)

from PySide6.QtCore import Qt

from src.growth_config import (
    QUESTS,
    SKILLS,
    DESTINATIONS,
    DAILY_QUEST_COUNT
)


SEASON_NAMES = {
    "Spring": "春季",
    "Summer": "夏季",
    "Autumn": "秋季",
    "Winter": "冬季"
}


PERIOD_NAMES = {
    "Morning": "早晨",
    "Noon": "中午",
    "Afternoon": "下午",
    "Evening": "傍晚",
    "Night": "夜晚",
    "Midnight": "深夜",
    "Day": "白天"
}


RARITY_NAMES = {
    "Common": "普通",
    "Rare": "稀有",
    "Epic": "史诗",
    "Legendary": "传说"
}


RARITY_COLORS = {
    "Common": "#795548",
    "Rare": "#5188C7",
    "Epic": "#A36AC7",
    "Legendary": "#C99435"
}


class GrowthWindow(QWidget):
    def __init__(self, engine):
        super().__init__()

        self.engine = engine

        self.setWindowTitle(
            "一二布布 · 成长日记"
        )

        self.resize(600, 650)
        self.setMinimumSize(480, 500)

        self.setStyleSheet("""
            QWidget {
                background: #FFF8F3;
                color: #59443D;
                font-size: 13px;
                font-family: "Microsoft YaHei UI";
            }

            QPushButton {
                background: #EBC3CD;
                border: 1px solid #D8A9B5;
                border-radius: 8px;
                padding: 9px;
            }

            QPushButton:hover {
                background: #F3D3DC;
            }

            QPushButton:disabled {
                background: #E5E1DE;
                color: #999999;
            }

            QProgressBar {
                border: 1px solid #E2C6C9;
                border-radius: 8px;
                text-align: center;
                background: #F4E7E4;
                min-height: 22px;
            }

            QProgressBar::chunk {
                background: #D99CAE;
                border-radius: 7px;
            }

            QListWidget, QComboBox {
                background: white;
                border: 1px solid #E7D6D0;
                border-radius: 6px;
                padding: 6px;
            }

            QListWidget::item {
                padding: 10px;
            }

            QTabBar::tab {
                padding: 10px;
                background: #F1DEDC;
            }

            QTabBar::tab:selected {
                background: #EBC3CD;
            }
        """)

        layout = QVBoxLayout(self)

        self.title_label = QLabel()

        self.title_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.title_label.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        layout.addWidget(self.title_label)

        self.progress = QProgressBar()

        layout.addWidget(self.progress)

        self.summary_label = QLabel()

        self.summary_label.setWordWrap(True)

        self.summary_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.summary_label)

        self.tabs = QTabWidget()

        layout.addWidget(self.tabs)

        self.create_quest_tab()
        self.create_skill_tab()
        self.create_travel_tab()
        self.create_collection_tab()
        self.create_diary_tab()

        self.engine.changed.connect(
            self.refresh
        )

        self.refresh()

    def create_quest_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.quest_date = QLabel()

        layout.addWidget(self.quest_date)

        self.quest_rows = []

        for index in range(DAILY_QUEST_COUNT):
            label = QLabel()

            label.setWordWrap(True)

            progress = QProgressBar()

            progress.setFormat("%v / %m")

            button = QPushButton(
                "领取奖励"
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                    self.claim_quest(i)
            )

            layout.addWidget(label)
            layout.addWidget(progress)
            layout.addWidget(button)

            self.quest_rows.append({
                "label": label,
                "progress": progress,
                "button": button,
                "id": None
            })

        layout.addStretch()

        self.tabs.addTab(
            tab,
            "每日任务"
        )

    def create_skill_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.skill_buttons = {}

        for skill_id, skill in SKILLS.items():
            row = QHBoxLayout()

            label = QLabel(
                f"{skill['name']} "
                f"（{skill['level']} 级解锁）"
            )

            button = QPushButton(
                "使用技能"
            )

            button.clicked.connect(
                lambda checked=False, sid=skill_id:
                    self.use_skill(sid)
            )

            row.addWidget(label)
            row.addStretch()
            row.addWidget(button)

            layout.addLayout(row)

            self.skill_buttons[skill_id] = (
                button
            )

        layout.addStretch()

        self.tabs.addTab(
            tab,
            "成长技能"
        )

    def create_travel_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        description = QLabel(
            "带着一二布布去探索新的地方，"
            "收集属于它们的旅行纪念品。"
        )

        description.setWordWrap(True)

        layout.addWidget(description)

        self.destination_box = QComboBox()

        for destination_id, destination in (
            DESTINATIONS.items()
        ):
            minutes = destination["duration"] // 60

            self.destination_box.addItem(
                f"{destination['name']} | "
                f"{destination['level']}级 | "
                f"{destination['cost']}金币 | "
                f"{minutes}分钟",
                destination_id
            )

        layout.addWidget(
            self.destination_box
        )

        self.travel_button = QPushButton(
            "出发旅行"
        )

        self.travel_button.clicked.connect(
            self.start_travel
        )

        layout.addWidget(
            self.travel_button
        )

        self.travel_status = QLabel()

        self.travel_status.setWordWrap(True)

        layout.addWidget(
            self.travel_status
        )

        self.travel_progress = QProgressBar()

        self.travel_progress.setFormat(
            "旅行进度：%p%"
        )

        layout.addWidget(
            self.travel_progress
        )

        layout.addStretch()

        self.tabs.addTab(
            tab,
            "甜蜜旅行"
        )

    def create_collection_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.collection_count = QLabel()

        layout.addWidget(
            self.collection_count
        )

        self.collection_list = QListWidget()

        layout.addWidget(
            self.collection_list
        )

        self.tabs.addTab(
            tab,
            "纪念品"
        )

    def create_diary_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.diary_list = QListWidget()

        self.diary_list.setWordWrap(True)

        layout.addWidget(
            self.diary_list
        )

        self.tabs.addTab(
            tab,
            "成长日记"
        )

    def show_result(self, success, message):
        box = QMessageBox(self)

        box.setWindowTitle(
            "一二布布 · 成长日记"
        )

        box.setTextFormat(
            Qt.TextFormat.PlainText
        )

        box.setText(message)

        if success:
            box.setIcon(
                QMessageBox.Icon.Information
            )

        else:
            box.setIcon(
                QMessageBox.Icon.Warning
            )

        box.addButton(
            "确定",
            QMessageBox.ButtonRole.AcceptRole
        )

        box.exec()

    def claim_quest(self, index):
        quest_id = self.quest_rows[index]["id"]

        if quest_id is None:
            return

        success, message = (
            self.engine.claim_quest(quest_id)
        )

        self.refresh()

        self.show_result(
            success,
            message
        )

    def use_skill(self, skill_id):
        success, message = (
            self.engine.use_skill(skill_id)
        )

        if not success:
            self.show_result(
                success,
                message
            )

    def start_travel(self):
        destination_id = (
            self.destination_box.currentData()
        )

        success, message = (
            self.engine.start_travel(
                destination_id
            )
        )

        self.refresh()

        self.show_result(
            success,
            message
        )

    def refresh_quests(self):
        data = self.engine.data

        self.quest_date.setText(
            f"任务日期：{data['quest_date']}"
        )

        quests = list(
            data["quests"].items()
        )

        for index, row in enumerate(
            self.quest_rows
        ):
            if index >= len(quests):
                row["id"] = None

                row["label"].hide()
                row["progress"].hide()
                row["button"].hide()

                continue

            quest_id, quest = quests[index]

            config = QUESTS[quest_id]

            row["id"] = quest_id

            row["label"].show()
            row["progress"].show()
            row["button"].show()

            row["label"].setText(
                f"{config['name']} · "
                f"{config['description']}\n"
                f"奖励：{config['coins']} 金币 "
                f"+ {config['xp']} 经验"
            )

            row["progress"].setRange(
                0,
                config["target"]
            )

            row["progress"].setValue(
                min(
                    quest["progress"],
                    config["target"]
                )
            )

            claimed = quest.get(
                "claimed",
                False
            )

            completed = (
                quest["progress"]
                >= config["target"]
            )

            if claimed:
                row["button"].setText(
                    "已领取"
                )

            elif completed:
                row["button"].setText(
                    "领取奖励"
                )

            else:
                row["button"].setText(
                    "进行中"
                )

            row["button"].setEnabled(
                completed and not claimed
            )

    def refresh_travel(self):
        travel = self.engine.data["travel"]

        if travel is None:
            self.travel_button.setEnabled(True)

            self.destination_box.setEnabled(True)

            self.travel_status.setText(
                "准备好开始新的旅行啦！"
            )

            self.travel_progress.setRange(
                0, 100
            )

            self.travel_progress.setValue(0)

            return

        self.travel_button.setEnabled(False)

        self.destination_box.setEnabled(False)

        destination = DESTINATIONS[
            travel["destination"]
        ]

        remaining = max(
            0,
            int(self.engine.travel_remaining())
        )

        minutes, seconds = divmod(
            remaining,
            60
        )

        duration = destination["duration"]

        completed = max(
            0,
            min(
                duration,
                duration - remaining
            )
        )

        self.travel_progress.setRange(
            0,
            duration
        )

        self.travel_progress.setValue(
            completed
        )

        self.travel_status.setText(
            f"旅行目的地：{destination['name']}\n"
            f"剩余时间：{minutes} 分 {seconds} 秒"
        )

    def refresh_collection(self):
        from PySide6.QtGui import QColor

        self.collection_list.clear()

        souvenirs = self.engine.data[
            "souvenirs"
        ]

        total = sum(
            item["quantity"]
            for item in souvenirs.values()
        )

        self.collection_count.setText(
            f"已收集 {len(souvenirs)} 种纪念品"
            f" · 共 {total} 件"
        )

        if not souvenirs:
            self.collection_list.addItem(
                "还没有纪念品，快去旅行吧！"
            )

            return

        for name, item in sorted(
            souvenirs.items()
        ):
            rarity = item["rarity"]

            rarity_name = RARITY_NAMES.get(
                rarity,
                rarity
            )

            color = RARITY_COLORS.get(
                rarity,
                "#795548"
            )

            self.collection_list.addItem(
                f"【{rarity_name}】"
                f"{name} × {item['quantity']}"
            )

            row = self.collection_list.count() - 1

            self.collection_list.item(
                row
            ).setForeground(
                QColor(color)
            )

    def refresh_diary(self):
        self.diary_list.clear()

        entries = self.engine.data["diary"]

        if not entries:
            self.diary_list.addItem(
                "一二布布的故事才刚刚开始。"
            )

            return

        for entry in reversed(entries):
            self.diary_list.addItem(
                f"{entry['time']}\n"
                f"{entry['message']}"
            )

    def refresh(self):
        stats = self.engine.snapshot()

        self.title_label.setText(
            f"等级 {stats['level']} · "
            f"{stats['title']}"
        )

        self.progress.setRange(
            0,
            stats["required_xp"]
        )

        self.progress.setValue(
            stats["xp"]
        )

        self.progress.setFormat(
            "成长经验：%v / %m"
        )

        season = SEASON_NAMES.get(
            stats["season"],
            stats["season"]
        )

        period = PERIOD_NAMES.get(
            stats["period"],
            stats["period"]
        )

        self.summary_label.setText(
            f"陪伴天数：{stats['days']} 天 | "
            f"已完成任务：{stats['completed_quests']} 个\n"
            f"{season} | "
            f"{period} | "
            f"{self.engine.life.data['coins']} 金币"
        )

        unlocked = stats["skills"]

        for skill_id, button in (
            self.skill_buttons.items()
        ):
            available = skill_id in unlocked

            button.setEnabled(available)

            button.setText(
                "使用技能"
                if available
                else "未解锁"
            )

        self.refresh_quests()
        self.refresh_travel()
        self.refresh_collection()
        self.refresh_diary()