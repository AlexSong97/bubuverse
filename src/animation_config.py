ANIMATION_FPS = 24

ANIMATION_INTERVAL = 1000 // ANIMATION_FPS

MAX_ASSET_BYTES = 2 * 1024 * 1024

ANIMATIONS = (
    "idle",
    "walk",
    "sleep",
    "eat",
    "happy",
    "angry",
    "bath",
    "fall",
    "drag",
    "hug",
    "kiss",
    "chase",
    "fight",
    "comfort",
    "reconcile"
)

ANIMATION_ALIASES = {
    "normal": "idle",
    "walking": "walk",
    "sleeping": "sleep",
    "eating": "eat",
    "bathing": "bath",
    "falling": "fall",
    "dragging": "drag"
}


def normalize_animation(name):
    name = ANIMATION_ALIASES.get(name, name)

    if name not in ANIMATIONS:
        return "idle"

    return name