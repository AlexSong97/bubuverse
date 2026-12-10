from copy import deepcopy


DETECTION_INTERVAL = 5

SESSION_START_DELAY = 60
SESSION_END_DELAY = 600

MIN_REMINDER_GAP = 180

DIALOGUE_INTERVAL = 4

SECONDS_PER_MINUTE = 60


BROWSER_PROCESSES = frozenset({
    "chrome.exe",
    "msedge.exe",
    "firefox.exe",
    "brave.exe",
    "opera.exe",
    "opera_gx.exe",
    "vivaldi.exe",
    "arc.exe"
})


STUDY_APPLICATIONS = frozenset({
    "winword.exe",
    "powerpnt.exe",
    "excel.exe",
    "onenote.exe",
    "code.exe",
    "pycharm64.exe",
    "idea64.exe",
    "jupyter.exe",
    "rstudio.exe",
    "matlab.exe",
    "texstudio.exe",
    "obsidian.exe",
    "anki.exe"
})


STUDY_KEYWORDS = (
    "ucla",
    "bruin learn",
    "bruinlearn",
    "myucla",
    "canvas",
    "gradescope",
    "piazza",
    "ed discussion",
    "coursework",
    "assignment",
    "homework",
    "lecture",
    "syllabus",
    "textbook",
    "study guide",
    "practice exam",
    "midterm",
    "final exam",
    "quiz",
    "office hours",
    "google scholar",
    "researchgate",
    "jstor",
    "pubmed",
    "overleaf",
    "coursera",
    "khan academy",
    "quizlet",
    "leetcode",
    "hackerrank",
    "jupyter notebook",
    "google docs",
    "google slides",
    "课程",
    "作业",
    "学习",
    "复习",
    "考试",
    "论文",
    "课堂",
    "笔记",
    "题库",
    "教材",
    "学术"
)


EXAM_KEYWORDS = (
    "midterm",
    "final exam",
    "practice exam",
    "exam review",
    "exam preparation",
    "study guide",
    "考试",
    "期中",
    "期末",
    "考前",
    "复习"
)


ENTERTAINMENT_KEYWORDS = (
    "netflix",
    "disney+",
    "hulu",
    "twitch",
    "tiktok",
    "instagram",
    "facebook",
    "reddit",
    "steam store",
    "spotify",
    "prime video",
    "抖音",
    "小红书",
    "微博",
    "电视剧",
    "综艺"
)


MEAL_WINDOWS = {
    "lunch": {
        "start": (11, 30),
        "end": (13, 30)
    },
    "dinner": {
        "start": (17, 30),
        "end": (19, 30)
    }
}


REMINDER_RULES = {
    "encourage": {
        "minutes": 15,
        "repeat": 60,
        "priority": 10
    },
    "water": {
        "minutes": 25,
        "repeat": 25,
        "priority": 30
    },
    "break": {
        "minutes": 50,
        "repeat": 50,
        "priority": 60
    },
    "stretch": {
        "minutes": 90,
        "repeat": 90,
        "priority": 70
    },
    "couple_break": {
        "minutes": 120,
        "repeat": 120,
        "priority": 80
    }
}


EVENT_PRIORITIES = {
    "start": 20,
    "encourage": 10,
    "water": 30,
    "exam": 40,
    "meal": 50,
    "break": 60,
    "stretch": 70,
    "couple_break": 80,
    "late_night": 90,
    "deep_night": 100,
    "finish": 20
}


DEFAULT_STUDY_SETTINGS = {
    "enabled": True,
    "auto_detection": False,

    "start_greeting": True,
    "finish_greeting": True,

    "encourage_enabled": True,
    "water_enabled": True,
    "break_enabled": True,
    "stretch_enabled": True,
    "meal_enabled": True,
    "late_night_enabled": True,
    "exam_enabled": True,
    "couple_enabled": True,

    "respect_fullscreen": True,

    "encourage_minutes": 15,
    "water_minutes": 25,
    "break_minutes": 50,
    "stretch_minutes": 90,
    "couple_minutes": 120,

    "reminder_gap_minutes": 3,

    "late_night_hour": 23,
    "deep_night_hour": 1,

    "custom_keywords": []
}


BOOLEAN_SETTINGS = (
    "enabled",
    "auto_detection",
    "start_greeting",
    "finish_greeting",
    "encourage_enabled",
    "water_enabled",
    "break_enabled",
    "stretch_enabled",
    "meal_enabled",
    "late_night_enabled",
    "exam_enabled",
    "couple_enabled",
    "respect_fullscreen"
)


NUMBER_SETTINGS = {
    "encourage_minutes": (5, 120),
    "water_minutes": (10, 120),
    "break_minutes": (15, 120),
    "stretch_minutes": (20, 180),
    "couple_minutes": (30, 240),
    "reminder_gap_minutes": (1, 30),
    "late_night_hour": (20, 23),
    "deep_night_hour": (0, 5)
}


