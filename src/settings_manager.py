from src.growth_manager import GrowthPetManager
from src.settings import SettingsEngine
from src.settings_window import SettingsWindow


class SettingsPetManager(GrowthPetManager):
    def __init__(self):
        super().__init__()

        self.settings = None
        self.settings_window = None

    def start(self):
        super().start()

        self.settings = SettingsEngine(self)

        for pet in self.pets:
            self.add_shortcut(
                pet,
                "Ctrl+S",
                self.show_settings_window
            )

        if self.tray_menu is not None:
            actions = self.tray_menu.actions()

            settings_action = self.tray_menu.addAction(
                "设置中心"
            )

            settings_action.triggered.connect(
                self.show_settings_window
            )

            for action in actions:
                if action.text() == "Exit Bubuverse":
                    self.tray_menu.insertAction(
                        action,
                        settings_action
                    )

                    break

            self.translate_menu(self.tray_menu)

    def translate_menu(self, menu):
        labels = {
            "Bubuverse": "一二布布",
            "Pet Care": "宠物照顾",
            "My Home": "我的小家",
            "Mini Games": "休闲小游戏",
            "Our Universe": "我们的小宇宙",
            "Our Growth": "成长日记",
            "Relationship": "亲密关系",
            "Environment Status": "桌面环境状态",
            "Environment Awareness": "桌面环境感知",
            "Fullscreen Do Not Disturb": "全屏免打扰",
            "Data Management": "存档管理",
            "Save Now": "立即保存",
            "Create Backup": "创建备份",
            "Database Status": "存档状态",
            "Open Save Folder": "打开存档文件夹",
            "Exit Bubuverse": "退出游戏"
        }

        for action in menu.actions():
            text = action.text()

            if text in labels:
                action.setText(labels[text])

            if action.menu() is not None:
                self.translate_menu(
                    action.menu()
                )

    def show_settings_window(self):
        if self.settings is None:
            return

        if self.settings_window is None:
            self.settings_window = SettingsWindow(
                self.settings
            )

        self.settings.sync_runtime()

        self.settings_window.refresh()

        self.settings_window.showNormal()

        self.settings_window.raise_()

        self.settings_window.activateWindow()

    def toggle_environment(self):
        super().toggle_environment()

        if self.settings is not None:
            self.settings.sync_runtime()
            self.life.save()

    def toggle_fullscreen(self):
        super().toggle_fullscreen()

        if self.settings is not None:
            self.settings.sync_runtime()
            self.life.save()

    def shutdown(self):
        if self.shutting_down:
            return

        if self.settings is not None:
            self.settings.sync_runtime()

        if self.settings_window is not None:
            self.settings_window.close()

        super().shutdown()