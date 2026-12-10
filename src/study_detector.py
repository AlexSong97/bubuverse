import ctypes
import os
import time

from ctypes import wintypes

import psutil

from src.study_config import (
    DETECTION_INTERVAL,
    ENTERTAINMENT_KEYWORDS,
    contains_keyword,
    is_browser_process,
    is_study_application,
    is_study_title,
    is_exam_title,
    validate_study_settings
)


IDLE_THRESHOLD = 120
PROCESS_CACHE_TTL = 60
MAX_CACHE_SIZE = 64

WINDOW_TITLE_LIMIT = 2048

IS_WINDOWS = os.name == "nt"


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD)
    ]


if IS_WINDOWS:
    user32 = ctypes.WinDLL(
        "user32",
        use_last_error=True
    )

    kernel32 = ctypes.WinDLL(
        "kernel32",
        use_last_error=True
    )

    user32.GetForegroundWindow.argtypes = []

    user32.GetForegroundWindow.restype = (
        wintypes.HWND
    )

    user32.GetWindowTextLengthW.argtypes = [
        wintypes.HWND
    ]

    user32.GetWindowTextLengthW.restype = (
        ctypes.c_int
    )

    user32.GetWindowTextW.argtypes = [
        wintypes.HWND,
        wintypes.LPWSTR,
        ctypes.c_int
    ]

    user32.GetWindowTextW.restype = (
        ctypes.c_int
    )

    user32.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD)
    ]

    user32.GetWindowThreadProcessId.restype = (
        wintypes.DWORD
    )

    user32.GetLastInputInfo.argtypes = [
        ctypes.POINTER(LASTINPUTINFO)
    ]

    user32.GetLastInputInfo.restype = (
        wintypes.BOOL
    )

    kernel32.GetTickCount.argtypes = []

    kernel32.GetTickCount.restype = (
        wintypes.DWORD
    )

else:
    user32 = None
    kernel32 = None


def get_foreground_window():
    if not IS_WINDOWS:
        return None

    try:
        return user32.GetForegroundWindow()

    except (OSError, ValueError):
        return None


def get_window_title(hwnd):
    if not IS_WINDOWS or not hwnd:
        return ""

    try:
        length = user32.GetWindowTextLengthW(
            hwnd
        )

        if length <= 0:
            return ""

        length = min(
            length,
            WINDOW_TITLE_LIMIT
        )

        buffer = ctypes.create_unicode_buffer(
            length + 1
        )

        copied = user32.GetWindowTextW(
            hwnd,
            buffer,
            length + 1
        )

        if copied <= 0:
            return ""

        return buffer.value.strip()

    except (OSError, ValueError):
        return ""


def get_window_pid(hwnd):
    if not IS_WINDOWS or not hwnd:
        return None

    try:
        pid = wintypes.DWORD()

        thread_id = (
            user32.GetWindowThreadProcessId(
                hwnd,
                ctypes.byref(pid)
            )
        )

        if not thread_id or not pid.value:
            return None

        return pid.value

    except (OSError, ValueError):
        return None


def get_idle_seconds():
    if not IS_WINDOWS:
        return None

    try:
        info = LASTINPUTINFO()

        info.cbSize = ctypes.sizeof(
            LASTINPUTINFO
        )

        success = user32.GetLastInputInfo(
            ctypes.byref(info)
        )

        if not success:
            return None

        current = kernel32.GetTickCount()

        elapsed = (
            current - info.dwTime
        ) & 0xFFFFFFFF

        return elapsed / 1000

    except (OSError, ValueError):
        return None


def create_result(
    state="unknown",
    source=None,
    studying=False,
    exam=False,
    idle_seconds=None
):
    return {
        "state": state,
        "source": source,
        "studying": studying,
        "exam": exam,
        "idle_seconds": idle_seconds
    }


