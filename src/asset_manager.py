from PySide6.QtGui import QMovie

from src.config import ANIMATION_DIR

from src.animation_config import (
    ANIMATIONS,
    MAX_ASSET_BYTES,
    normalize_animation
)


class AssetManager:
    def __init__(self):
        self.cache = {}

    def validate(self, path):
        try:
            info = path.stat()

            signature = (
                info.st_mtime_ns,
                info.st_size
            )

            cached = self.cache.get(path)

            if cached and cached[0] == signature:
                return cached[1]

            valid = False

            if (
                path.is_file()
                and 0 < info.st_size <= MAX_ASSET_BYTES
            ):
                movie = QMovie(str(path))

                valid = (
                    movie.isValid()
                    and movie.jumpToFrame(0)
                )

            self.cache[path] = (
                signature,
                valid
            )

            return valid

        except OSError:
            self.cache.pop(path, None)
            return False

    def find(self, character, animation):
        if character not in ("bubu", "dudu"):
            return None

        animation = normalize_animation(animation)

        path = (
            ANIMATION_DIR
            / character
            / f"{animation}.gif"
        )

        if self.validate(path):
            return path

        return None

    def scan(self):
        results = {}

        for character in ("bubu", "dudu"):
            results[character] = {}

            for animation in ANIMATIONS:
                results[character][animation] = (
                    self.find(character, animation)
                    is not None
                )

        return results

    def clear(self):
        self.cache.clear()


assets = AssetManager()