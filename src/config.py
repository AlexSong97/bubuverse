from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ANIMATION_DIR = BASE_DIR / "assets" / "animations"

DEFAULT_SIZE = 190
SCREEN_MARGIN = 20
PET_SPACING = 10

FRAME_INTERVAL = 16
GRAVITY = 1200
MAX_FALL_SPEED = 900

MIN_WALK_SPEED = 35
MAX_WALK_SPEED = 75

MIN_WALK_TIME = 2
MAX_WALK_TIME = 6

MIN_IDLE_TIME = 2
MAX_IDLE_TIME = 8

PET_SIZES = {
    "Mini": 96,
    "Small": 128,
    "Normal": 190,
    "Large": 256
}

PET_COLORS = {
    "bubu": {
        "body": "#C99B76",
        "dark": "#936746",
        "face": "#E5BD98"
    },
    "dudu": {
        "body": "#FFF8EF",
        "dark": "#333333",
        "face": "#FFF8EF"
    }
}