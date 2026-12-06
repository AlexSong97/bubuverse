import sys
import argparse
import logging

from PySide6.QtCore import QLockFile

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox
)

from src.storage import (
    Storage,
    get_data_directory
)

from src.persistence_manager import (
    PersistencePetManager
)


def main():
    parser = argparse.ArgumentParser(
        description="Bubuverse Desktop Pets"
    )

    parser.add_argument(
        "--restore",
        metavar="BACKUP",
        help="Restore a database backup"
    )

    parser.add_argument(
        "--list-backups",
        action="store_true",
        help="List available database backups"
    )

    args = parser.parse_args()

    app = QApplication(
        [sys.argv[0]]
    )

    app.setApplicationName(
        "Bubuverse"
    )

    directory = get_data_directory()

    lock = QLockFile(
        str(directory / "bubuverse.lock")
    )

    lock.setStaleLockTime(0)

    if not lock.tryLock(100):
        QMessageBox.warning(
            None,
            "Bubuverse",
            "Bubuverse is already running "
            "or the save folder is locked."
        )

        return 1

    try:
        if args.list_backups:
            storage = Storage()

            for path in storage.list_backups():
                print(path.name)

            return 0

        if args.restore:
            storage = Storage()

            storage.restore_backup(
                args.restore
            )

            print(
                "Database restored successfully."
            )

            return 0

        manager = PersistencePetManager()

        manager.start()

        return app.exec()

    except Exception as error:
        logging.exception(
            "Bubuverse startup failed"
        )

        QMessageBox.critical(
            None,
            "Bubuverse Error",
            str(error)
        )

        return 1

    finally:
        lock.unlock()


if __name__ == "__main__":
    sys.exit(main())