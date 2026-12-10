from PySide6.QtCore import QObject, QEvent, Qt
from PySide6.QtWidgets import QApplication, QWidget, QMenu


class CoupleGuard(QObject):
    def __init__(self, manager):
        super().__init__()

        self.manager = manager
        self.environment = manager.environment
        self.installed = False
        self.original_methods = {}

    def interrupt(self, reason):
        couple = self.manager.couple

        if couple is not None and couple.active:
            couple.finish(reason)

    def protect_environment_method(self, name):
        original = getattr(self.environment, name)
        self.original_methods[name] = original

        def protected(*args, **kwargs):
            self.interrupt("environment_" + name)
            return original(*args, **kwargs)

        setattr(self.environment, name, protected)

    def install(self):
        if self.installed:
            return

        for name in (
            "enter_fullscreen",
            "enter_idle_mode",
            "toggle",
            "toggle_fullscreen"
        ):
            self.protect_environment_method(name)

        app = QApplication.instance()
        app.installEventFilter(self)

        self.installed = True

    def is_internal_window(self, widget):
        internal = list(self.manager.pets)

        for pet in self.manager.pets:
            internal.append(pet.bubble)

        couple = self.manager.couple

        if couple is not None:
            internal.extend([
                couple.controller.window,
                couple.bubble
            ])

        home = getattr(self.manager, "home", None)

        if home is not None:
            internal.extend(home.widgets.values())

        return any(widget is item for item in internal)

    def is_control_window(self, widget):
        if not isinstance(widget, QWidget):
            return False

        if not widget.isWindow():
            return False

        if isinstance(widget, QMenu):
            return False

        if self.is_internal_window(widget):
            return False

        if widget.windowType() in (
            Qt.WindowType.ToolTip,
            Qt.WindowType.Popup
        ):
            return False

        return True

    def get_open_windows(self):
        return [
            widget
            for widget in QApplication.topLevelWidgets()
            if widget.isVisible()
            and self.is_control_window(widget)
        ]

    def has_open_window(self):
        return bool(self.get_open_windows())

    def eventFilter(self, watched, event):
        couple = self.manager.couple

        if couple is None or not couple.active:
            return False

        if event.type() == QEvent.Type.Show:
            if self.is_control_window(watched):
                self.interrupt("window_opened")

        return False

    def stop(self):
        if not self.installed:
            return

        app = QApplication.instance()

        if app is not None:
            app.removeEventFilter(self)

        for name, original in self.original_methods.items():
            setattr(self.environment, name, original)

        self.original_methods.clear()
        self.installed = False