EVENT_SETTING_KEYS = {
    "start": "start_greeting",
    "finish": "finish_greeting",
    "encourage": "encourage_enabled",
    "water": "water_enabled",
    "break": "break_enabled",
    "stretch": "stretch_enabled",
    "meal": "meal_enabled",
    "exam": "exam_enabled",
    "late_night": "late_night_enabled",
    "deep_night": "late_night_enabled",
    "couple_break": "couple_enabled"
}


EVENT_MINUTE_KEYS = {
    "encourage": "encourage_minutes",
    "water": "water_minutes",
    "break": "break_minutes",
    "stretch": "stretch_minutes",
    "couple_break": "couple_minutes"
}


def default_study_settings():
    return deepcopy(DEFAULT_STUDY_SETTINGS)


def normalize_text(value):
    if not isinstance(value, str):
        return ""

    return " ".join(
        value.casefold().split()
    )


def normalize_keywords(values):
    if not isinstance(values, (list, tuple)):
        return []

    result = []
    seen = set()

    for value in values:
        keyword = normalize_text(value)

        if len(keyword) < 2:
            continue

        if len(keyword) > 80:
            continue

        if keyword in seen:
            continue

        seen.add(keyword)
        result.append(keyword)

        if len(result) >= 50:
            break

    return result


def validate_study_settings(raw):
    settings = default_study_settings()

    if not isinstance(raw, dict):
        return settings

    for key in BOOLEAN_SETTINGS:
        value = raw.get(key)

        if type(value) is bool:
            settings[key] = value

    for key, limits in NUMBER_SETTINGS.items():
        value = raw.get(key)

        if type(value) is not int:
            continue

        minimum, maximum = limits

        settings[key] = max(
            minimum,
            min(maximum, value)
        )

    settings["custom_keywords"] = (
        normalize_keywords(
            raw.get("custom_keywords", [])
        )
    )

    return settings


def get_study_keywords(settings=None):
    settings = validate_study_settings(settings)

    keywords = list(STUDY_KEYWORDS)

    keywords.extend(
        settings["custom_keywords"]
    )

    return tuple(
        dict.fromkeys(keywords)
    )


def contains_keyword(text, keywords):
    text = normalize_text(text)

    if not text:
        return False

    return any(
        keyword in text
        for keyword in keywords
    )


def is_browser_process(process_name):
    return (
        normalize_text(process_name)
        in BROWSER_PROCESSES
    )


def is_study_application(process_name):
    return (
        normalize_text(process_name)
        in STUDY_APPLICATIONS
    )


def is_study_title(title, settings=None):
    if contains_keyword(
        title,
        ENTERTAINMENT_KEYWORDS
    ):
        return False

    return contains_keyword(
        title,
        get_study_keywords(settings)
    )


def is_exam_title(title):
    return contains_keyword(
        title,
        EXAM_KEYWORDS
    )


def is_event_enabled(event, settings=None):
    settings = validate_study_settings(settings)

    if not settings["enabled"]:
        return False

    key = EVENT_SETTING_KEYS.get(event)

    if key is None:
        return False

    return settings[key]


def get_reminder_seconds(event, settings=None):
    settings = validate_study_settings(settings)

    key = EVENT_MINUTE_KEYS.get(event)

    if key is None:
        return None

    return (
        settings[key] * SECONDS_PER_MINUTE
    )


def get_repeat_seconds(event, settings=None):
    rule = REMINDER_RULES.get(event)

    if rule is None:
        return None

    if event == "encourage":
        return max(
            rule["repeat"] * SECONDS_PER_MINUTE,
            get_reminder_seconds(event, settings)
        )

    return get_reminder_seconds(
        event,
        settings
    )


def get_reminder_gap(settings=None):
    settings = validate_study_settings(settings)

    return (
        settings["reminder_gap_minutes"]
        * SECONDS_PER_MINUTE
    )


def get_event_priority(event):
    return EVENT_PRIORITIES.get(event, 0)


def get_meal_period(current_time):
    current_minutes = (
        current_time.hour * 60
        + current_time.minute
    )

    for period, window in MEAL_WINDOWS.items():
        start_hour, start_minute = window["start"]
        end_hour, end_minute = window["end"]

        start = start_hour * 60 + start_minute
        end = end_hour * 60 + end_minute

        if start <= current_minutes < end:
            return period

    return None


def get_night_period(current_time, settings=None):
    settings = validate_study_settings(settings)

    hour = current_time.hour

    late_hour = settings["late_night_hour"]
    deep_hour = settings["deep_night_hour"]

    if deep_hour <= hour < 6:
        return "deep_night"

    if hour >= late_hour or hour < deep_hour:
        return "late_night"

    return None