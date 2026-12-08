import time

from PySide6.QtCore import Qt, QSize, QTimer
from PySide6.QtGui import QMovie, QTransform

from src.asset_manager import assets

from src.animation_config import (
    ANIMATION_INTERVAL,
    normalize_animation
)


class AnimationEngine:
    def __init__(self, label, character, size):
        self.label = label
        self.character = character
        self.size = size

        self.movie = None
        self.current_animation = None

        self.direction = 1

        self.started_at = time.monotonic()
        self.paused_at = None

        self.last_frame = None
        self.last_direction = None

        self.pet = label.parentWidget()

        self.timer = QTimer(self.pet)

        self.timer.setInterval(
            ANIMATION_INTERVAL
        )

        self.timer.timeout.connect(
            self.update_frame
        )

    def elapsed(self):
        now = (
            self.paused_at
            if self.paused_at is not None
            else time.monotonic()
        )

        return max(
            0,
            now - self.started_at
        )

    def reset_render_cache(self):
        self.last_frame = None
        self.last_direction = None

    def start_timer(self):
        if (
            self.pet.isVisible()
            and not self.timer.isActive()
        ):
            self.timer.start()

    def configure_movie(self, movie):
        movie.setCacheMode(
            QMovie.CacheMode.CacheNone
        )

        if not movie.isValid():
            return False

        if not movie.jumpToFrame(0):
            return False

        original_size = (
            movie.currentPixmap().size()
        )

        if original_size.isEmpty():
            return False

        target_size = original_size.scaled(
            QSize(self.size, self.size),
            Qt.AspectRatioMode.KeepAspectRatio
        )

        movie.setScaledSize(target_size)

        return True

    def play(self, animation):
        animation = normalize_animation(
            animation
        )

        if animation == self.current_animation:
            return self.movie is not None

        self.release_movie()

        self.current_animation = animation

        self.started_at = time.monotonic()

        self.paused_at = None

        self.reset_render_cache()

        path = assets.find(
            self.character,
            animation
        )

        if path is not None:
            movie = QMovie(str(path))

            if self.configure_movie(movie):
                self.movie = movie

                movie.frameChanged.connect(
                    self.render_movie
                )

                movie.finished.connect(
                    self.restart_movie
                )

                movie.error.connect(
                    self.movie_failed
                )

                if self.pet.isVisible():
                    movie.start()

                    self.render_movie(
                        force=True
                    )

                self.start_timer()

                self.pet.update()

                return True

            movie.stop()
            movie.deleteLater()

        self.label.clear()

        self.start_timer()

        self.pet.update()

        return False

    def render_movie(
        self,
        frame=None,
        force=False
    ):
        if self.movie is None:
            return

        if not self.pet.isVisible():
            return

        frame_number = (
            self.movie.currentFrameNumber()
        )

        if (
            not force
            and frame_number == self.last_frame
            and self.direction == self.last_direction
        ):
            return

        pixmap = self.movie.currentPixmap()

        if pixmap.isNull():
            return

        if (
            pixmap.width() > self.size
            or pixmap.height() > self.size
        ):
            pixmap = pixmap.scaled(
                QSize(self.size, self.size),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

        if self.direction < 0:
            pixmap = pixmap.transformed(
                QTransform().scale(-1, 1)
            )

        self.label.setPixmap(pixmap)

        self.last_frame = frame_number

        self.last_direction = self.direction

    def restart_movie(self):
        if (
            self.movie is not None
            and self.pet.isVisible()
            and self.paused_at is None
        ):
            self.reset_render_cache()

            self.movie.start()

    def movie_failed(self, error):
        self.release_movie()

        self.start_timer()

        self.pet.update()

    def set_direction(self, direction):
        direction = (
            -1 if direction < 0 else 1
        )

        if direction == self.direction:
            return

        self.direction = direction

        if self.movie is not None:
            self.render_movie(
                force=True
            )

    def update_frame(self):
        if not self.pet.isVisible():
            self.pause()

            return

        physics = getattr(
            self.pet,
            "physics",
            None
        )

        behavior = getattr(
            self.pet,
            "behavior",
            None
        )

        if physics is not None:
            if (
                physics.dragging
                and self.pet.was_dragged
            ):
                desired = "drag"

            elif (
                behavior is not None
                and behavior.state == "couple"
            ):
                desired = (
                    self.current_animation
                    or "idle"
                )

            elif (
                behavior is not None
                and behavior.state != "normal"
            ):
                desired = behavior.state

            elif not physics.enabled:
                desired = "idle"

            else:
                desired = physics.state

            desired = normalize_animation(
                desired
            )

            if desired != self.current_animation:
                self.play(desired)

            if desired in ("walk", "chase"):
                if (
                    behavior is None
                    or behavior.state != "couple"
                ):
                    self.set_direction(
                        physics.direction
                    )

        if self.movie is None:
            self.pet.update()

    def pause(self):
        if self.paused_at is None:
            self.paused_at = time.monotonic()

        self.timer.stop()

        if self.movie is not None:
            if (
                self.movie.state()
                == QMovie.MovieState.Running
            ):
                self.movie.setPaused(True)

    def resume(self):
        if self.paused_at is not None:
            self.started_at += (
                time.monotonic()
                - self.paused_at
            )

            self.paused_at = None

        if self.movie is not None:
            state = self.movie.state()

            if state == QMovie.MovieState.NotRunning:
                self.reset_render_cache()

                self.movie.start()

            elif state == QMovie.MovieState.Paused:
                self.movie.setPaused(False)

            self.render_movie(
                force=True
            )

        self.start_timer()

    def release_movie(self):
        if self.movie is not None:
            movie = self.movie

            self.movie = None

            movie.stop()

            connections = (
                (
                    movie.frameChanged,
                    self.render_movie
                ),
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

            movie.deleteLater()

        self.reset_render_cache()

        self.label.clear()

    def stop(self):
        self.timer.stop()

        self.release_movie()

        self.current_animation = None

        self.paused_at = None

    def resize(self, size):
        if size == self.size:
            return

        self.size = size

        animation = self.current_animation

        if animation is not None:
            self.current_animation = None

            self.play(animation)

        self.pet.update()