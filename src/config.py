from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ANIMATION_DIR = BASE_DIR / "assets" / "animations"

DEFAULT_SIZE = 190
SCREEN_MARGIN = 20
PET_SPACING = 10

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