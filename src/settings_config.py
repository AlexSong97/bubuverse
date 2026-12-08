from copy import deepcopy


DEFAULT_SETTINGS = {
    "always_on_top": True,
    "remember_position": True,
    "environment_enabled": True,
    "fullscreen_enabled": True,
    "fps": 30,
    "low_power": False,
    "movement_speed": 100,
    "auto_start": False,
    "pets": {
        "bubu": {
            "visible": True,
            "size": 190
        },
        "dudu": {
            "visible": True,
            "size": 190
        }
    }
}


FPS_OPTIONS = (15, 24, 30, 60)

PET_NAMES = {
    "bubu": "布布",
    "dudu": "一二"
}


def default_settings():
    return deepcopy(DEFAULT_SETTINGS)


def validate_settings(raw):
    result = default_settings()

    if not isinstance(raw, dict):
        return result

    boolean_fields = (
        "always_on_top",
        "remember_position",
        "environment_enabled",
        "fullscreen_enabled",
        "low_power",
        "auto_start"
    )

    for field in boolean_fields:
        value = raw.get(field)

        if type(value) is bool:
            result[field] = value

    speed = raw.get("movement_speed")

    if type(speed) is int:
        result["movement_speed"] = max(
            25, min(200, speed)
        )

    fps = raw.get("fps")

    if type(fps) is int and fps in FPS_OPTIONS:
        result["fps"] = fps

    pets = raw.get("pets", {})

    if isinstance(pets, dict):
        for character in PET_NAMES:
            saved = pets.get(character, {})

            if not isinstance(saved, dict):
                continue

            visible = saved.get("visible")
            size = saved.get("size")

            if type(visible) is bool:
                result["pets"][character]["visible"] = visible

            if type(size) is int:
                result["pets"][character]["size"] = max(
                    96, min(256, size)
                )

    return result