from PySide6.QtGui import QMovie

from src.config import ANIMATION_DIR
from src.animation_config import MAX_ASSET_BYTES


COUPLE_ANIMATION_DIR = ANIMATION_DIR / "couple"

COUPLE_ANIMATIONS = (
    "hug",
    "kiss",
    "cuddle",
    "hold_hands",
    "head_pat",
    "cheek_kiss",
    "carry",
    "piggyback",
    "heart",
    "cling",
    "chase",
    "fight",
    "slap",
    "tickle",
    "prank",
    "stinky_feet",
    "stinky_socks",
    "food_steal",
    "tease",
    "pillow_fight",
    "comfort",
    "apologize",
    "reconcile",
    "jealous",
    "ignore",
    "cry_hug",
    "beg",
    "cheer_up",
    "eat_together",
    "cook_together",
    "sleep_together",
    "walk_together",
    "bath_together",
    "watch_tv",
    "shopping",
    "cleaning",
    "dance",
    "gift",
    "flowers",
    "goodnight"
)


COUPLE_FALLBACKS = {
    "hug": ("cuddle", "cling"),
    "kiss": ("cheek_kiss", "goodnight"),
    "cuddle": ("hug", "cling"),
    "hold_hands": ("walk_together", "hug"),
    "head_pat": ("comfort", "hug"),
    "cheek_kiss": ("kiss", "hug"),
    "carry": ("piggyback", "hug"),
    "piggyback": ("carry", "hug"),
    "heart": ("kiss", "hug"),
    "cling": ("cuddle", "hug"),
    "chase": ("tease", "prank"),
    "fight": ("pillow_fight", "slap"),
    "slap": ("fight", "tease"),
    "tickle": ("tease", "prank"),
    "prank": ("tease", "chase"),
    "stinky_feet": ("stinky_socks", "tease"),
    "stinky_socks": ("stinky_feet", "tease"),
    "food_steal": ("eat_together", "tease"),
    "tease": ("prank", "tickle"),
    "pillow_fight": ("fight", "chase"),
    "comfort": ("cry_hug", "hug"),
    "apologize": ("beg", "reconcile"),
    "reconcile": ("apologize", "hug"),
    "jealous": ("ignore", "beg"),
    "ignore": ("jealous", "fight"),
    "cry_hug": ("comfort", "hug"),
    "beg": ("apologize", "comfort"),
    "cheer_up": ("comfort", "head_pat"),
    "eat_together": ("cook_together",),
    "cook_together": ("eat_together",),
    "sleep_together": ("goodnight", "cuddle"),
    "walk_together": ("hold_hands",),
    "bath_together": ("cleaning",),
    "watch_tv": ("cuddle",),
    "shopping": ("walk_together", "gift"),
    "cleaning": ("bath_together",),
    "dance": ("heart", "hold_hands"),
    "gift": ("flowers", "heart"),
    "flowers": ("gift", "heart"),
    "goodnight": ("sleep_together", "kiss")
}


class CoupleAssetManager:
    def __init__(self):
        self.directory = COUPLE_ANIMATION_DIR
        self.cache = {}

    def get_path(self, animation):
        if animation not in COUPLE_ANIMATIONS:
            return None

        return self.directory / f"{animation}.gif"

    def create_result(self, animation):
        return {
            "animation": animation,
            "path": None,
            "valid": False,
            "reason": None,
            "size_bytes": 0,
            "width": 0,
            "height": 0,
            "frames": 0,
            "first_delay_ms": 0
        }

    def inspect(self, animation):
        result = self.create_result(animation)

        path = self.get_path(animation)

        if path is None:
            result["reason"] = "unknown_animation"
            return result

        result["path"] = str(path)

        try:
            if not path.is_file():
                self.cache.pop(animation, None)
                result["reason"] = "missing"
                return result

            info = path.stat()

        except OSError:
            self.cache.pop(animation, None)
            result["reason"] = "file_error"
            return result

        signature = (
            info.st_mtime_ns,
            info.st_size
        )

        cached = self.cache.get(animation)

        if cached is not None:
            if cached[0] == signature:
                return dict(cached[1])

        result["size_bytes"] = info.st_size

        if info.st_size <= 0:
            result["reason"] = "empty_file"

        elif info.st_size > MAX_ASSET_BYTES:
            result["reason"] = "oversized"

        else:
            self.inspect_movie(path, result)

        self.cache[animation] = (
            signature,
            dict(result)
        )

        return result

    def inspect_movie(self, path, result):
        movie = QMovie(str(path))

        movie.setCacheMode(
            QMovie.CacheMode.CacheNone
        )

        try:
            if not movie.isValid():
                result["reason"] = "invalid_gif"
                return

            if not movie.jumpToFrame(0):
                result["reason"] = "frame_error"
                return

            image = movie.currentImage()

            if image.isNull():
                result["reason"] = "empty_frame"
                return

            result["width"] = image.width()
            result["height"] = image.height()

            result["frames"] = movie.frameCount()

            result["first_delay_ms"] = (
                movie.nextFrameDelay()
            )

            if result["frames"] == 1:
                result["reason"] = "static_image"
                return

            if result["frames"] <= 0:
                if not movie.jumpToNextFrame():
                    result["reason"] = "static_or_invalid"
                    return

            result["valid"] = True
            result["reason"] = "ready"

        finally:
            movie.stop()

    def find(self, animation, allow_fallback=True):
        if animation not in COUPLE_ANIMATIONS:
            return None

        candidates = [animation]

        if allow_fallback:
            candidates.extend(
                COUPLE_FALLBACKS.get(
                    animation,
                    ()
                )
            )

        for candidate in candidates:
            result = self.inspect(candidate)

            if result["valid"]:
                return self.get_path(candidate)

        return None

    def available(self, animation):
        return self.inspect(animation)["valid"]

    def scan(self):
        return {
            animation: self.inspect(animation)
            for animation in COUPLE_ANIMATIONS
        }

    def summary(self):
        results = self.scan()

        valid = []
        missing = []
        oversized = []
        invalid = []

        total_bytes = 0

        for name, result in results.items():
            total_bytes += result["size_bytes"]

            if result["valid"]:
                valid.append(name)

            elif result["reason"] == "missing":
                missing.append(name)

            elif result["reason"] == "oversized":
                oversized.append(name)

            else:
                invalid.append(name)

        return {
            "expected": len(COUPLE_ANIMATIONS),
            "available": len(valid),
            "valid": valid,
            "missing": missing,
            "oversized": oversized,
            "invalid": invalid,
            "total_bytes": total_bytes
        }

    def clear(self):
        self.cache.clear()


couple_assets = CoupleAssetManager()
