from collections import deque
from dataclasses import dataclass, asdict
import statistics
import time


@dataclass
class CognitiveState:
    session_time: str = "00:00"
    face_status: str = "Searching"
    focus_state: str = "Waiting"
    fatigue_level: str = "Low"
    distraction_risk: str = "Low"
    attention_stability: str = "Stable"
    activity_state: str = "Still"

    def to_dict(self):
        return asdict(self)


@dataclass
class SessionEvent:
    timestamp: str
    title: str
    level: str = "info"

    def to_dict(self):
        return asdict(self)


class CognitiveStateAnalyzer:

    def __init__(self):
        self.started_at = time.time()
        self.attention_history = deque(maxlen=40)
        self.fatigue_history = deque(maxlen=40)
        self.movement_history = deque(maxlen=40)
        self.gaze_history = deque(maxlen=40)
        self.eye_movement_history = deque(maxlen=40)
        self.recent_events = deque(maxlen=6)
        self.previous_state = {}
        self.last_event_times = {}
        self.initialized = False
        self.latest = CognitiveState()

    def analyze(self, metrics):
        if metrics.get("face_detected"):
            self._append_metrics(metrics)

        attention = metrics.get("attention_score", 0)
        fatigue = metrics.get("fatigue_score", 0)
        movement = metrics.get("movement_intensity", 0)
        gaze_offset = abs(metrics.get("gaze_balance", 0))
        eye_movement = metrics.get("eye_movement", 0)
        head_turn = abs(metrics.get("head_turn", 0))
        distraction = metrics.get("distraction_score", 0)

        new_state = CognitiveState(
            session_time=self._session_time(),
            face_status="Tracking" if metrics.get("face_detected") else "Searching",
            focus_state=self._focus_state(
                attention,
                fatigue,
                movement,
                gaze_offset,
                eye_movement,
                head_turn,
                distraction
            ),
            fatigue_level=self._level(fatigue, 35, 65),
            distraction_risk=self._distraction_risk(
                attention,
                movement,
                gaze_offset,
                eye_movement,
                head_turn,
                distraction
            ),
            attention_stability=self._attention_stability(),
            activity_state=self._activity_state(movement),
        )
        self._detect_events(new_state)
        self.latest = new_state
        return self.latest

    def get_latest_state(self):
        return self.latest.to_dict()

    def get_recent_events(self):
        return [event.to_dict() for event in self.recent_events]

    def _append_metrics(self, metrics):
        self.attention_history.append(metrics.get("attention_score", 0))
        self.fatigue_history.append(metrics.get("fatigue_score", 0))
        self.movement_history.append(metrics.get("movement_intensity", 0))
        self.gaze_history.append(abs(metrics.get("gaze_balance", 0)))
        self.eye_movement_history.append(metrics.get("eye_movement", 0))

    def _focus_state(self, attention, fatigue, movement, gaze_offset, eye_movement, head_turn, distraction):
        if fatigue >= 65:
            return "Fatigue Rising"
        if (
            distraction >= 55
            or eye_movement > 55
            or head_turn > 0.42
            or gaze_offset > 0.65
            or attention < 45
        ):
            return "Distracted"
        if (
            attention >= 75
            and fatigue < 45
            and movement < 35
            and eye_movement < 30
            and head_turn < 0.25
            and distraction < 35
        ):
            return "Focused"
        if movement >= 55:
            return "Restless"
        return "Monitoring"

    def _distraction_risk(self, attention, movement, gaze_offset, eye_movement, head_turn, distraction):
        if distraction >= 70 or eye_movement > 70 or head_turn > 0.55:
            return "High"
        if distraction >= 45 or eye_movement > 45 or head_turn > 0.35:
            return "Medium"

        risk = 0
        if attention < 40:
            risk += 1
        if movement > 35:
            risk += 1
        if gaze_offset > 0.55:
            risk += 1
        if eye_movement > 35:
            risk += 1
        if head_turn > 0.28:
            risk += 1

        if risk >= 2:
            return "High"
        if risk == 1:
            return "Medium"
        return "Low"

    def _attention_stability(self):
        if len(self.attention_history) < 8:
            return "Calibrating"

        variance = statistics.pstdev(self.attention_history)
        average_eye_movement = (
            sum(self.eye_movement_history) / len(self.eye_movement_history)
            if self.eye_movement_history
            else 0
        )

        if average_eye_movement > 60:
            return "Unstable"
        if average_eye_movement > 35:
            return "Variable"

        if variance < 8:
            return "Stable"
        if variance < 18:
            return "Variable"
        return "Unstable"

    def _activity_state(self, movement):
        if movement < 18:
            return "Still"
        if movement < 45:
            return "Active"
        return "Restless"

    def _level(self, value, medium_threshold, high_threshold):
        if value >= high_threshold:
            return "High"
        if value >= medium_threshold:
            return "Medium"
        return "Low"

    def _session_time(self):
        elapsed = int(time.time() - self.started_at)
        minutes = elapsed // 60
        seconds = elapsed % 60
        return f"{minutes:02d}:{seconds:02d}"

    def _detect_events(self, state):
        current_state = state.to_dict()

        if not self.initialized:
            if current_state["face_status"] == "Tracking":
                self._add_event(current_state, "Face tracking acquired", "good", "face_status:Tracking")
            self.previous_state = current_state
            self.initialized = True
            return

        self._event_on_change(
            current_state,
            "face_status",
            {
                "Tracking": ("Face tracking acquired", "good"),
                "Searching": ("Face tracking lost", "warning"),
            },
            cooldown=3
        )

        if current_state["face_status"] != "Tracking":
            self.previous_state = current_state
            return

        self._event_on_change(
            current_state,
            "focus_state",
            {
                "Focused": ("Focus recovered", "good"),
                "Distracted": ("Distraction detected", "alert"),
                "Fatigue Rising": ("Fatigue rising", "alert"),
                "Restless": ("Restless movement detected", "warning"),
                "Monitoring": ("Focus monitoring", "info"),
            },
            cooldown=6
        )
        self._event_on_change(
            current_state,
            "distraction_risk",
            {
                "High": ("High distraction risk", "alert"),
                "Medium": ("Distraction risk increasing", "warning"),
            },
            cooldown=8
        )
        self._event_on_change(
            current_state,
            "attention_stability",
            {
                "Stable": ("Attention stabilized", "good"),
                "Variable": ("Attention variability detected", "warning"),
                "Unstable": ("Attention unstable", "alert"),
            },
            cooldown=8
        )

        self.previous_state = current_state

    def _event_on_change(self, state, key, event_map, cooldown):
        value = state.get(key)
        previous_value = self.previous_state.get(key)

        if value == previous_value or value not in event_map:
            return

        if key == "focus_state" and value == "Focused":
            if previous_value not in ("Distracted", "Fatigue Rising", "Restless"):
                return

        now = time.time()
        event_key = f"{key}:{value}"
        if now - self.last_event_times.get(event_key, 0) < cooldown:
            return

        title, level = event_map[value]
        self._add_event(state, title, level, event_key)

    def _add_event(self, state, title, level, event_key):
        self.recent_events.appendleft(
            SessionEvent(
                timestamp=state["session_time"],
                title=title,
                level=level
            )
        )
        self.last_event_times[event_key] = time.time()