def classify_window(
    process_name,
    title,
    settings=None
):
    settings = validate_study_settings(
        settings
    )

    if not settings["enabled"]:
        return create_result(
            state="disabled"
        )

    if not process_name:
        return create_result()

    if is_browser_process(process_name):

        if contains_keyword(
            title,
            ENTERTAINMENT_KEYWORDS
        ):
            return create_result(
                state="entertainment",
                source="browser"
            )

        if is_study_title(
            title,
            settings
        ):
            exam = is_exam_title(title)

            return create_result(
                state="exam" if exam else "study",
                source="browser",
                studying=True,
                exam=exam
            )

        return create_result(
            state="unknown",
            source="browser"
        )

    if is_study_application(
        process_name
    ):
        exam = is_exam_title(title)

        return create_result(
            state="exam" if exam else "study",
            source="application",
            studying=True,
            exam=exam
        )

    return create_result(
        state="other"
    )


class StudyDetector:
    def __init__(self, settings=None):
        self.settings = (
            validate_study_settings(settings)
        )

        self.process_cache = {}

        self.last_check = None

        self.last_result = create_result(
            state="disabled"
        )

    def set_settings(self, settings):
        self.settings = (
            validate_study_settings(settings)
        )

        self.clear_cache()

    def clear_cache(self):
        self.process_cache.clear()

        self.last_check = None

        self.last_result = create_result()

    def prune_cache(self, now):
        expired = [
            pid
            for pid, item in self.process_cache.items()
            if now - item["checked_at"]
            >= PROCESS_CACHE_TTL
        ]

        for pid in expired:
            self.process_cache.pop(
                pid,
                None
            )

        while len(self.process_cache) >= MAX_CACHE_SIZE:
            oldest_pid = min(
                self.process_cache,
                key=lambda pid:
                    self.process_cache[pid]["checked_at"]
            )

            self.process_cache.pop(
                oldest_pid,
                None
            )

    def get_process_name(self, pid):
        if not pid:
            return ""

        now = time.monotonic()

        cached = self.process_cache.get(
            pid
        )

        try:
            process = psutil.Process(pid)

            created_at = process.create_time()

            if cached is not None:
                if (
                    now - cached["checked_at"]
                    < PROCESS_CACHE_TTL
                    and cached["created_at"] == created_at
                ):
                    return cached["name"]

            name = process.name().casefold()

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
            OSError
        ):
            self.process_cache.pop(
                pid,
                None
            )

            return ""

        self.prune_cache(now)

        self.process_cache[pid] = {
            "name": name,
            "created_at": created_at,
            "checked_at": now
        }

        return name

    def detect(self, force=False):
        if (
            not self.settings["enabled"]
            or not self.settings["auto_detection"]
        ):
            self.last_result = create_result(
                state="disabled"
            )

            return dict(self.last_result)

        if not IS_WINDOWS:
            self.last_result = create_result(
                state="unsupported"
            )

            return dict(self.last_result)

        now = time.monotonic()

        if (
            not force
            and self.last_check is not None
            and now - self.last_check
            < DETECTION_INTERVAL
        ):
            return dict(self.last_result)

        self.last_check = now

        idle_seconds = get_idle_seconds()

        if idle_seconds is None:
            self.last_result = create_result()

            return dict(self.last_result)

        if idle_seconds >= IDLE_THRESHOLD:
            self.last_result = create_result(
                state="idle",
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        hwnd = get_foreground_window()

        if not hwnd:
            self.last_result = create_result(
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        pid = get_window_pid(hwnd)

        if not pid or pid == os.getpid():
            self.last_result = create_result(
                state="other",
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        process_name = self.get_process_name(
            pid
        )

        if not process_name:
            self.last_result = create_result(
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        if not (
            is_browser_process(process_name)
            or is_study_application(process_name)
        ):
            self.last_result = create_result(
                state="other",
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        title = get_window_title(hwnd)

        if get_foreground_window() != hwnd:
            self.last_result = create_result(
                idle_seconds=idle_seconds
            )

            return dict(self.last_result)

        result = classify_window(
            process_name,
            title,
            self.settings
        )

        result["idle_seconds"] = idle_seconds

        self.last_result = result

        return dict(result)

    def snapshot(self):
        return dict(
            self.last_result
        )

    def stop(self):
        self.settings["auto_detection"] = False

        self.clear_cache()

        self.last_result = create_result(
            state="disabled"
        )