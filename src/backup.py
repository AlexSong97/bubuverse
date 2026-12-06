import sqlite3
import os

from datetime import datetime
from pathlib import Path


class BackupManager:
    def __init__(self, database, directory):
        self.database = database

        self.directory = Path(directory)

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.max_backups = 10

    def create(self):
        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        destination = (
            self.directory
            / f"backup_{timestamp}.db"
        )

        temporary = destination.with_suffix(
            ".tmp"
        )

        source = self.database.connect()

        target = None

        try:
            target = sqlite3.connect(
                str(temporary)
            )

            source.backup(target)

            result = target.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if result != "ok":
                raise RuntimeError(
                    "Backup integrity check failed"
                )

            target.close()

            target = None

            os.replace(
                temporary,
                destination
            )

        finally:
            source.close()

            if target is not None:
                target.close()

            if temporary.exists():
                temporary.unlink()

        self.rotate()

        return destination

    def list_backups(self):
        return sorted(
            self.directory.glob("backup_*.db"),
            reverse=True
        )

    def rotate(self):
        backups = self.list_backups()

        for path in backups[self.max_backups:]:
            path.unlink()

    def restore(self, filename):
        root = self.directory.resolve()

        path = (
            root / filename
        ).resolve()

        if path.parent != root:
            raise ValueError(
                "Invalid backup path"
            )

        if path.suffix != ".db":
            raise ValueError(
                "Invalid backup format"
            )

        if not path.is_file():
            raise FileNotFoundError(
                "Backup not found"
            )

        source = sqlite3.connect(
            path.as_uri() + "?mode=ro",
            uri=True
        )

        target = None

        try:
            result = source.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if result != "ok":
                raise RuntimeError(
                    "Backup is corrupted"
                )

            version = source.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            if version != 1:
                raise RuntimeError(
                    "Unsupported backup version"
                )

            initialized = source.execute("""
                SELECT value
                FROM metadata
                WHERE key = 'initialized'
            """).fetchone()

            if (
                initialized is None
                or initialized[0] != "1"
            ):
                raise RuntimeError(
                    "Invalid backup data"
                )

            source.execute("""
                SELECT key, value, updated_at
                FROM game_state
                LIMIT 1
            """).fetchall()

            self.create()

            target = self.database.connect()

            source.backup(target)

        finally:
            source.close()

            if target is not None:
                target.close()