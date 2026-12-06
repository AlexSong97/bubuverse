import ctypes
import sys

from ctypes import wintypes

import psutil


IS_WINDOWS = sys.platform == "win32"


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD)
    ]


class MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD)
    ]


class SystemAPI:
    def __init__(self):
        self.available = IS_WINDOWS

        if not self.available:
            return

        self.user32 = ctypes.WinDLL(
            "user32",
            use_last_error=True
        )

        self.kernel32 = ctypes.WinDLL(
            "kernel32",
            use_last_error=True
        )

        self.configure_functions()

    def configure_functions(self):
        self.user32.GetLastInputInfo.argtypes = [
            ctypes.POINTER(LASTINPUTINFO)
        ]

        self.user32.GetLastInputInfo.restype = (
            wintypes.BOOL
        )

        self.kernel32.GetTickCount.restype = (
            wintypes.DWORD
        )

        self.user32.GetForegroundWindow.restype = (
            wintypes.HWND
        )

        self.user32.GetDesktopWindow.restype = (
            wintypes.HWND
        )

        self.user32.GetShellWindow.restype = (
            wintypes.HWND
        )

        self.user32.GetWindowRect.argtypes = [
            wintypes.HWND,
            ctypes.POINTER(wintypes.RECT)
        ]

        self.user32.GetWindowRect.restype = (
            wintypes.BOOL
        )

        self.user32.MonitorFromWindow.argtypes = [
            wintypes.HWND,
            wintypes.DWORD
        ]

        self.user32.MonitorFromWindow.restype = (
            wintypes.HANDLE
        )

        self.user32.GetMonitorInfoW.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(MONITORINFO)
        ]

        self.user32.GetMonitorInfoW.restype = (
            wintypes.BOOL
        )

    def get_idle_seconds(self):
        if not self.available:
            return None

        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(info)

        if not self.user32.GetLastInputInfo(
            ctypes.byref(info)
        ):
            return None

        current = self.kernel32.GetTickCount()

        elapsed = (
            current - info.dwTime
        ) & 0xFFFFFFFF

        return elapsed / 1000

    def get_battery(self):
        try:
            battery = psutil.sensors_battery()

            if battery is None:
                return None

            return {
                "percent": battery.percent,
                "plugged": battery.power_plugged
            }

        except (OSError, NotImplementedError):
            return None

    def is_fullscreen(self, excluded_windows=None):
        if not self.available:
            return False

        excluded_windows = excluded_windows or []

        hwnd = self.user32.GetForegroundWindow()

        if not hwnd:
            return False

        if hwnd in excluded_windows:
            return False

        if hwnd == self.user32.GetDesktopWindow():
            return False

        if hwnd == self.user32.GetShellWindow():
            return False

        rect = wintypes.RECT()

        if not self.user32.GetWindowRect(
            hwnd,
            ctypes.byref(rect)
        ):
            return False

        monitor = self.user32.MonitorFromWindow(
            hwnd,
            2
        )

        if not monitor:
            return False

        info = MONITORINFO()
        info.cbSize = ctypes.sizeof(info)

        if not self.user32.GetMonitorInfoW(
            monitor,
            ctypes.byref(info)
        ):
            return False

        area = info.rcMonitor

        tolerance = 2

        return (
            abs(rect.left - area.left) <= tolerance
            and abs(rect.top - area.top) <= tolerance
            and abs(rect.right - area.right) <= tolerance
            and abs(rect.bottom - area.bottom) <= tolerance
        )