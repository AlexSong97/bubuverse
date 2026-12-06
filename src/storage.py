import os
import logging
import sqlite3

from pathlib import Path
from copy import deepcopy

from src.database import Database
from src.repository import GameRepository
from src.migration import Migration
from src.backup import BackupManager


logger = logging.getLogger(__name__)


def get_data_directory():
    base = Path(
        os.environ.get("LOCALAPPDATA")
        or Path.home() / ".local" / "share"
    )

    directory = base / "Bubuverse"

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    return directory


class Storage:
    def __init__(self, directory=None):
        if directory is None:
            self.directory = get_data_directory()

        else:
            self.directory = Path(directory)

            self.directory.mkdir(
                parents=True,
                exist_ok=True
            )

        self.legacy_file = (
            self.directory / "life.json"
        )

        self.file = (
            self.directory / "bubuverse.db"
        )

        self.database = Database(
            self.file
        )

        self.repository = GameRepository(
            self.database
        )

        self.migration = Migration(
            self.repository,
            self.legacy_file
        )

        self.backups = BackupManager(
            self.database,
            self.directory / "backups"
        )

        self.runtime_provider = None

        self.last_error = ""

    def load(self, default):
        self.last_error = ""

        try:
            if not self.database.integrity_check():
                raise RuntimeError(
                    "Database integrity check failed"
                )

            return self.migration.run(
                default
            )

        except (
            OSError,
            ValueError,
            RuntimeError,
            sqlite3.Error
        ) as error:
            self.last_error = str(error)

            logger.exception(
                "Failed to load game data"
            )

            raise

    def save(self, data):
        self.last_error = ""

        try:
            snapshot = deepcopy(data)

            if self.runtime_provider is not None:
                snapshot["runtime"] = (
                    self.runtime_provider()
                )

            self.repository.save(
                snapshot
            )

            return True

        except (
            OSError,
            ValueError,
            TypeError,
            RuntimeError,
            sqlite3.Error
        ) as error:
            self.last_error = str(error)

            logger.exception(
                "Failed to save game data"
            )

            return False

    def set_runtime_provider(self, provider):
        self.runtime_provider = provider

    def create_backup(self):
        return self.backups.create()

    def list_backups(self):
        return self.backups.list_backups()

    def restore_backup(self, filename):
        self.backups.restore(filename)

    def last_saved(self):
        return self.repository.last_saved()