import time

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QWidget


class BaseGame(QWidget):
    finished = Signal(int)
    score_changed = Signal(int)
    time_changed = Signal(int)

    def __init__(self, duration=30):
        super().__init__()

        self.duration = duration
        self.remaining = duration
        self.score = 0
        self.running = False

        self.started_at = 0
        self.last_time = 0

        self.setFocusPolicy(
            Qt.FocusPolicy.StrongFocus
        )

        self.setMinimumSize(420, 320)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)

    def start_game(self):
        if self.running:
            return

        self.score = 0
        self.remaining = self.duration

        self.reset_game()

        self.started_at = time.monotonic()
        self.last_time = self.started_at

        self.running = True

        self.score_changed.emit(self.score)
        self.time_changed.emit(self.remaining)

        self.timer.start(16)

        self.setFocus()
        self.update()

    def tick(self):
        if not self.running:
            return

        now = time.monotonic()

        dt = min(
            now - self.last_time,
            0.05
        )

        self.last_time = now

        elapsed = now - self.started_at

        remaining = max(
            0,
            self.duration - int(elapsed)
        )

        if remaining != self.remaining:
            self.remaining = remaining
            self.time_changed.emit(remaining)

        if self.remaining <= 0:
            self.finish_game()
            return

        self.update_game(dt)

        self.update()

    def add_score(self, amount=1):
        if not self.running:
            return

        self.score += amount

        self.score_changed.emit(
            self.score
        )

    def finish_game(self):
        if not self.running:
            return

        self.running = False

        self.timer.stop()

        self.finished.emit(self.score)

        self.update()

    def stop_game(self):
        self.running = False
        self.timer.stop()
        self.update()

    def reset_game(self):
        pass

    def update_game(self, dt):
        pass