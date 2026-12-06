from PySide6.QtCore import QUrl

from PySide6.QtGui import QDesktopServices

from PySide6.QtWidgets import QMessageBox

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
            QMessageBox.information(
                None,
                "Bubuverse",
                "Game data saved successfully."
            )

        else:
            QMessageBox.warning(
                None,
                "Bubuverse",
                "Unable to save game data."
            )

    def create_backup(self):
        try:
            path = (
                self.persistence.backup_now()
            )

            QMessageBox.information(
                None,
                "Backup Created",
                f"Backup saved:\n{path}"
            )

        except Exception as error:
            QMessageBox.warning(
                None,
                "Backup Failed",
                str(error)
            )

    def show_database_status(self):
        try:
            stats = self.persistence.snapshot()

            message = (
                f"Database:\n"
                f"{stats['database']}\n\n"
                f"Last Saved: "
                f"{stats['last_saved']}\n"
                f"Backups: "
                f"{stats['backups']}\n"
                f"Offline Recovery: "
                f"{stats['offline_seconds']} seconds\n"
                f"Last Error: "
                f"{stats['last_error'] or 'None'}"
            )

            QMessageBox.information(
                None,
                "Database Status",
                message
            )

        except Exception as error:
            QMessageBox.warning(
                None,
                "Database Error",
                str(error)
            )

    def open_save_folder(self):
        directory = (
            self.life.storage.directory
        )

        QDesktopServices.openUrl(
            QUrl.fromLocalFile(
                str(directory)
            )
        )

    def shutdown(self):
        if self.shutting_down:
            return

        if self.persistence is not None:
            self.persistence.stop()

        super().shutdown()