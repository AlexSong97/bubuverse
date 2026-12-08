import sys
import subprocess

from pathlib import Path

try:
    import winreg
except ImportError:
    winreg = None


APP_NAME = "Bubuverse"

RUN_KEY = (
    r"Software\Microsoft\Windows"
    r"\CurrentVersion\Run"
)

BASE_DIR = Path(__file__).resolve().parent.parent


class StartupManager:
    def __init__(self):
        self.last_error = ""

    def supported(self):
        return (
            sys.platform == "win32"
            and winreg is not None
        )

    def build_command(self):
        executable = Path(
            sys.executable
        ).resolve()

        if getattr(sys, "frozen", False):
            return subprocess.list2cmdline([
                str(executable)
            ])

        pythonw = executable.with_name(
            "pythonw.exe"
        )

        if pythonw.is_file():
            executable = pythonw

        script = BASE_DIR / "main.py"

        if not script.is_file():
            raise FileNotFoundError(
                "main.py not found"
            )

        return subprocess.list2cmdline([
            str(executable),
            str(script)
        ])

    def get_command(self):
        if not self.supported():
            return None

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                RUN_KEY,
                0,
                winreg.KEY_READ
            ) as key:
                value, value_type = (
                    winreg.QueryValueEx(
                        key,
                        APP_NAME
                    )
                )

                if value_type == winreg.REG_SZ:
                    return value

                return None

        except FileNotFoundError:
            return None

    def is_enabled(self):
        return self.get_command() is not None

    def enable(self):
        self.last_error = ""

        if not self.supported():
            self.last_error = (
                "当前操作系统不支持此功能。"
            )

            return False

        try:
            command = self.build_command()

            with winreg.CreateKeyEx(
                winreg.HKEY_CURRENT_USER,
                RUN_KEY,
                0,
                winreg.KEY_SET_VALUE
            ) as key:
                winreg.SetValueEx(
                    key,
                    APP_NAME,
                    0,
                    winreg.REG_SZ,
                    command
                )

            return True

        except (OSError, ValueError) as error:
            self.last_error = str(error)

            return False

    def disable(self):
        self.last_error = ""

        if not self.supported():
            return True

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                RUN_KEY,
                0,
                winreg.KEY_SET_VALUE
            ) as key:
                winreg.DeleteValue(
                    key,
                    APP_NAME
                )

            return True

        except FileNotFoundError:
            return True

        except OSError as error:
            self.last_error = str(error)

            return False

    def set_enabled(self, enabled):
        if enabled:
            return self.enable()

        return self.disable()