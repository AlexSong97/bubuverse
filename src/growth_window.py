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
    DESTINATIONS
)


class GrowthWindow(QWidget):
    def __init__(self, engine):
        super().__init__()

        self.engine = engine

        self.setWindowTitle(
            "Bubuverse - Our Growth"
        )

        self.resize(560, 600)

        self.setStyleSheet("""
            QWidget {
                background: #FFF8F3;
                color: #59443D;
                font-size: 13px;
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

        for index in range(3):
            label = QLabel()

            label.setWordWrap(True)

            progress = QProgressBar()

            button = QPushButton(
                "Claim Reward"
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
            "Daily Quests"
        )

    def create_skill_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.skill_buttons = {}

        for skill_id, skill in SKILLS.items():
            row = QHBoxLayout()

            label = QLabel(
                f"{skill['name']} "
                f"(Lv. {skill['level']})"
            )

            button = QPushButton("Use")

            button.clicked.connect(
                lambda checked=False, sid=skill_id:
                self.use_skill(sid)
            )

            row.addWidget(label)

            row.addWidget(button)

            layout.addLayout(row)

            self.skill_buttons[skill_id] = (
                button
            )

        layout.addStretch()

        self.tabs.addTab(tab, "Skills")

    def create_travel_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.destination_box = QComboBox()

        for destination_id, destination in (
            DESTINATIONS.items()
        ):
            minutes = destination["duration"] // 60

            self.destination_box.addItem(
                f"{destination['name']} | "
                f"Lv. {destination['level']} | "
                f"{destination['cost']} coins | "
                f"{minutes} min",
                destination_id
            )

        layout.addWidget(
            self.destination_box
        )

        self.travel_button = QPushButton(
            "Start Travel"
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

        layout.addWidget(
            self.travel_progress
        )

        layout.addStretch()

        self.tabs.addTab(tab, "Travel")

    def create_collection_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.collection_list = QListWidget()

        layout.addWidget(
            self.collection_list
        )

        self.tabs.addTab(
            tab,
            "Souvenirs"
        )

    def create_diary_tab(self):
        tab = QWidget()

        layout = QVBoxLayout(tab)

        self.diary_list = QListWidget()

        self.diary_list.setWordWrap(True)

        layout.addWidget(
            self.diary_list
        )

        self.tabs.addTab(tab, "Diary")

    def show_result(self, success, message):
        if success:
            QMessageBox.information(
                self,
                "Bubuverse",
                message
            )

        else:
            QMessageBox.warning(
                self,
                "Bubuverse",
                message
            )

    def claim_quest(self, index):
        quest_id = self.quest_rows[index]["id"]

        if quest_id is None:
            return

        success, message = (
            self.engine.claim_quest(quest_id)
        )

        self.refresh()

        self.show_result(success, message)

    def use_skill(self, skill_id):
        success, message = (
            self.engine.use_skill(skill_id)
        )

        if not success:
            self.show_result(success, message)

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

        self.show_result(success, message)

    def refresh_quests(self):
        data = self.engine.data

        self.quest_date.setText(
            f"Daily Quests: {data['quest_date']}"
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
                f"{config['name']} - "
                f"{config['description']}\n"
                f"Reward: {config['coins']} coins "
                f"+ {config['xp']} XP"
            )

            row["progress"].setMaximum(
                config["target"]
            )

            row["progress"].setValue(
                quest["progress"]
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
                    "Claimed"
                )

            elif completed:
                row["button"].setText(
                    "Claim Reward"
                )

            else:
                row["button"].setText(
                    "In Progress"
                )

            row["button"].setEnabled(
                completed and not claimed
            )

    def refresh_travel(self):
        travel = self.engine.data["travel"]

        if travel is None:
            self.travel_button.setEnabled(True)

            self.travel_status.setText(
                "Ready for a new adventure!"
            )

            self.travel_progress.setRange(
                0, 100
            )

            self.travel_progress.setValue(0)

            return

        self.travel_button.setEnabled(False)

        destination = DESTINATIONS[
            travel["destination"]
        ]

        remaining = (
            self.engine.travel_remaining()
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
            f"Destination: "
            f"{destination['name']}\n"
            f"Remaining: "
            f"{minutes:02d}:{seconds:02d}"
        )

    def refresh_collection(self):
        self.collection_list.clear()

        souvenirs = self.engine.data[
            "souvenirs"
        ]

        if not souvenirs:
            self.collection_list.addItem(
                "No souvenirs yet."
            )

            return

        for name, item in sorted(
            souvenirs.items()
        ):
            self.collection_list.addItem(
                f"[{item['rarity']}] "
                f"{name} x{item['quantity']}"
            )

    def refresh_diary(self):
        self.diary_list.clear()

        for entry in reversed(
            self.engine.data["diary"]
        ):
            self.diary_list.addItem(
                f"{entry['time']}\n"
                f"{entry['message']}"
            )

    def refresh(self):
        stats = self.engine.snapshot()

        self.title_label.setText(
            f"Lv. {stats['level']} - "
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
            "%v / %m XP"
        )

        self.summary_label.setText(
            f"Days Together: {stats['days']} | "
            f"Quests: {stats['completed_quests']}\n"
            f"{stats['season']} | "
            f"{stats['period']} | "
            f"Coins: {self.engine.life.data['coins']}"
        )

        unlocked = stats["skills"]

        for skill_id, button in (
            self.skill_buttons.items()
        ):
            available = skill_id in unlocked

            button.setEnabled(available)

            button.setText(
                "Use" if available else "Locked"
            )

        self.refresh_quests()

        self.refresh_travel()

        self.refresh_collection()

        self.refresh_diary()