from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QMovie

from src.config import ANIMATION_DIR


class AnimationEngine:
    def __init__(self, label, character, size):
        self.label = label
        self.character = character
        self.size = size
        self.movie = None
        self.current_animation = None

    def play(self, animation):
        path = (
            ANIMATION_DIR
            / self.character
            / f"{animation}.gif"
        )

        if not path.exists():
            return False

        movie = QMovie(str(path))

        if not movie.isValid():
            return False

        if not movie.jumpToFrame(0):
            return False

        self.stop()

        self.movie = movie
        self.current_animation = animation

        self.resize(self.size)
        self.label.setMovie(self.movie)
        self.movie.start()

        return True

    def stop(self):
        if self.movie is not None:
            self.movie.stop()
            self.label.clear()
            self.movie.deleteLater()
            self.movie = None

        self.current_animation = None

    def resize(self, size):
        self.size = size

        if self.movie is not None:
            original = self.movie.currentPixmap().size()

            if not original.isEmpty():
                scaled = original.scaled(
                    QSize(size, size),
                    Qt.AspectRatioMode.KeepAspectRatio
                )

                self.movie.setScaledSize(scaled)