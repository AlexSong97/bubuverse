import json
import os
import logging

from pathlib import Path
from copy import deepcopy


logger = logging.getLogger(__name__)


class Storage:
    def __init__(self):
        base = Path(
            os.environ.get("LOCALAPPDATA")
            or Path.home() / ".local" / "share"
        )

        self.directory = base / "Bubuverse"

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.file = self.directory / "life.json"

    def load(self, default):
        if not self.file.exists():
            return deepcopy(default)

        try:
            with self.file.open(
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            if not isinstance(data, dict):
                return deepcopy(default)

            return data

        except (OSError, ValueError):
            logger.exception(
                "Failed to load life data"
            )

            return deepcopy(default)

    def save(self, data):
        temporary = self.file.with_suffix(".tmp")

        try:
            with temporary.open(
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

                file.flush()
                os.fsync(file.fileno())

            temporary.replace(self.file)

            return True

        except OSError:
            logger.exception(
                "Failed to save life data"
            )

            return False