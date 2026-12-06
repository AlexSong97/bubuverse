import sqlite3

from contextlib import contextmanager


SCHEMA_VERSION = 1


class Database:
    def __init__(self, path):
        self.path = path

        self.initialize()

    def connect(self):
        connection = sqlite3.connect(
            str(self.path),
            timeout=5
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        connection.execute(
            "PRAGMA busy_timeout = 5000"
        )

        return connection

    @contextmanager
    def transaction(self):
        connection = self.connect()

        try:
            connection.execute(
                "BEGIN IMMEDIATE"
            )

            yield connection

            connection.commit()

        except Exception:
            connection.rollback()

            raise

        finally:
            connection.close()

    def initialize(self):
        with self.transaction() as connection:
            version = connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            if version > SCHEMA_VERSION:
                raise RuntimeError(
                    "Unsupported database version"
                )

            if version == 0:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS game_state (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                """)

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS metadata (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                """)

                connection.execute(
                    "PRAGMA user_version = 1"
                )

    def integrity_check(self):
        connection = self.connect()

        try:
            result = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            return result == "ok"

        finally:
            connection.close()