import math
import logging
import time

from datetime import datetime, timezone

from PySide6.QtCore import QObject, QTimer


logger = logging.getLogger(__name__)


BACKUP_INTERVAL = 600

MAX_OFFLINE_SECONDS = 8 * 60 * 60

OFFLINE_ENERGY_RATE = 0.05

STAT_FIELDS = (
    "hunger",
    "mood",
    "energy",
    "affection"
)


class PersistenceEngine(QObject):
    def __init__(self, life, interaction):
        super().__init__()

        self.life = life

        self.interaction = interaction

        self.storage = life.storage

        self.last_backup = time.monotonic()

        self.offline_seconds = 0

        self.restore_runtime()

        self.storage.set_runtime_provider(
            self.capture_runtime
        )

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.update
        )

        self.timer.start(10000)

    def number(self, value, default):
        if type(value) not in (int, float):
            return default

        if not math.isfinite(value):
            return default

        return value

    def capture_runtime(self):
        pets = {}

        for pet in self.life.pets:
            stats = pet.behavior.stats

            pets[pet.character] = {
                field: getattr(stats, field)
                for field in STAT_FIELDS
            }

            pets[pet.character]["size"] = (
                pet.pet_size
            )

        return {
            "saved_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "pets": pets,

            "relationship": {
                "affection": (
                    self.interaction.affection
                ),
                "interaction_count": (
                    self.interaction.interaction_count
                )
            }
        }

    def calculate_offline_time(self, saved_at):
        if not isinstance(saved_at, str):
            return 0

        try:
            previous = datetime.fromisoformat(
                saved_at
            )

            if previous.tzinfo is None:
                return 0

            now = datetime.now(
                timezone.utc
            )

            elapsed = (
                now - previous
            ).total_seconds()

            return max(
                0,
                min(
                    elapsed,
                    MAX_OFFLINE_SECONDS
                )
            )

        except (ValueError, OverflowError):
            return 0

    def restore_runtime(self):
        runtime = self.life.data.get(
            "runtime",
            {}
        )

        if not isinstance(runtime, dict):
            return

        self.offline_seconds = (
            self.calculate_offline_time(
                runtime.get("saved_at")
            )
        )

        pets = runtime.get("pets", {})

        if not isinstance(pets, dict):
            pets = {}

        for pet in self.life.pets:
            saved = pets.get(
                pet.character,
                {}
            )

            if not isinstance(saved, dict):
                continue

            stats = pet.behavior.stats

            for field in STAT_FIELDS:
                default = getattr(
                    stats,
                    field
                )

                value = self.number(
                    saved.get(field),
                    default
                )

                setattr(
                    stats,
                    field,
                    stats.clamp(value)
                )

            if "energy" in saved:
                stats.energy = stats.clamp(
                    stats.energy
                    + self.offline_seconds
                    * OFFLINE_ENERGY_RATE
                )

            size = saved.get("size")

            if (
                type(size) is int
                and 96 <= size <= 256
            ):
                pet.resize_pet(size)

        relationship = runtime.get(
            "relationship",
            {}
        )

        if isinstance(relationship, dict):
            affection = self.number(
                relationship.get("affection"),
                0
            )

            count = self.number(
                relationship.get(
                    "interaction_count"
                ),
                0
            )

            self.interaction.affection = int(
                max(
                    0,
                    min(100, affection)
                )
            )

            self.interaction.interaction_count = int(
                max(0, count)
            )

    def save_now(self):
        return self.life.save()

    def backup_now(self):
        if not self.save_now():
            raise RuntimeError(
                "Unable to save current data"
            )

        path = self.storage.create_backup()

        self.last_backup = time.monotonic()

        return path

    def update(self):
        now = time.monotonic()

        if (
            now - self.last_backup
            < BACKUP_INTERVAL
        ):
            return

        self.last_backup = now

        try:
            self.backup_now()

        except Exception:
            logger.exception(
                "Automatic backup failed"
            )

    def snapshot(self):
        return {
            "database": str(
                self.storage.file
            ),

            "last_saved": (
                self.storage.last_saved()
            ),

            "backups": len(
                self.storage.list_backups()
            ),

            "offline_seconds": int(
                self.offline_seconds
            ),

            "last_error": (
                self.storage.last_error
            )
        }

    def stop(self):
        self.timer.stop()