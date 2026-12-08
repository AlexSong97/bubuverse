from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QStackedWidget
)

from src.game_engine import GAMES

from src.games.catch import CatchGame
from src.games.memory import MemoryGame
from src.games.whack import WhackGame
from src.games.rhythm import RhythmGame


GAME_CLASSES = {
    "catch": CatchGame,
    "memory": MemoryGame,
    "whack": WhackGame,
    "rhythm": RhythmGame
}


class GameWindow(QWidget):
    def __init__(self, engine):
        super().__init__()

        self.engine = engine
        self.current_game = None
        self.session_id = None
        self.record_labels = {}

        self.setWindowTitle(
            "一二布布 · 休闲小游戏"
        )

        self.resize(620, 650)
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
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #EEC6D3;
            }

            QPushButton:pressed {
                background-color: #E5AFBF;
            }
        """)

        self.build_ui()

        self.engine.changed.connect(
            self.refresh
        )

        self.engine.life.changed.connect(
            self.refresh
        )

        self.refresh()

    def build_ui(self):
        layout = QVBoxLayout(self)

        header = QHBoxLayout()

        title = QLabel("休闲小游戏 ♡")

        title.setStyleSheet("""
            font-size: 24px;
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

        self.stack = QStackedWidget()

        self.lobby = self.create_lobby()
        self.game_page = self.create_game_page()

        self.stack.addWidget(self.lobby)
        self.stack.addWidget(self.game_page)

        layout.addWidget(self.stack)

        self.message = QLabel(
            "欢迎来到一二布布的游戏乐园！"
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

    def create_lobby(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        grid = QGridLayout()

        for index, (game_id, info) in enumerate(
            GAMES.items()
        ):
            card = QGroupBox(
                info["name"]
            )

            card_layout = QVBoxLayout(card)

            icon = QLabel(
                info["emoji"]
            )

            icon.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            icon.setStyleSheet(
                "font-size: 45px;"
            )

            description = QLabel(
                info["description"]
            )

            description.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            description.setWordWrap(True)

            record = QLabel("最高分：0")

            record.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            button = QPushButton(
                "开始游戏"
            )

            button.clicked.connect(
                lambda checked=False, g=game_id:
                    self.open_game(g)
            )

            card_layout.addWidget(icon)
            card_layout.addWidget(description)
            card_layout.addWidget(record)
            card_layout.addWidget(button)

            grid.addWidget(
                card,
                index // 2,
                index % 2
            )

            self.record_labels[game_id] = record

        layout.addLayout(grid)

        statistics = QGroupBox("游戏生涯")

        stats_layout = QVBoxLayout(statistics)

        self.total_plays = QLabel()
        self.total_coins = QLabel()

        stats_layout.addWidget(
            self.total_plays
        )

        stats_layout.addWidget(
            self.total_coins
        )

        layout.addWidget(statistics)
        layout.addStretch()

        return page

    def create_game_page(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        header = QHBoxLayout()

        self.game_title = QLabel()

        self.game_title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
        """)

        self.score_label = QLabel("得分：0")
        self.time_label = QLabel("剩余时间：--")

        header.addWidget(self.game_title)
        header.addStretch()
        header.addWidget(self.score_label)
        header.addWidget(self.time_label)

        layout.addLayout(header)

        self.game_container = QWidget()

        self.game_layout = QVBoxLayout(
            self.game_container
        )

        self.game_layout.setContentsMargins(
            0, 0, 0, 0
        )

        layout.addWidget(
            self.game_container,
            1
        )

        back = QPushButton(
            "返回游戏大厅"
        )

        back.clicked.connect(
            self.return_to_lobby
        )

        layout.addWidget(back)

        return page

    def open_game(self, game_id):
        if game_id not in GAME_CLASSES:
            return

        self.cleanup_game()

        session_id = self.engine.start_session(
            game_id
        )

        if session_id is None:
            self.message.setText(
                "暂时无法开始游戏，请稍后重试。"
            )
            return

        self.session_id = session_id

        game = GAME_CLASSES[game_id]()

        self.current_game = game

        self.game_layout.addWidget(game)

        game.score_changed.connect(
            self.update_score
        )

        game.time_changed.connect(
            self.update_time
        )

        game.finished.connect(
            self.game_finished
        )

        self.game_title.setText(
            GAMES[game_id]["name"]
        )

        self.score_label.setText("得分：0")

        self.message.setText(
            GAMES[game_id]["description"]
        )

        self.stack.setCurrentWidget(
            self.game_page
        )

        game.start_game()

    def update_score(self, score):
        self.score_label.setText(
            f"得分：{score}"
        )

    def update_time(self, remaining):
        self.time_label.setText(
            f"剩余时间：{remaining} 秒"
        )

    def game_finished(self, score):
        if self.session_id is None:
            return

        session_id = self.session_id

        self.session_id = None

        success, message = (
            self.engine.finish_session(
                session_id,
                score
            )
        )

        if not success:
            self.engine.cancel_session(
                session_id
            )

        self.cleanup_game()

        self.stack.setCurrentWidget(
            self.lobby
        )

        self.message.setText(message)

        self.refresh()

    def cleanup_game(self):
        if self.session_id is not None:
            self.engine.cancel_session(
                self.session_id
            )

            self.session_id = None

        if self.current_game is not None:
            self.current_game.stop_game()

            self.game_layout.removeWidget(
                self.current_game
            )

            self.current_game.hide()
            self.current_game.deleteLater()

            self.current_game = None

    def return_to_lobby(self):
        self.cleanup_game()

        self.stack.setCurrentWidget(
            self.lobby
        )

        self.message.setText(
            "已返回游戏大厅，"
            "未完成的游戏不发放奖励。"
        )

        self.refresh()

    def refresh(self):
        data = self.engine.snapshot()

        coins = self.engine.life.data["coins"]

        self.coins.setText(
            f"🪙 {coins} 金币"
        )

        total_plays = 0
        total_coins = 0

        for game_id, record in data.items():
            score = record["high_score"]

            self.record_labels[game_id].setText(
                f"最高分：{score}"
            )

            total_plays += record["plays"]

            total_coins += record["earned_coins"]

        self.total_plays.setText(
            f"累计游玩：{total_plays} 局"
        )

        self.total_coins.setText(
            f"累计赚取：{total_coins} 金币"
        )

    def closeEvent(self, event):
        self.cleanup_game()

        self.stack.setCurrentWidget(
            self.lobby
        )

        super().closeEvent(event)