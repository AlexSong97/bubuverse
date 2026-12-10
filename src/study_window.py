from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QCheckBox,
    QSpinBox,
    QPlainTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QTabWidget,
    QScrollArea,
    QMessageBox
)

from src.study_config import (
    BOOLEAN_SETTINGS,
    NUMBER_SETTINGS,
    default_study_settings,
    validate_study_settings
)


STATE_NAMES = {
    "idle": "等待学习",
    "pending": "正在确认学习状态",
    "studying": "正在学习",
    "paused": "暂停学习"
}


DETECTION_NAMES = {
    "unknown": "尚未识别",
    "disabled": "自动感知已关闭",
    "unsupported": "当前系统不支持",
    "study": "检测到学习活动",
    "exam": "检测到考试复习",
    "entertainment": "娱乐活动",
    "other": "其他活动",
    "idle": "电脑空闲",
    "manual": "手动学习模式"
}


EVENT_NAMES = {
    "start": "开始学习问候",
    "encourage": "学习鼓励",
    "water": "喝水提醒",
    "break": "休息提醒",
    "stretch": "久坐提醒",
    "meal": "吃饭提醒",
    "late_night": "深夜劝睡",
    "deep_night": "凌晨休息提醒",
    "exam": "考试鼓励",
    "couple_break": "情侣共同劝休息",
    "finish": "结束学习问候"
}


CHECKBOX_NAMES = {
    "enabled": "启用学习陪伴",
    "auto_detection": "启用自动学习感知",
    "start_greeting": "开始学习时问候宝宝",
    "finish_greeting": "结束学习时鼓励宝宝",
    "encourage_enabled": "学习鼓励",
    "water_enabled": "喝水提醒",
    "break_enabled": "休息提醒",
    "stretch_enabled": "久坐活动提醒",
    "meal_enabled": "午餐与晚餐提醒",
    "late_night_enabled": "深夜劝睡",
    "exam_enabled": "考试鼓励",
    "couple_enabled": "一二布布共同陪伴",
    "respect_fullscreen": "全屏免打扰"
}


NUMBER_NAMES = {
    "encourage_minutes": "首次学习鼓励",
    "water_minutes": "喝水提醒间隔",
    "break_minutes": "休息提醒间隔",
    "stretch_minutes": "活动提醒间隔",
    "couple_minutes": "情侣共同陪伴间隔",
    "reminder_gap_minutes": "最短提醒间隔",
    "late_night_hour": "深夜提醒开始时间",
    "deep_night_hour": "凌晨提醒开始时间"
}


def format_duration(seconds):
    seconds = max(0, int(seconds))

    hours, remainder = divmod(
        seconds,
        3600
    )

    minutes, seconds = divmod(
        remainder,
        60
    )

    return (
        f"{hours:02d}:"
        f"{minutes:02d}:"
        f"{seconds:02d}"
    )


