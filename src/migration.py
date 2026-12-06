import json
import logging

from copy import deepcopy


logger = logging.getLogger(__name__)


class Migration:
    def __init__(self, repository, legacy_file):
        self.repository = repository

        self.legacy_file = legacy_file

    def run(self, default):
        if self.repository.initialized():
            return self.repository.load()

        if not self.legacy_file.exists():
            data = deepcopy(default)

            self.repository.save(data)

            logger.info(
                "Initialized new SQLite save"
            )

            return data

        with self.legacy_file.open(
            "r",
            encoding="utf-8-sig"
        ) as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError(
                "Invalid legacy save format"
            )

        self.repository.save(data)

        logger.info(
            "Legacy JSON migration completed"
        )

        return data