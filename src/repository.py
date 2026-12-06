import json

from datetime import datetime, timezone


class GameRepository:
    def __init__(self, database):
        self.database = database

    def load(self):
        connection = self.database.connect()

        try:
            rows = connection.execute("""
                SELECT key, value
                FROM game_state
            """).fetchall()

            return {
                row["key"]: json.loads(row["value"])
                for row in rows
            }

        finally:
            connection.close()

    def initialized(self):
        connection = self.database.connect()

        try:
            row = connection.execute("""
                SELECT value
                FROM metadata
                WHERE key = ?
            """, ("initialized",)).fetchone()

            return (
                row is not None
                and row["value"] == "1"
            )

        finally:
            connection.close()

    def save(self, data):
        if not isinstance(data, dict):
            raise ValueError(
                "Game data must be a dictionary"
            )

        timestamp = datetime.now(
            timezone.utc
        ).isoformat()

        records = [
            (
                key,
                json.dumps(
                    value,
                    ensure_ascii=False,
                    allow_nan=False
                ),
                timestamp
            )
            for key, value in data.items()
        ]

        with self.database.transaction() as connection:
            connection.execute(
                "DELETE FROM game_state"
            )

            connection.executemany("""
                INSERT INTO game_state (
                    key,
                    value,
                    updated_at
                )
                VALUES (?, ?, ?)
            """, records)

            connection.execute("""
                INSERT INTO metadata (
                    key,
                    value
                )
                VALUES (?, ?)
                ON CONFLICT(key)
                DO UPDATE SET value = excluded.value
            """, ("initialized", "1"))

    def last_saved(self):
        connection = self.database.connect()

        try:
            row = connection.execute("""
                SELECT MAX(updated_at)
                FROM game_state
            """).fetchone()

            return row[0]

        finally:
            connection.close()