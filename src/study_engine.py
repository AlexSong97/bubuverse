import time
import math

from datetime import datetime

from PySide6.QtCore import QObject, Signal

from src.study_detector import StudyDetector

from src.study_config import (
    DETECTION_INTERVAL,
    SESSION_START_DELAY,
    SESSION_END_DELAY,
    DIALOGUE_INTERVAL,
    REMINDER_RULES,
    validate_study_settings,
    is_event_enabled,
    get_reminder_seconds,
    get_repeat_seconds,
    get_reminder_gap,
    get_event_priority,
    get_meal_period,
    get_night_period
)

from src.study_dialogues import (
    get_study_dialogue,
    get_study_scene
)


MAX_SAMPLE_GAP = DETECTION_INTERVAL * 3

SCENE_TIMEOUT = 45

EXAM_REMINDER_INTERVAL = 3600


class StudyEngine(QObject):
    changed = Signal()

    def __init__(
        self,
        settings=None,
        speaker=None,
        can_speak=None,
        parent=None
    ):
        super().__init__(parent)

        self.settings = validate_study_settings(
            settings
        )

        self.detector = StudyDetector(
            self.settings
        )

        self.speaker = speaker
        self.can_speak = can_speak

        self.state = "idle"
        self.manual_mode = False
        self.manual_paused = False

        self.study_seconds = 0.0
        self.today_seconds = 0.0

        self.current_date = datetime.now().date()

        self.session_count = 0

        self.pending_since = None
        self.paused_since = None

        self.last_tick = None
        self.last_reminder = None

        self.last_exam_reminder = None

        self.next_reminders = {}

        self.meal_reminders = set()
        self.night_reminders = set()

        self.pending_events = set()

        self.active_scene = []
        self.scene_index = 0
        self.scene_started_at = 0
        self.next_line_at = 0

        self.exam_mode = False
        self.detected_state = "unknown"

        self.fullscreen = False
        self.stopped = False

        self.last_event = None

        self.reset_reminders()

    @property
    def active(self):
        return self.state in (
            "studying",
            "paused"
        )

    @property
    def scene_active(self):
        return bool(self.active_scene)

    def reset_reminders(self):
        self.next_reminders = {}

        for event in REMINDER_RULES:
            seconds = get_reminder_seconds(
                event,
                self.settings
            )

            self.next_reminders[event] = seconds

    def set_settings(self, settings):
        previous = self.settings

        self.settings = validate_study_settings(
            settings
        )

        self.detector.set_settings(
            self.settings
        )

        for event in REMINDER_RULES:
            old_seconds = get_reminder_seconds(
                event,
                previous
            )

            new_seconds = get_reminder_seconds(
                event,
                self.settings
            )

            if old_seconds != new_seconds:
                self.next_reminders[event] = (
                    self.study_seconds + new_seconds
                )

        self.pending_events = {
            event
            for event in self.pending_events
            if is_event_enabled(
                event,
                self.settings
            )
        }

        if not self.settings["couple_enabled"]:
            self.cancel_scene()

        if not self.settings["enabled"]:
            self.reset_session()

        elif (
            not self.settings["auto_detection"]
            and not self.manual_mode
        ):
            self.reset_session()

        self.last_tick = None

        self.changed.emit()

    def set_speaker(self, speaker, can_speak=None):
        self.speaker = speaker
        self.can_speak = can_speak

    def set_fullscreen(self, fullscreen):
        fullscreen = bool(fullscreen)

        if self.fullscreen == fullscreen:
            return

        self.fullscreen = fullscreen

        self.last_tick = None

        if self.fullscreen:
            self.cancel_scene()

        self.changed.emit()

    def reset_session(self):
        self.state = "idle"

        self.manual_mode = False
        self.manual_paused = False

        self.study_seconds = 0.0

        self.pending_since = None
        self.paused_since = None

        self.last_tick = None

        self.exam_mode = False

        self.pending_events.clear()

        self.cancel_scene()
        self.reset_reminders()

    def start_session(
        self,
        now=None,
        manual=False,
        initial_seconds=0
    ):
        if self.stopped:
            return False

        if not self.settings["enabled"]:
            return False

        if self.active:
            return False

        if now is None:
            now = time.monotonic()

        self.state = "studying"

        self.manual_mode = bool(manual)
        self.manual_paused = False

        self.study_seconds = max(
            0.0,
            float(initial_seconds)
        )

        self.today_seconds += self.study_seconds

        self.session_count += 1

        self.pending_since = None
        self.paused_since = None

        self.last_tick = now

        self.pending_events.clear()

        self.reset_reminders()

        if is_event_enabled(
            "start",
            self.settings
        ):
            self.pending_events.add("start")

        self.changed.emit()

        return True

    def start_manual(self):
        if self.active:
            return False

        return self.start_session(
            manual=True
        )

    def pause_manual(self):
        if not self.manual_mode:
            return False

        if self.state != "studying":
            return False

        self.manual_paused = True

        self.pause_session(
            time.monotonic()
        )

        self.changed.emit()

        return True

    def resume_manual(self):
        if not self.manual_mode:
            return False

        if self.state != "paused":
            return False

        self.manual_paused = False

        self.resume_session(
            time.monotonic()
        )

        self.changed.emit()

        return True

    def finish_manual(self):
        if not self.manual_mode:
            return False

        return self.finish_session()

    def pause_session(self, now):
        if self.state != "studying":
            return

        self.state = "paused"

        self.paused_since = now

        self.last_tick = now

        self.cancel_scene()

    def resume_session(self, now):
        if self.state != "paused":
            return

        self.state = "studying"

        self.paused_since = None

        self.last_tick = now

    def finish_session(self):
        if not self.active:
            return False

        self.reset_session()

        if is_event_enabled(
            "finish",
            self.settings
        ):
            self.pending_events.add("finish")

        self.changed.emit()

        return True

    def update_date(self, current_time):
        today = current_time.date()

        if today == self.current_date:
            return

        self.current_date = today

        self.today_seconds = 0.0

        self.session_count = (
            1 if self.active else 0
        )

        self.meal_reminders.clear()
        self.night_reminders.clear()

    def update_automatic_state(
        self,
        result,
        now
    ):
        studying = bool(
            result.get("studying")
        )

        self.exam_mode = (
            studying
            and bool(result.get("exam"))
        )

        if studying:
            if self.state == "idle":
                self.state = "pending"

                self.pending_since = now

            elif self.state == "pending":
                elapsed = (
                    now - self.pending_since
                )

                if elapsed >= SESSION_START_DELAY:
                    self.start_session(
                        now=now,
                        initial_seconds=elapsed
                    )

            elif self.state == "paused":
                self.resume_session(now)

        else:
            if self.state == "pending":
                self.state = "idle"

                self.pending_since = None

            elif self.state == "studying":
                self.pause_session(now)

            elif self.state == "paused":
                elapsed = (
                    now - self.paused_since
                )

                if elapsed >= SESSION_END_DELAY:
                    self.finish_session()

    def collect_timed_events(self):
        for event, due_at in (
            self.next_reminders.items()
        ):
            if not is_event_enabled(
                event,
                self.settings
            ):
                continue

            if self.study_seconds >= due_at:
                self.pending_events.add(event)

    def collect_calendar_events(
        self,
        current_time,
        now
    ):
        if is_event_enabled(
            "meal",
            self.settings
        ):
            period = get_meal_period(
                current_time
            )

            if (
                period
                and period not in self.meal_reminders
            ):
                self.pending_events.add("meal")

        if is_event_enabled(
            "late_night",
            self.settings
        ):
            period = get_night_period(
                current_time,
                self.settings
            )

            if (
                period
                and period not in self.night_reminders
            ):
                self.pending_events.add(period)

        if (
            self.exam_mode
            and is_event_enabled(
                "exam",
                self.settings
            )
        ):
            if (
                self.last_exam_reminder is None
                or now - self.last_exam_reminder
                >= EXAM_REMINDER_INTERVAL
            ):
                self.pending_events.add("exam")

    def remove_expired_events(
        self,
        current_time
    ):
        if get_meal_period(current_time) is None:
            self.pending_events.discard("meal")

        night = get_night_period(
            current_time,
            self.settings
        )

        for event in (
            "late_night",
            "deep_night"
        ):
            if event != night:
                self.pending_events.discard(event)

        if not self.exam_mode:
            self.pending_events.discard("exam")

    def reminder_available(self, now):
        if self.stopped:
            return False

        if not self.settings["enabled"]:
            return False

        if (
            self.fullscreen
            and self.settings["respect_fullscreen"]
        ):
            return False

        if self.last_reminder is None:
            return True

        gap = get_reminder_gap(
            self.settings
        )

        return (
            now - self.last_reminder >= gap
        )

    def speaker_available(self, character):
        if self.speaker is None:
            return False

        if self.can_speak is None:
            return True

        return bool(
            self.can_speak(character)
        )

    def emit_line(self, character, message):
        if not self.speaker_available(
            character
        ):
            return False

        result = self.speaker(
            character,
            message
        )

        return result is not False

    def mark_event(
        self,
        event,
        now,
        current_time
    ):
        self.pending_events.discard(event)

        self.last_reminder = now
        self.last_event = event

        if event in self.next_reminders:
            repeat = get_repeat_seconds(
                event,
                self.settings
            )

            self.next_reminders[event] = (
                self.study_seconds + repeat
            )

        elif event == "meal":
            period = get_meal_period(
                current_time
            )

            if period:
                self.meal_reminders.add(period)

        elif event in (
            "late_night",
            "deep_night"
        ):
            self.night_reminders.add(event)

        elif event == "exam":
            self.last_exam_reminder = now

    def deliver_event(
        self,
        event,
        now,
        current_time
    ):
        if event == "couple_break":
            if not self.start_scene(now):
                return False

            self.mark_event(
                event,
                now,
                current_time
            )

            return True

        dialogue_event = event

        if event == "deep_night":
            dialogue_event = "late_night"

        dialogue = get_study_dialogue(
            dialogue_event
        )

        if dialogue is None:
            return False

        character, message = dialogue

        if not self.speaker_available(character):
            other = (
                "dudu"
                if character == "bubu"
                else "bubu"
            )

            dialogue = get_study_dialogue(
                dialogue_event,
                other
            )

            if dialogue is None:
                return False

            character, message = dialogue

        if not self.emit_line(
            character,
            message
        ):
            return False

        self.mark_event(
            event,
            now,
            current_time
        )

        return True

    def dispatch_reminder(
        self,
        now,
        current_time
    ):
        if self.scene_active:
            return

        if not self.reminder_available(now):
            return

        events = []

        for event in self.pending_events:
            if not is_event_enabled(
                event,
                self.settings
            ):
                continue

            if (
                self.state != "studying"
                and event != "finish"
            ):
                continue

            events.append(event)

        events.sort(
            key=lambda event: (
                -get_event_priority(event),
                event
            )
        )

        for event in events:
            success = self.deliver_event(
                event,
                now,
                current_time
            )

            if success:
                break

    def start_scene(self, now):
        if self.scene_active:
            return False

        if not self.speaker_available("bubu"):
            return False

        if not self.speaker_available("dudu"):
            return False

        lines = get_study_scene()

        if not lines:
            return False

        character, message = lines[0]

        if not self.emit_line(
            character,
            message
        ):
            return False

        self.active_scene = lines

        self.scene_index = 1

        self.scene_started_at = now

        self.next_line_at = (
            now + DIALOGUE_INTERVAL
        )

        return True

    def advance_scene(self, now):
        if not self.scene_active:
            return

        if self.state != "studying":
            self.cancel_scene()
            return

        if (
            self.fullscreen
            and self.settings["respect_fullscreen"]
        ):
            self.cancel_scene()
            return

        if (
            now - self.scene_started_at
            >= SCENE_TIMEOUT
        ):
            self.cancel_scene()
            return

        if now < self.next_line_at:
            return

        if self.scene_index >= len(
            self.active_scene
        ):
            self.cancel_scene()
            return

        character, message = self.active_scene[
            self.scene_index
        ]

        if not self.emit_line(
            character,
            message
        ):
            self.cancel_scene()
            return

        self.scene_index += 1

        self.next_line_at = (
            now + DIALOGUE_INTERVAL
        )

    def cancel_scene(self):
        self.active_scene = []

        self.scene_index = 0
        self.scene_started_at = 0
        self.next_line_at = 0

    def update(
        self,
        now=None,
        current_time=None,
        detection=None
    ):
        if self.stopped:
            return

        if now is None:
            now = time.monotonic()

        if current_time is None:
            current_time = datetime.now()

        self.update_date(current_time)

        if not self.settings["enabled"]:
            self.last_tick = now
            return

        if (
            self.fullscreen
            and self.settings["respect_fullscreen"]
        ):
            self.last_tick = now

            if self.state == "pending":
                self.state = "idle"
                self.pending_since = None

            self.cancel_scene()

            return

        previous_state = self.state

        elapsed = 0.0

        if self.last_tick is not None:
            elapsed = max(
                0.0,
                now - self.last_tick
            )

        self.last_tick = now

        if elapsed > MAX_SAMPLE_GAP:
            elapsed = 0.0

            if self.state == "pending":
                self.pending_since = now

        if self.manual_mode:
            self.detected_state = "manual"

        elif self.settings["auto_detection"]:
            if detection is None:
                detection = self.detector.detect()

            self.detected_state = detection.get(
                "state",
                "unknown"
            )

            self.update_automatic_state(
                detection,
                now
            )

        else:
            self.detected_state = "disabled"

        if (
            previous_state == "studying"
            and self.state == "studying"
        ):
            self.study_seconds += elapsed
            self.today_seconds += elapsed

        if self.state == "studying":
            self.collect_timed_events()

            self.collect_calendar_events(
                current_time,
                now
            )

        self.remove_expired_events(
            current_time
        )

        if self.scene_active:
            self.advance_scene(now)

        else:
            self.dispatch_reminder(
                now,
                current_time
            )

        self.changed.emit()

    def snapshot(self):
        return {
            "enabled": self.settings["enabled"],

            "auto_detection":
                self.settings["auto_detection"],

            "state": self.state,

            "manual_mode": self.manual_mode,

            "study_seconds":
                int(self.study_seconds),

            "today_seconds":
                int(self.today_seconds),

            "session_count":
                self.session_count,

            "exam_mode": self.exam_mode,

            "detected_state":
                self.detected_state,

            "fullscreen": self.fullscreen,

            "scene_active": self.scene_active,

            "last_event": self.last_event,

            "pending_events":
                sorted(self.pending_events),

            "next_reminders": {
                event: max(
                    0,
                    math.ceil(
                        due_at - self.study_seconds
                    )
                )
                for event, due_at
                in self.next_reminders.items()
            }
        }

    def stop(self):
        self.stopped = True

        self.detector.stop()

        self.reset_session()

        self.changed.emit()