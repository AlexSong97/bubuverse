from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from src.love_manager import LovePetManager
from src.persistence import PersistenceEngine


class PersistencePetManager(LovePetManager):
    def __init__(self):
        super().__init__()

        self.persistence = None

    def start(self):
        super().start()

        self.persistence = PersistenceEngine(
            self.life,
            self.interaction
        )

        if self.tray_menu is not None:
            menu = self.tray_menu.addMenu(
                "Data Management"
            )

            menu.addAction(
                "Save Now",
                self.save_now
            )

            menu.addAction(
                "Create Backup",
                self.create_backup
            )

            menu.addAction(
                "Database Status",
                self.show_database_status
            )

            menu.addAction(
                "Open Save Folder",
                self.open_save_folder
            )

            for action in self.tray_menu.actions():
                if action.text() == "Exit Bubuverse":
                    self.tray_menu.insertMenu(
                        action,
                        menu
                    )

                    break

    def save_now(self):
        if self.persistence.save_now():
            self.show_message(
                "保存成功",
                "游戏进度已成功保存。"
            )

        else:
            self.show_message(
                "保存失败",
                "无法保存游戏进度，请检查存档状态。",
                True
            )

    def create_backup(self):
        try:
            path = self.persistence.backup_now()

            if not path:
                raise RuntimeError(
                    "无法创建存档备份。"
                )

            self.show_message(
                "备份成功",
                f"存档备份已创建：\n\n{path}"
            )

        except Exception as error:
            self.show_message(
                "备份失败",
                f"无法创建存档备份。\n\n{error}",
                True
            )

    def show_database_status(self):
        try:
            stats = self.persistence.snapshot()

            last_saved = (
                stats["last_saved"]
                or "尚未保存"
            )

            last_error = (
                stats["last_error"]
                or "无"
            )

            offline_seconds = (
                stats["offline_seconds"]
            )

            hours, remaining = divmod(
                offline_seconds,
                3600
            )

            minutes, seconds = divmod(
                remaining,
                60
            )

            message = (
                f"数据库位置：\n"
                f"{stats['database']}\n\n"
                f"最后保存时间：\n"
                f"{last_saved}\n\n"
                f"存档备份数量："
                f"{stats['backups']} 个\n"
                f"离线恢复时间："
                f"{hours} 小时 "
                f"{minutes} 分钟 "
                f"{seconds} 秒\n"
                f"最近错误：{last_error}"
            )

            self.show_message(
                "一二布布 · 存档状态",
                message
            )

        except Exception as error:
            self.show_message(
                "存档读取失败",
                f"无法读取存档状态。\n\n{error}",
                True
            )

    def open_save_folder(self):
        directory = self.life.storage.directory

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

    def shutdown(self):
        if self.shutting_down:
            return

        if self.persistence is not None:
            self.persistence.stop()

        super().shutdown()