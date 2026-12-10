import random

from src.couple_assets import (
    COUPLE_ANIMATIONS,
    couple_assets
)

from src.couple_dialogues import (
    get_couple_scenes
)


SCENE_ANIMATIONS = {
    "sweet_01": ("hug", "cuddle"),
    "sweet_02": ("kiss", "cheek_kiss"),
    "sweet_03": ("hug", "cling"),
    "sweet_04": ("tease", "head_pat"),
    "sweet_05": ("cling", "cuddle"),
    "sweet_06": ("eat_together", "heart"),
    "sweet_07": ("cuddle", "hug"),
    "sweet_08": ("cheek_kiss", "kiss"),
    "sweet_09": ("carry", "piggyback"),
    "sweet_10": ("heart", "kiss"),

    "stinky_01": ("stinky_socks", "ignore"),
    "stinky_02": ("eat_together", "tease"),
    "stinky_03": ("bath_together", "chase"),
    "stinky_04": ("stinky_feet", "chase"),
    "stinky_05": ("eat_together", "ignore"),
    "stinky_06": ("cleaning", "bath_together"),
    "stinky_07": ("cleaning", "pillow_fight"),
    "stinky_08": ("eat_together", "comfort"),
    "stinky_09": ("stinky_socks", "cleaning"),
    "stinky_10": ("bath_together", "hug"),

    "funny_01": ("food_steal", "prank"),
    "funny_02": ("cook_together", "tease"),
    "funny_03": ("beg", "prank"),
    "funny_04": ("tease", "carry"),
    "funny_05": ("sleep_together", "tickle"),
    "funny_06": ("watch_tv", "fight"),
    "funny_07": ("tease", "head_pat"),
    "funny_08": ("eat_together", "food_steal"),
    "funny_09": ("chase", "cleaning"),
    "funny_10": ("eat_together", "tease"),

    "princess_01": ("eat_together", "heart"),
    "princess_02": ("cheek_kiss", "dance"),
    "princess_03": ("tease", "bath_together"),
    "princess_04": ("eat_together", "cook_together"),
    "princess_05": ("shopping", "gift"),
    "princess_06": ("eat_together", "food_steal"),
    "princess_07": ("head_pat", "dance"),
    "princess_08": ("gift", "flowers"),

    "reconcile_01": ("apologize", "beg"),
    "reconcile_02": ("reconcile", "hug"),
    "reconcile_03": ("apologize", "gift"),
    "reconcile_04": ("comfort", "head_pat"),
    "reconcile_05": ("beg", "reconcile"),
    "reconcile_06": ("apologize", "comfort"),
    "reconcile_07": ("ignore",),
    "reconcile_08": ("hold_hands", "reconcile"),

    "daily_01": ("eat_together", "cook_together"),
    "daily_02": ("walk_together", "hold_hands"),
    "daily_03": ("cleaning", "cheer_up"),
    "daily_04": ("cook_together", "eat_together"),
    "daily_05": ("watch_tv", "cuddle"),
    "daily_06": ("sleep_together", "cuddle"),
    "daily_07": ("head_pat", "cheer_up"),
    "daily_08": ("comfort", "cry_hug"),

    "romantic_01": ("goodnight", "kiss"),
    "romantic_02": ("flowers", "gift"),
    "romantic_03": ("gift", "dance"),
    "romantic_04": ("heart", "hug"),
    "romantic_05": ("cuddle", "hug"),
    "romantic_06": ("walk_together", "hold_hands")
}


LEGACY_ANIMATIONS = {
    "hug": ("hug", "cuddle"),
    "kiss": ("kiss", "cheek_kiss"),
    "happy": ("heart", "cheer_up"),
    "chase": ("chase", "tease"),
    "bath": ("bath_together",),
    "eat": ("eat_together",),
    "sleep": ("sleep_together",),
    "angry": ("ignore", "jealous"),
    "comfort": ("comfort", "head_pat"),
    "reconcile": ("reconcile", "hug"),
    "idle": ("cuddle",),
    "walk": ("walk_together",)
}


def get_scene_animations(scene):
    if not isinstance(scene, dict):
        return ()

    scene_id = scene.get("id")

    if scene_id in SCENE_ANIMATIONS:
        return SCENE_ANIMATIONS[scene_id]

    animation = scene.get("animation")

    if animation in COUPLE_ANIMATIONS:
        return (animation,)

    return LEGACY_ANIMATIONS.get(
        animation,
        ()
    )


def get_available_scene_animations(scene):
    available = []

    for animation in get_scene_animations(scene):
        if couple_assets.available(animation):
            available.append(animation)

    return available


def choose_scene_animation(
    scene,
    randomize=True,
    previous=None
):
    candidates = get_scene_animations(scene)

    if not candidates:
        return None

    available = get_available_scene_animations(
        scene
    )

    if available:
        if not randomize:
            return available[0]

        if previous in available and len(available) > 1:
            available.remove(previous)

        weights = [
            3 if name == candidates[0] else 1
            for name in available
        ]

        return random.choices(
            available,
            weights=weights,
            k=1
        )[0]

    for animation in candidates:
        path = couple_assets.find(animation)

        if path is not None:
            return path.stem

    return None


def validate_scene_mappings():
    scenes = get_couple_scenes()

    scene_ids = {
        scene["id"]
        for scene in scenes
    }

    mapping_ids = set(SCENE_ANIMATIONS)

    missing = sorted(
        scene_ids - mapping_ids
    )

    extra = sorted(
        mapping_ids - scene_ids
    )

    invalid = []

    unavailable = []

    used_animations = set()

    for scene in scenes:
        scene_id = scene["id"]

        candidates = get_scene_animations(
            scene
        )

        for animation in candidates:
            used_animations.add(animation)

            if animation not in COUPLE_ANIMATIONS:
                invalid.append(
                    (scene_id, animation)
                )

        if choose_scene_animation(
            scene,
            randomize=False
        ) is None:
            unavailable.append(scene_id)

    return {
        "scene_count": len(scenes),
        "mapping_count": len(SCENE_ANIMATIONS),
        "missing": missing,
        "extra": extra,
        "invalid": invalid,
        "unavailable": unavailable,
        "used_animations": sorted(used_animations),
        "unused_animations": sorted(
            set(COUPLE_ANIMATIONS)
            - used_animations
        ),
        "valid": not (
            missing
            or extra
            or invalid
            or unavailable
        )
    }
