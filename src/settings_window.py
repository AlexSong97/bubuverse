import psutil

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QCheckBox,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QMessageBox
)

from src.settings_config import PET_NAMES
from src.asset_manager import assets


ANIMATION_NAMES = {
    "idle": "待机",
    "walk": "行走",
    "sleep": "睡觉",
    "eat": "吃饭",
    "happy": "开心",
    "angry": "生气",
    "bath": "洗澡",
    "fall": "下落",
    "drag": "拖拽",
    "hug": "拥抱",
    "kiss": "亲吻",
    "chase": "追逐",
    "fight": "打闹",
    "comfort": "安慰",
    "reconcile": "和好"
}


GENERAL_KEYS = (
    "auto_start",
    "always_on_top",
    "environment_enabled",
    "fullscreen_enabled"
)


class SettingsWindow(QWidget):
    def __init__(self, engine):
        super().__init__()

        self.engine = engine
        self.manager = engine.manager

        self.process = psutil.Process()
        self.process.cpu_percent(None)

        self.controls = {}
        self.pet_controls = {}

        self.setWindowTitle(
            "一二布布 · 设置中心"
        )

        self.setMinimumSize(560, 540)

        self.setStyleSheet("""
            QWidget {
                background-color: #FFF8F5;
                color: #604A43;
                font-size: 14px;
                font-family: "Microsoft YaHei UI";
            }

            QGroupBox {
                background-color: #FFFFFF;
                border: 1px solid #EEDBD4;
                border-radius: 12px;
                margin-top: 16px;
                padding: 16px;
                font-weight: bold;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QLabel {
                background: transparent;
            }

            QPushButton {
                background-color: #F1D1CA;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
            }

            QPushButton:hover {
                background-color: #E9B9B0;
            }

            QPushButton:pressed {
                background-color: #DFA79D;
            }

            QPushButton:disabled {
                background-color: #E5E1DE;
                color: #999999;
            }

            QTabWidget::pane {
                border: 1px solid #EEDBD4;
                border-radius: 8px;
                background: #FFF8F5;
            }

            QTabBar::tab {
                background: #F5E7E2;
                padding: 10px 18px;
                margin-right: 3px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }

            QTabBar::tab:selected {
                background: #EFCBC3;
            }

            QSlider::groove:horizontal {
                height: 6px;
                background: #EADCD7;
                border-radius: 3px;
            }

            QSlider::sub-page:horizontal {
                background: #D99E94;
                border-radius: 3px;
            }

            QSlider::handle:horizontal {
                background: #BD8277;
                width: 16px;
                margin: -5px 0;
                border-radius: 8px;
            }
        """)

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            22, 20, 22, 20
        )

        layout.setSpacing(14)

        title = QLabel(
            "一二布布 · 设置中心"
        )

        title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        subtitle = QLabel(
            "让陪伴更符合你的生活习惯"
        )

        subtitle.setStyleSheet(
            "color: #A58B82;"
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.create_general_tab(),
            "常规"
        )

        self.tabs.addTab(
            self.create_pet_tab(),
            "宠物"
        )

        self.tabs.addTab(
            self.create_performance_tab(),
            "性能"
        )

        self.tabs.addTab(
            self.create_data_tab(),
            "存档"
        )

        layout.addWidget(self.tabs)

        buttons = QHBoxLayout()

        reset_button = QPushButton(
            "恢复默认设置"
        )

        cancel_button = QPushButton(
            "取消"
        )

        save_button = QPushButton(
            "保存设置"
        )

        save_button.setStyleSheet("""
            QPushButton {
                background: #BD8277;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background: #A97066;
            }
        """)

        reset_button.clicked.connect(
            self.reset
        )

        cancel_button.clicked.connect(
            self.close
        )

        save_button.clicked.connect(
            self.save
        )

        buttons.addWidget(reset_button)
        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

        self.monitor_timer = QTimer(self)

        self.monitor_timer.timeout.connect(
            self.update_performance
        )

        self.tabs.currentChanged.connect(
            self.update_monitor_state
        )

        self.refresh()

    def create_tab(self):
        widget = QWidget()

        layout = QVBoxLayout(widget)

        layout.setContentsMargins(
            16, 16, 16, 16
        )

        layout.setSpacing(12)

        return widget, layout

    def add_checkbox(self, layout, key, text):
        checkbox = QCheckBox(text)

        self.controls[key] = checkbox

        layout.addWidget(checkbox)

        return checkbox

    def add_slider(
        self,
        layout,
        text,
        minimum,
        maximum,
        suffix=""
    ):
        row = QHBoxLayout()

        name = QLabel(text)
        value = QLabel()

        row.addWidget(name)
        row.addStretch()
        row.addWidget(value)

        slider = QSlider(
            Qt.Orientation.Horizontal
        )

        slider.setRange(
            minimum,
            maximum
        )

        slider.valueChanged.connect(
            lambda number: value.setText(
                f"{number}{suffix}"
            )
        )

        value.setText(
            f"{slider.value()}{suffix}"
        )

        layout.addLayout(row)
        layout.addWidget(slider)

        return slider

    def create_general_tab(self):
        widget, layout = self.create_tab()

        startup_group = QGroupBox(
            "启动设置"
        )

        startup_layout = QVBoxLayout(
            startup_group
        )

        startup_checkbox = self.add_checkbox(
            startup_layout,
            "auto_start",
            "开机自动启动一二布布"
        )

        startup_checkbox.setEnabled(
            self.engine.startup.supported()
        )

        startup_description = QLabel(
            "登录 Windows 后自动启动游戏，"
            "无需手动打开，也不会弹出命令行窗口。"
        )

        startup_description.setWordWrap(True)

        startup_layout.addWidget(
            startup_description
        )

        layout.addWidget(startup_group)

        group = QGroupBox("桌面行为")

        content = QVBoxLayout(group)

        self.add_checkbox(
            content,
            "always_on_top",
            "始终显示在其他窗口上方"
        )

        self.add_checkbox(
            content,
            "environment_enabled",
            "启用桌面环境感知"
        )

        self.add_checkbox(
            content,
            "fullscreen_enabled",
            "全屏时自动隐藏宠物"
        )

        description = QLabel(
            "桌面环境感知开启后，宠物可以根据"
            "电脑使用情况调整行为，并提供休息提醒。"
        )

        description.setWordWrap(True)

        content.addWidget(description)

        layout.addWidget(group)
        layout.addStretch()

        return widget

    def create_pet_tab(self):
        widget, layout = self.create_tab()

        for character, name in PET_NAMES.items():
            group = QGroupBox(name)

            content = QVBoxLayout(group)

            slider = self.add_slider(
                content,
                "宠物大小",
                96,
                256,
                " px"
            )

            self.pet_controls[character] = slider

            content.addWidget(
                QLabel("推荐默认大小：190 px")
            )

            layout.addWidget(group)

        layout.addStretch()

        return widget

    def create_performance_tab(self):
        widget, layout = self.create_tab()

        group = QGroupBox(
            "实时性能监控"
        )

        content = QVBoxLayout(group)

        self.cpu_label = QLabel(
            "CPU 占用率：--"
        )

        self.memory_label = QLabel(
            "内存占用：--"
        )

        self.cpu_label.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        self.memory_label.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        content.addWidget(self.cpu_label)
        content.addWidget(self.memory_label)

        description = QLabel(
            "此处仅统计 Bubuverse 游戏进程。"
            "离开此页面后自动停止监控。"
        )

        description.setWordWrap(True)

        content.addWidget(description)

        layout.addWidget(group)
        layout.addStretch()

        return widget

    def create_data_tab(self):
        widget, layout = self.create_tab()

        group = QGroupBox(
            "本地存档管理"
        )

        content = QVBoxLayout(group)

        actions = (
            ("立即保存游戏", self.save_game),
            ("创建存档备份", self.create_backup),
            ("查看存档状态", self.database_status),
            ("打开存档文件夹", self.open_save_folder),
            ("检测动画素材", self.scan_assets),
            ("重新加载动画素材", self.reload_assets)
        )

        for text, callback in actions:
            button = QPushButton(text)

            button.clicked.connect(callback)

            content.addWidget(button)

        layout.addWidget(group)
        layout.addStretch()

        return widget

    def refresh(self):
        settings = self.engine.snapshot()

        for key in GENERAL_KEYS:
            self.controls[key].setChecked(
                settings[key]
            )

        for character, slider in self.pet_controls.items():
            slider.setValue(
                settings["pets"][character]["size"]
            )

    def collect_settings(self):
        settings = self.engine.snapshot()

        for key in GENERAL_KEYS:
            settings[key] = (
                self.controls[key].isChecked()
            )

        for character, slider in self.pet_controls.items():
            settings["pets"][character]["size"] = (
                slider.value()
            )

        return settings

    def show_message(
        self,
        title,
        message,
        warning=False
    ):
        box = QMessageBox(self)

        box.setWindowTitle(title)

        box.setTextFormat(
            Qt.TextFormat.PlainText
        )

        box.setText(message)

        if warning:
            box.setIcon(
                QMessageBox.Icon.Warning
            )

        else:
            box.setIcon(
                QMessageBox.Icon.Information
            )

        box.addButton(
            "确定",
            QMessageBox.ButtonRole.AcceptRole
        )

        box.exec()

    def save(self):
        settings = self.collect_settings()

        if self.engine.save(settings):
            self.show_message(
                "保存成功",
                "设置已保存并生效。"
            )

            self.close()

        else:
            message = (
                self.engine.last_error
                or "无法保存设置。"
            )

            self.show_message(
                "保存失败",
                message,
                True
            )

    def reset(self):
        box = QMessageBox(self)

        box.setWindowTitle(
            "恢复默认设置"
        )

        box.setText(
            "确定恢复默认设置吗？\n"
            "开机自启动将关闭。\n"
            "金币、等级、收藏和其他游戏进度不会被删除。"
        )

        box.setIcon(
            QMessageBox.Icon.Question
        )

        confirm = box.addButton(
            "确定",
            QMessageBox.ButtonRole.AcceptRole
        )

        cancel = box.addButton(
            "取消",
            QMessageBox.ButtonRole.RejectRole
        )

        box.setDefaultButton(cancel)

        box.exec()

        if box.clickedButton() != confirm:
            return

        if self.engine.reset():
            self.refresh()

            self.show_message(
                "恢复成功",
                "已恢复默认设置。"
            )

        else:
            self.show_message(
                "恢复失败",
                self.engine.last_error
                or "无法保存默认设置。",
                True
            )

    def save_game(self):
        self.manager.save_now()

    def create_backup(self):
        self.manager.create_backup()

    def database_status(self):
        self.manager.show_database_status()

    def open_save_folder(self):
        directory = (
            self.manager.life.storage.directory
        )

        success = QDesktopServices.openUrl(
            QUrl.fromLocalFile(
                str(directory)
            )
        )

        if not success:
            self.show_message(
                "打开失败",
                "无法打开存档文件夹。",
                True
            )

    def scan_assets(self):
        assets.clear()

        results = assets.scan()

        lines = []
        available = 0
        total = 0

        for character, animations in results.items():
            name = PET_NAMES.get(
                character,
                character
            )

            lines.append(
                f"\n{name}："
            )

            for animation, exists in animations.items():
                total += 1

                animation_name = ANIMATION_NAMES.get(
                    animation,
                    animation
                )

                if exists:
                    available += 1

                    status = "已加载动画"

                else:
                    status = "程序绘制"

                lines.append(
                    f"{animation_name}：{status}"
                )

        message = (
            f"可用素材：{available}/{total}\n"
            + "\n".join(lines)
        )

        self.show_message(
            "动画素材检测",
            message
        )

    def reload_assets(self):
        for pet in self.manager.pets:
            pet.reload_animation_assets()

        self.show_message(
            "加载成功",
            "角色动画资源已重新加载。"
        )

    def update_performance(self):
        cpu = self.process.cpu_percent(None)

        memory = (
            self.process.memory_info().rss
            / 1024
            / 1024
        )

        self.cpu_label.setText(
            f"CPU 占用率：{cpu:.1f}%"
        )

        self.memory_label.setText(
            f"内存占用：{memory:.1f} MB"
        )

    def update_monitor_state(self, index):
        if index == 2 and self.isVisible():
            self.process.cpu_percent(None)

            self.monitor_timer.start(1000)

        else:
            self.monitor_timer.stop()

    def showEvent(self, event):
        super().showEvent(event)

        self.update_monitor_state(
            self.tabs.currentIndex()
        )

    def hideEvent(self, event):
        self.monitor_timer.stop()

        super().hideEvent(event)

    def closeEvent(self, event):
        self.monitor_timer.stop()

        super().closeEvent(event)