class StudyWindow(QWidget):
    def __init__(
        self,
        engine,
        save_settings=None,
        parent=None
    ):
        super().__init__(parent)

        self.engine = engine
        self.save_settings_callback = save_settings

        self.checkboxes = {}
        self.number_inputs = {}
        self.reminder_labels = {}

        self.loading_settings = False
        self.dirty = False

        self.setWindowTitle(
            "Bubuverse - 学习陪伴"
        )

        self.resize(580, 680)
        self.setMinimumSize(460, 480)

        self.setStyleSheet("""
            QWidget {
                background: #FFF7EF;
                color: #795548;
                font-family: "Microsoft YaHei UI";
                font-size: 13px;
            }

            QLabel {
                background: transparent;
            }

            QGroupBox {
                background: #FFFFFF;
                border: 1px solid #EBD9CC;
                border-radius: 12px;
                margin-top: 15px;
                padding: 12px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QPushButton {
                background: #F2C5D4;
                color: #795548;
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #EBAFC3;
            }

            QPushButton:pressed {
                background: #DD9CB3;
            }

            QPushButton:disabled {
                background: #EEE6E0;
                color: #B7AAA2;
            }

            QCheckBox {
                background: transparent;
                spacing: 8px;
                padding: 4px;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 1px solid #CDB6AA;
                border-radius: 4px;
                background: #FFFFFF;
            }

            QCheckBox::indicator:checked {
                background: #D992AF;
                border: 1px solid #C77F9C;
            }

            QSpinBox, QPlainTextEdit {
                background: #FFFFFF;
                border: 1px solid #EBD9CC;
                border-radius: 6px;
                padding: 6px;
                selection-background-color: #F2C5D4;
            }

            QTabWidget::pane {
                border: 1px solid #EBD9CC;
                border-radius: 8px;
            }

            QTabBar::tab {
                background: #F3E5DB;
                padding: 10px 16px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }

            QTabBar::tab:selected {
                background: #F2C5D4;
                font-weight: bold;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }
        """)

        self.build_ui()

        self.load_settings(
            self.engine.settings
        )

        self.engine.changed.connect(
            self.refresh
        )

        self.refresh(force=True)

    def build_ui(self):
        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            18, 16, 18, 16
        )

        layout.setSpacing(12)

        title = QLabel(
            "一二布布 · 学习陪伴 ♡"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #936746;
        """)

        subtitle = QLabel(
            "认真学习，也要好好爱自己呀。"
        )

        subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitle.setStyleSheet(
            "color: #A18479;"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_dashboard_tab(),
            "学习陪伴"
        )

        self.tabs.addTab(
            self.create_reminders_tab(),
            "提醒设置"
        )

        self.tabs.addTab(
            self.create_detection_tab(),
            "学习感知"
        )

        self.tabs.currentChanged.connect(
            lambda _: self.refresh(force=True)
        )

        layout.addWidget(self.tabs, 1)

        self.message = QLabel("")

        self.message.setWordWrap(True)

        self.message.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.message)

        button_row = QHBoxLayout()

        self.reset_button = QPushButton(
            "恢复默认"
        )

        self.reset_button.clicked.connect(
            self.reset_settings
        )

        self.save_button = QPushButton(
            "保存设置"
        )

        self.save_button.clicked.connect(
            self.save_settings
        )

        button_row.addWidget(
            self.reset_button
        )

        button_row.addWidget(
            self.save_button
        )

        layout.addLayout(button_row)

    def scroll_page(self, page):
        scroll = QScrollArea()

        scroll.setWidgetResizable(True)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        scroll.setWidget(page)

        return scroll

    def create_time_card(self, name):
        group = QGroupBox(name)

        layout = QVBoxLayout(group)

        value = QLabel("00:00:00")

        value.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        value.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #936746;
        """)

        layout.addWidget(value)

        return group, value

    def create_dashboard_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(12)

        time_row = QHBoxLayout()

        session_card, self.session_time = (
            self.create_time_card("本次学习")
        )

        today_card, self.today_time = (
            self.create_time_card("今日累计")
        )

        time_row.addWidget(session_card)
        time_row.addWidget(today_card)

        layout.addLayout(time_row)

        status_group = QGroupBox(
            "学习状态"
        )

        status_layout = QGridLayout(
            status_group
        )

        self.state_label = QLabel(
            "等待学习"
        )

        self.mode_label = QLabel(
            "尚未开始"
        )

        self.count_label = QLabel("0 次")

        self.exam_label = QLabel("未开启")

        self.last_event_label = QLabel("暂无")

        status_items = [
            ("当前状态", self.state_label),
            ("学习模式", self.mode_label),
            ("今日学习次数", self.count_label),
            ("考试陪伴", self.exam_label),
            ("最近提醒", self.last_event_label)
        ]

        for row, (name, value) in enumerate(
            status_items
        ):
            status_layout.addWidget(
                QLabel(name),
                row,
                0
            )

            value.setAlignment(
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
            )

            status_layout.addWidget(
                value,
                row,
                1
            )

        layout.addWidget(status_group)

        controls = QHBoxLayout()

        self.start_button = QPushButton(
            "开始学习"
        )

        self.start_button.clicked.connect(
            self.start_study
        )

        self.pause_button = QPushButton(
            "暂停学习"
        )

        self.pause_button.clicked.connect(
            self.pause_or_resume
        )

        self.finish_button = QPushButton(
            "结束学习"
        )

        self.finish_button.clicked.connect(
            self.finish_study
        )

        controls.addWidget(
            self.start_button
        )

        controls.addWidget(
            self.pause_button
        )

        controls.addWidget(
            self.finish_button
        )

        layout.addLayout(controls)

        reminder_group = QGroupBox(
            "下一次学习提醒"
        )

        reminder_layout = QGridLayout(
            reminder_group
        )

        reminder_items = [
            "encourage",
            "water",
            "break",
            "stretch",
            "couple_break"
        ]

        for row, event in enumerate(
            reminder_items
        ):
            label = QLabel("--:--:--")

            label.setAlignment(
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
            )

            reminder_layout.addWidget(
                QLabel(EVENT_NAMES[event]),
                row,
                0
            )

            reminder_layout.addWidget(
                label,
                row,
                1
            )

            self.reminder_labels[event] = label

        layout.addWidget(reminder_group)

        love_group = QGroupBox(
            "一二布布陪着你"
        )

        love_layout = QVBoxLayout(
            love_group
        )

        bubu = QLabel(
            "布布：宝宝慢慢学，俺陪着你！"
        )

        bubu.setWordWrap(True)

        bubu.setStyleSheet(
            "color: #936746;"
        )

        dudu = QLabel(
            "一二：累了就休息一下哦 ♡"
        )

        dudu.setWordWrap(True)

        dudu.setStyleSheet(
            "color: #BC7894;"
        )

        love_layout.addWidget(bubu)
        love_layout.addWidget(dudu)

        layout.addWidget(love_group)

        layout.addStretch()

        return self.scroll_page(page)

    def create_checkbox(self, key):
        checkbox = QCheckBox(
            CHECKBOX_NAMES[key]
        )

        checkbox.toggled.connect(
            self.mark_dirty
        )

        self.checkboxes[key] = checkbox

        return checkbox

    def create_number_input(self, key):
        minimum, maximum = (
            NUMBER_SETTINGS[key]
        )

        spinbox = QSpinBox()

        spinbox.setRange(
            minimum,
            maximum
        )

        if key.endswith("_hour"):
            spinbox.setSuffix(" 时")

        else:
            spinbox.setSuffix(" 分钟")

        spinbox.valueChanged.connect(
            self.mark_dirty
        )

        self.number_inputs[key] = spinbox

        return spinbox

    def create_reminders_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(12)

        general_group = QGroupBox(
            "学习陪伴开关"
        )

        general_layout = QVBoxLayout(
            general_group
        )

        general_keys = [
            "enabled",
            "start_greeting",
            "finish_greeting",
            "respect_fullscreen"
        ]

        for key in general_keys:
            general_layout.addWidget(
                self.create_checkbox(key)
            )

        layout.addWidget(general_group)

        events_group = QGroupBox(
            "提醒内容"
        )

        events_layout = QVBoxLayout(
            events_group
        )

        event_keys = [
            "encourage_enabled",
            "water_enabled",
            "break_enabled",
            "stretch_enabled",
            "meal_enabled",
            "late_night_enabled",
            "exam_enabled",
            "couple_enabled"
        ]

        for key in event_keys:
            events_layout.addWidget(
                self.create_checkbox(key)
            )

        layout.addWidget(events_group)

        frequency_group = QGroupBox(
            "提醒频率"
        )

        frequency_layout = QGridLayout(
            frequency_group
        )

        minute_keys = [
            "encourage_minutes",
            "water_minutes",
            "break_minutes",
            "stretch_minutes",
            "couple_minutes",
            "reminder_gap_minutes"
        ]

        for row, key in enumerate(
            minute_keys
        ):
            frequency_layout.addWidget(
                QLabel(NUMBER_NAMES[key]),
                row,
                0
            )

            frequency_layout.addWidget(
                self.create_number_input(key),
                row,
                1
            )

        layout.addWidget(frequency_group)

        night_group = QGroupBox(
            "深夜休息提醒"
        )

        night_layout = QGridLayout(
            night_group
        )

        night_keys = [
            "late_night_hour",
            "deep_night_hour"
        ]

        for row, key in enumerate(
            night_keys
        ):
            night_layout.addWidget(
                QLabel(NUMBER_NAMES[key]),
                row,
                0
            )

            night_layout.addWidget(
                self.create_number_input(key),
                row,
                1
            )

        night_note = QLabel(
            "深夜提醒仅在学习期间触发，"
            "不会强制关闭电脑或学习软件。"
        )

        night_note.setWordWrap(True)

        night_layout.addWidget(
            night_note,
            2,
            0,
            1,
            2
        )

        layout.addWidget(night_group)

        layout.addStretch()

        return self.scroll_page(page)

    def create_detection_tab(self):
        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setSpacing(12)

        detection_group = QGroupBox(
            "自动学习感知"
        )

        detection_layout = QVBoxLayout(
            detection_group
        )

        detection_layout.addWidget(
            self.create_checkbox(
                "auto_detection"
            )
        )

        description = QLabel(
            "开启后，一二布布会通过当前前台窗口"
            "的标题和进程名称推测宝宝是否正在学习。"
            "\n\n"
            "支持 UCLA Bruin Learn、Canvas、"
            "Gradescope、Google Scholar、Word、"
            "OneNote 等学习平台和软件。"
        )

        description.setWordWrap(True)

        detection_layout.addWidget(
            description
        )

        self.detection_label = QLabel(
            "当前状态：尚未识别"
        )

        self.detection_label.setWordWrap(True)

        self.detection_label.setStyleSheet(
            "font-weight: bold; color: #936746;"
        )

        detection_layout.addWidget(
            self.detection_label
        )

        layout.addWidget(detection_group)

        keyword_group = QGroupBox(
            "自定义学习关键词"
        )

        keyword_layout = QVBoxLayout(
            keyword_group
        )

        keyword_note = QLabel(
            "每行填写一个关键词，例如课程名称、"
            "学校学习平台或常用学习网站的标题。"
            "\n最多支持50个关键词。"
        )

        keyword_note.setWordWrap(True)

        keyword_layout.addWidget(
            keyword_note
        )

        self.keyword_input = QPlainTextEdit()

        self.keyword_input.setPlaceholderText(
            "每行填写一个关键词"
        )

        self.keyword_input.setMinimumHeight(
            120
        )

        self.keyword_input.textChanged.connect(
            self.mark_dirty
        )

        keyword_layout.addWidget(
            self.keyword_input
        )

        layout.addWidget(keyword_group)

        privacy_group = QGroupBox(
            "隐私保护"
        )

        privacy_layout = QVBoxLayout(
            privacy_group
        )

        privacy_text = QLabel(
            "♡ 自动学习感知默认关闭。\n"
            "♡ 所有识别均在本地完成。\n"
            "♡ 不读取网页正文或浏览历史。\n"
            "♡ 不记录键盘输入。\n"
            "♡ 不进行屏幕截图。\n"
            "♡ 不保存原始窗口标题。\n"
            "♡ 不上传学习数据。\n\n"
            "自动识别可能存在误判，"
            "也可以直接使用手动学习模式。"
        )

        privacy_text.setWordWrap(True)

        privacy_layout.addWidget(
            privacy_text
        )

        layout.addWidget(privacy_group)

        layout.addStretch()

        return self.scroll_page(page)

    def mark_dirty(self, *args):
        if self.loading_settings:
            return

        self.dirty = True

        self.save_button.setEnabled(True)

        self.show_message(
            "设置尚未保存。"
        )

    def load_settings(self, settings):
        settings = validate_study_settings(
            settings
        )

        self.loading_settings = True

        try:
            for key in BOOLEAN_SETTINGS:
                self.checkboxes[key].setChecked(
                    settings[key]
                )

            for key in NUMBER_SETTINGS:
                self.number_inputs[key].setValue(
                    settings[key]
                )

            self.keyword_input.setPlainText(
                "\n".join(
                    settings["custom_keywords"]
                )
            )

        finally:
            self.loading_settings = False

        self.dirty = False

        self.save_button.setEnabled(False)

    def collect_settings(self):
        settings = {}

        for key, checkbox in (
            self.checkboxes.items()
        ):
            settings[key] = (
                checkbox.isChecked()
            )

        for key, spinbox in (
            self.number_inputs.items()
        ):
            settings[key] = spinbox.value()

        settings["custom_keywords"] = (
            self.keyword_input
            .toPlainText()
            .splitlines()
        )

        return validate_study_settings(
            settings
        )

    def save_settings(self):
        settings = self.collect_settings()

        try:
            if self.save_settings_callback:
                result = (
                    self.save_settings_callback(
                        settings
                    )
                )

                if result is False:
                    self.show_message(
                        "设置保存失败，请稍后重试。",
                        False
                    )

                    return False

            self.engine.set_settings(
                settings
            )

        except Exception:
            self.show_message(
                "设置保存失败，请稍后重试。",
                False
            )

            return False

        self.load_settings(
            self.engine.settings
        )

        if self.save_settings_callback:
            message = "学习陪伴设置已保存。"

        else:
            message = (
                "设置已应用，"
                "当前仅在本次运行期间有效。"
            )

        self.show_message(
            message,
            True
        )

        self.refresh(force=True)

        return True

    def reset_settings(self):
        answer = QMessageBox.question(
            self,
            "恢复默认设置",
            "确定恢复学习陪伴的默认设置吗？"
            "\n自动学习感知将恢复为关闭状态。",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != (
            QMessageBox.StandardButton.Yes
        ):
            return

        self.load_settings(
            default_study_settings()
        )

        self.mark_dirty()

        self.show_message(
            "已恢复默认值，点击保存设置后生效。"
        )

    def show_message(
        self,
        message,
        success=None
    ):
        self.message.setText(message)

        if success is True:
            color = "#659B78"

        elif success is False:
            color = "#C66B83"

        else:
            color = "#A18479"

        self.message.setStyleSheet(
            f"color: {color};"
        )

    def start_study(self):
        if not self.engine.start_manual():
            self.show_message(
                "暂时无法开始学习，"
                "请检查学习陪伴设置。",
                False
            )

            return

        self.show_message(
            "宝宝开始学习啦，一二布布陪着你！",
            True
        )

        self.refresh(force=True)

    def pause_or_resume(self):
        if not self.engine.manual_mode:
            return

        if self.engine.state == "paused":
            success = self.engine.resume_manual()

            message = (
                "继续学习，宝宝加油！"
            )

        else:
            success = self.engine.pause_manual()

            message = (
                "休息一下，记得喝水哦。"
            )

        if success:
            self.show_message(
                message,
                True
            )

        self.refresh(force=True)

    def finish_study(self):
        if not self.engine.finish_manual():
            return

        self.show_message(
            "今天辛苦啦，奖励宝宝一个大抱抱！",
            True
        )

        self.refresh(force=True)

    def refresh(self, force=False):
        if not force and not self.isVisible():
            return

        snapshot = self.engine.snapshot()

        state = snapshot["state"]

        manual = snapshot["manual_mode"]

        enabled = snapshot["enabled"]

        active = state in (
            "studying",
            "paused"
        )

        self.session_time.setText(
            format_duration(
                snapshot["study_seconds"]
            )
        )

        self.today_time.setText(
            format_duration(
                snapshot["today_seconds"]
            )
        )

        self.state_label.setText(
            STATE_NAMES.get(
                state,
                "未知状态"
            )
        )

        if manual:
            mode = "手动学习"

        elif active or state == "pending":
            mode = "自动学习感知"

        else:
            mode = "尚未开始"

        self.mode_label.setText(mode)

        self.count_label.setText(
            f'{snapshot["session_count"]} 次'
        )

        self.exam_label.setText(
            "已开启"
            if snapshot["exam_mode"]
            else "未开启"
        )

        self.last_event_label.setText(
            EVENT_NAMES.get(
                snapshot["last_event"],
                "暂无"
            )
        )

        self.start_button.setEnabled(
            enabled and not active
        )

        self.pause_button.setEnabled(
            enabled and manual and active
        )

        self.finish_button.setEnabled(
            enabled and manual and active
        )

        self.pause_button.setText(
            "继续学习"
            if state == "paused"
            else "暂停学习"
        )

        for event, label in (
            self.reminder_labels.items()
        ):
            seconds = snapshot[
                "next_reminders"
            ].get(event, 0)

            if not active:
                label.setText("--:--:--")

            else:
                label.setText(
                    format_duration(seconds)
                )

        detected = DETECTION_NAMES.get(
            snapshot["detected_state"],
            "尚未识别"
        )

        if not enabled:
            detected = "学习陪伴已关闭"

        elif manual:
            detected = "手动学习模式"

        elif not snapshot["auto_detection"]:
            detected = "自动感知已关闭"

        elif snapshot["fullscreen"]:
            if self.engine.settings[
                "respect_fullscreen"
            ]:
                detected = "全屏免打扰中"

        self.detection_label.setText(
            f"当前状态：{detected}"
        )

    def showEvent(self, event):
        super().showEvent(event)

        if not self.dirty:
            self.load_settings(
                self.engine.settings
            )

        self.refresh(force=True)

    def closeEvent(self, event):
        if self.dirty:
            answer = QMessageBox.question(
                self,
                "设置尚未保存",
                "是否保存修改后的学习陪伴设置？",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
                | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Yes
            )

            if answer == (
                QMessageBox.StandardButton.Cancel
            ):
                event.ignore()
                return

            if answer == (
                QMessageBox.StandardButton.Yes
            ):
                if not self.save_settings():
                    event.ignore()
                    return

            else:
                self.load_settings(
                    self.engine.settings
                )

        super().closeEvent(event)