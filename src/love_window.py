from PySide6.QtCore import Qt

from PySide6.QtGui import QPixmap

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QListWidget,
    QTextBrowser,
    QLineEdit,
    QGroupBox
)


class LoveWindow(QWidget):
    def __init__(self, engine):
        super().__init__()

        self.engine = engine

        self.photo_index = 0
        self.photo_pixmap = None

        self.letter_records = []

        self.setWindowTitle(
            "Bubuverse - Our Little Universe"
        )

        self.resize(620, 720)

        self.setMinimumSize(480, 550)

        self.setStyleSheet("""
            QWidget {
                background-color: #FFF4F2;
                color: #795548;
                font-family: "Microsoft YaHei UI";
                font-size: 14px;
            }

            QPushButton {
                background-color: #F2D0DB;
                border: none;
                border-radius: 10px;
                padding: 12px;
            }

            QPushButton:hover {
                background-color: #EAB8C9;
            }

            QPushButton:disabled {
                background-color: #E9E3DF;
                color: #AAA19A;
            }

            QGroupBox {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 12px;
                margin-top: 15px;
                padding: 12px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QListWidget, QTextBrowser, QLineEdit {
                background-color: white;
                border: 1px solid #EBD9CC;
                border-radius: 8px;
                padding: 10px;
            }

            QListWidget::item {
                padding: 10px;
            }

            QListWidget::item:selected {
                background-color: #F2D0DB;
                color: #795548;
            }

            QTabWidget::pane {
                border: 1px solid #EBD9CC;
                border-radius: 8px;
            }

            QTabBar::tab {
                background-color: white;
                padding: 10px 14px;
            }

            QTabBar::tab:selected {
                background-color: #F2D0DB;
            }
        """)

        self.build_ui()

        self.engine.changed.connect(
            self.refresh
        )

        self.engine.player.errorOccurred.connect(
            self.audio_error
        )

        self.refresh()

    def build_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel(
            "♡ Our Little Universe ♡"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #C17C92;
        """)

        layout.addWidget(title)

        self.subtitle = QLabel()

        self.subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.subtitle)

        self.days_label = QLabel()

        self.days_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.days_label.setStyleSheet("""
            font-size: 36px;
            font-weight: bold;
            color: #C17C92;
            padding: 15px;
        """)

        layout.addWidget(self.days_label)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_dates_tab(),
            "纪念日"
        )

        self.tabs.addTab(
            self.create_letters_tab(),
            "情书"
        )

        self.tabs.addTab(
            self.create_photos_tab(),
            "相册"
        )

        self.tabs.addTab(
            self.create_voices_tab(),
            "语音"
        )

        self.tabs.addTab(
            self.create_secret_tab(),
            "秘密"
        )

        layout.addWidget(self.tabs, 1)

        self.message = QLabel(
            "欢迎来到属于我们的小宇宙。"
        )

        self.message.setWordWrap(True)

        self.message.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.message.setStyleSheet("""
            background-color: #F8E0E7;
            border-radius: 10px;
            padding: 12px;
        """)

        layout.addWidget(self.message)

    def create_dates_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        title = QLabel(
            "每一个重要的日子"
        )

        layout.addWidget(title)

        self.date_list = QListWidget()

        layout.addWidget(self.date_list)

        return page

    def create_letters_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        self.letter_count = QLabel()

        layout.addWidget(self.letter_count)

        self.letter_list = QListWidget()

        self.letter_list.currentRowChanged.connect(
            self.show_letter
        )

        layout.addWidget(self.letter_list, 1)

        self.letter_content = QTextBrowser()

        self.letter_content.setOpenExternalLinks(
            False
        )

        layout.addWidget(
            self.letter_content,
            2
        )

        self.receive_button = QPushButton(
            "拆开一封新情书 💌"
        )

        self.receive_button.clicked.connect(
            self.receive_letter
        )

        layout.addWidget(self.receive_button)

        return page

    def create_photos_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        self.photo_title = QLabel()

        self.photo_title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.photo_title.setTextFormat(
            Qt.TextFormat.PlainText
        )

        layout.addWidget(self.photo_title)

        self.photo_label = QLabel(
            "暂时没有照片"
        )

        self.photo_label.setMinimumSize(
            280,
            220
        )

        self.photo_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.photo_label.setStyleSheet("""
            background-color: white;
            border-radius: 12px;
        """)

        layout.addWidget(
            self.photo_label,
            1
        )

        self.photo_description = QLabel()

        self.photo_description.setWordWrap(True)

        self.photo_description.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.photo_description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.photo_description
        )

        navigation = QHBoxLayout()

        self.previous_button = QPushButton(
            "上一张"
        )

        self.next_button = QPushButton(
            "下一张"
        )

        self.previous_button.clicked.connect(
            lambda: self.change_photo(-1)
        )

        self.next_button.clicked.connect(
            lambda: self.change_photo(1)
        )

        self.photo_counter = QLabel()

        self.photo_counter.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        navigation.addWidget(
            self.previous_button
        )

        navigation.addWidget(
            self.photo_counter
        )

        navigation.addWidget(
            self.next_button
        )

        layout.addLayout(navigation)

        return page

    def create_voices_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        title = QLabel(
            "想念的时候，听听我的声音。"
        )

        title.setWordWrap(True)

        layout.addWidget(title)

        self.voice_list = QListWidget()

        layout.addWidget(self.voice_list)

        play = QPushButton(
            "播放语音"
        )

        play.clicked.connect(
            self.play_voice
        )

        stop = QPushButton(
            "停止播放"
        )

        stop.clicked.connect(
            self.engine.stop_voice
        )

        layout.addWidget(play)
        layout.addWidget(stop)

        return page

    def create_secret_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        title = QLabel("🎁")

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet(
            "font-size: 80px;"
        )

        layout.addWidget(title)

        description = QLabel(
            "这里藏着一个只有你才能发现的小秘密。"
        )

        description.setWordWrap(True)

        description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(description)

        self.secret_input = QLineEdit()

        self.secret_input.setPlaceholderText(
            "输入我们的秘密口令..."
        )

        self.secret_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.secret_input.returnPressed.connect(
            self.unlock_secret
        )

        layout.addWidget(self.secret_input)

        button = QPushButton(
            "打开秘密礼物"
        )

        button.clicked.connect(
            self.unlock_secret
        )

        layout.addWidget(button)

        self.secret_result = QLabel()

        self.secret_result.setWordWrap(True)

        self.secret_result.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.secret_result.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.secret_result
        )

        layout.addStretch()

        return page

    def refresh(self):
        sender = self.engine.config.get(
            "sender"
        )

        recipient = self.engine.config.get(
            "recipient"
        )

        self.subtitle.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.subtitle.setText(
            f"{sender} ♡ {recipient}"
        )

        days = self.engine.relationship_days()

        if days is None:
            self.days_label.setText(
                "我们的故事"
            )

        else:
            self.days_label.setText(
                f"在一起 {days} 天"
            )

        self.refresh_dates()

        self.refresh_letters()

        self.refresh_photo()

        self.refresh_voices()

        if self.engine.config.error:
            self.message.setTextFormat(
                Qt.TextFormat.PlainText
            )

            self.message.setText(
                "私人配置加载失败，正在使用默认内容。"
            )

    def refresh_dates(self):
        self.date_list.clear()

        for item in self.engine.special_dates():
            name = item["name"]

            target = item["date"]

            days = item["days"]

            if days == 0:
                text = "就是今天！"

            else:
                text = f"还有 {days} 天"

            self.date_list.addItem(
                f"♡ {name}\n{target} · {text}"
            )

        if self.date_list.count() == 0:
            self.date_list.addItem(
                "还没有设置纪念日。"
            )

    def refresh_letters(self):
        old_row = self.letter_list.currentRow()

        self.letter_records = self.engine.inbox()

        self.letter_list.clear()

        for index, item in enumerate(
            self.letter_records
        ):
            received = item["received_at"][:10]

            self.letter_list.addItem(
                f"💌 情书 {index + 1} · {received}"
            )

        self.letter_count.setText(
            f"已经收到 {len(self.letter_records)} 封情书"
        )

        self.receive_button.setEnabled(
            bool(self.engine.unread_letters())
        )

        if self.letter_records:
            self.letter_list.setCurrentRow(
                max(
                    0,
                    min(
                        old_row,
                        len(self.letter_records) - 1
                    )
                )
            )

        else:
            self.letter_content.setPlainText(
                "你的第一封情书正在等你。"
            )

    def show_letter(self, index):
        if not 0 <= index < len(self.letter_records):
            return

        item = self.letter_records[index]

        self.letter_content.setPlainText(
            item["message"]
        )

    def receive_letter(self):
        success, message = (
            self.engine.receive_letter()
        )

        if success:
            self.refresh_letters()

            self.letter_list.setCurrentRow(0)

            self.letter_content.setPlainText(
                message
            )

            self.message.setText(
                "收到了一封新的情书！"
            )

        else:
            self.message.setTextFormat(
                Qt.TextFormat.PlainText
            )

            self.message.setText(message)

    def refresh_photo(self):
        photos = self.engine.photos()

        self.previous_button.setEnabled(
            len(photos) > 1
        )

        self.next_button.setEnabled(
            len(photos) > 1
        )

        if not photos:
            self.photo_pixmap = None

            self.photo_label.clear()

            self.photo_label.setText(
                "等待添加我们的回忆"
            )

            self.photo_title.clear()

            self.photo_description.clear()

            self.photo_counter.setText("0 / 0")

            return

        self.photo_index %= len(photos)

        photo = photos[self.photo_index]

        self.photo_title.setText(
            photo["title"]
        )

        self.photo_description.setText(
            photo["description"]
        )

        self.photo_counter.setText(
            f"{self.photo_index + 1} / {len(photos)}"
        )

        self.photo_pixmap = QPixmap(
            str(photo["path"])
        )

        self.scale_photo()

    def scale_photo(self):
        if self.photo_pixmap is None:
            return

        if self.photo_pixmap.isNull():
            self.photo_label.clear()

            self.photo_label.setText(
                "照片无法加载"
            )

            return

        pixmap = self.photo_pixmap.scaled(
            self.photo_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.photo_label.setPixmap(pixmap)

    def change_photo(self, direction):
        photos = self.engine.photos()

        if not photos:
            return

        self.photo_index = (
            self.photo_index + direction
        ) % len(photos)

        self.refresh_photo()

    def refresh_voices(self):
        old_row = self.voice_list.currentRow()

        self.voice_list.clear()

        for item in self.engine.voices():
            self.voice_list.addItem(
                "🎙️ " + item["title"]
            )

        if self.voice_list.count() > 0:
            self.voice_list.setCurrentRow(
                max(
                    0,
                    min(
                        old_row,
                        self.voice_list.count() - 1
                    )
                )
            )

    def play_voice(self):
        success, message = self.engine.play_voice(
            self.voice_list.currentRow()
        )

        self.message.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.message.setText(message)

    def audio_error(self, error, message):
        self.message.setTextFormat(
            Qt.TextFormat.PlainText
        )

        self.message.setText(
            f"语音播放失败：{message}"
        )

    def unlock_secret(self):
        code = self.secret_input.text()

        success, message = (
            self.engine.unlock_secret(code)
        )

        self.secret_result.setText(message)

        if success:
            self.secret_input.clear()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "photo_label"):
            self.scale_photo()

    def closeEvent(self, event):
        self.engine.stop_voice()

        super().closeEvent(event)