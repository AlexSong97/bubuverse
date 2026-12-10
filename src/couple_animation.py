from PySide6.QtCore import (
    Qt,
    QSize,
    Signal
)

from PySide6.QtGui import QMovie

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QApplication
)

from src.couple_assets import couple_assets
from src.config import DEFAULT_SIZE


class CoupleAnimation(QWidget):
    interrupted = Signal()
    playback_failed = Signal()

    def __init__(self):
        super().__init__()

        self.movie = None
        self.current_animation = None
        self.current_path = None

        self.pet_size = DEFAULT_SIZE
        self.active = False

        self.setWindowTitle("一二布布")

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_ShowWithoutActivating
        )

        self.label = QLabel(self)

        self.label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        self.hide()

    def calculate_size(self, original_size):
        max_width = self.pet_size * 2
        max_height = self.pet_size

        return original_size.scaled(
            QSize(max_width, max_height),
            Qt.AspectRatioMode.KeepAspectRatio
        )

    def set_pet_size(self, size):
        self.pet_size = max(
            96,
            min(256, int(size))
        )

    def clamp_position(self, x, y, screen=None):
        if screen is None:
            screen = QApplication.primaryScreen()

        if screen is None:
            return

        area = screen.availableGeometry()

        x = max(
            area.left(),
            min(
                int(x),
                area.right() - self.width() + 1
            )
        )

        y = max(
            area.top(),
            min(
                int(y),
                area.bottom() - self.height() + 1
            )
        )

        self.move(x, y)

    def play(
        self,
        animation,
        x,
        y,
        pet_size=None,
        screen=None
    ):
        self.stop()

        if pet_size is not None:
            self.set_pet_size(pet_size)

        path = couple_assets.find(animation)

        if path is None:
            return False

        movie = QMovie(str(path))

        movie.setCacheMode(
            QMovie.CacheMode.CacheNone
        )

        if not movie.isValid():
            movie.deleteLater()
            return False

        if not movie.jumpToFrame(0):
            movie.deleteLater()
            return False

        original_size = (
            movie.currentPixmap().size()
        )

        if original_size.isEmpty():
            movie.deleteLater()
            return False

        target_size = self.calculate_size(
            original_size
        )

        if screen is not None:
            target_size = target_size.scaled(
                QSize(
                    min(
                        target_size.width(),
                        screen.availableGeometry().width()
                    ),
                    min(
                        target_size.height(),
                        screen.availableGeometry().height()
                    )
                ),
                Qt.AspectRatioMode.KeepAspectRatio
            )

        movie.stop()
        movie.setScaledSize(target_size)

        self.setFixedSize(target_size)

        self.label.setGeometry(
            0,
            0,
            target_size.width(),
            target_size.height()
        )

        self.movie = movie

        self.current_animation = animation
        self.current_path = path

        self.label.setMovie(movie)

        movie.finished.connect(
            self.restart_movie
        )

        movie.error.connect(
            self.movie_failed
        )

        self.clamp_position(
            x,
            y,
            screen
        )

        self.active = True

        self.show()
        self.raise_()

        movie.start()

        return self.active

    def restart_movie(self):
        if not self.active:
            return

        if self.movie is None:
            return

        if not self.isVisible():
            return

        self.movie.start()

    def movie_failed(self, error):
        self.stop()
        self.playback_failed.emit()

    def pause(self):
        if self.movie is None:
            return

        if (
            self.movie.state()
            == QMovie.MovieState.Running
        ):
            self.movie.setPaused(True)

    def resume(self):
        if not self.active:
            return

        if self.movie is None:
            return

        if not self.isVisible():
            return

        state = self.movie.state()

        if state == QMovie.MovieState.Paused:
            self.movie.setPaused(False)

        elif state == QMovie.MovieState.NotRunning:
            self.movie.start()

    def release_movie(self):
        if self.movie is None:
            return

        movie = self.movie

        self.movie = None

        movie.stop()

        connections = (
            (
                movie.finished,
                self.restart_movie
            ),
            (
                movie.error,
                self.movie_failed
            )
        )

        for signal, callback in connections:
            try:
                signal.disconnect(callback)

            except (RuntimeError, TypeError):
                pass

        self.label.setMovie(None)
        self.label.clear()

        movie.deleteLater()

    def stop(self):
        self.active = False

        self.release_movie()

        self.current_animation = None
        self.current_path = None

        self.hide()

    def snapshot(self):
        return {
            "active": self.active,

            "animation": self.current_animation,

            "file": (
                self.current_path.name
                if self.current_path
                else None
            ),

            "visible": self.isVisible(),

            "width": self.width(),
            "height": self.height(),

            "pet_size": self.pet_size,

            "playing": (
                self.movie is not None
                and self.movie.state()
                == QMovie.MovieState.Running
            )
        }

    def mousePressEvent(self, event):
        if event.button() in (
            Qt.MouseButton.LeftButton,
            Qt.MouseButton.RightButton
        ):
            self.interrupted.emit()
            event.accept()
            return

        super().mousePressEvent(event)

    def hideEvent(self, event):
        self.pause()

        super().hideEvent(event)

    def showEvent(self, event):
        super().showEvent(event)

        self.resume()

    def closeEvent(self, event):
        self.stop()

        super().closeEvent(event)
