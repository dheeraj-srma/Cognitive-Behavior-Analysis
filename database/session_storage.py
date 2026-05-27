from dataclasses import asdict, dataclass
from datetime import datetime
import json
from pathlib import Path
import statistics
import time
import uuid


@dataclass
class SessionSample:
    elapsed_seconds: int
    metrics: dict
    cognitive_state: dict

    def to_dict(self):
        return asdict(self)


class SessionRecorder:

    SAMPLE_INTERVAL_SECONDS = 1.0

    def __init__(self, student_profile, storage_dir=None):
        self.storage_dir = Path(storage_dir or "database/sessions")
        self.student_profile = student_profile
        self.session_id = str(uuid.uuid4())
        self.started_at = datetime.now()
        self.started_monotonic = time.monotonic()
        self.last_sample_time = 0
        self.samples = []
        self.events = []
        self.saved_path = None

    def record(self, metrics, cognitive_state, events):
        now = time.monotonic()
        if now - self.last_sample_time < self.SAMPLE_INTERVAL_SECONDS:
            return

        self.last_sample_time = now
        self.samples.append(
            SessionSample(
                elapsed_seconds=int(now - self.started_monotonic),
                metrics=dict(metrics),
                cognitive_state=dict(cognitive_state)
            )
        )
        self.events = list(events)

    def update_student(self, student_profile):
        self.student_profile = student_profile

    def has_data(self):
        return len(self.samples) > 0

    def build_report(self):
        ended_at = datetime.now()
        metric_history = self._metric_history()

        return {
            "session_id": self.session_id,
            "student": self.student_profile.to_dict() if self.student_profile else None,
            "started_at": self.started_at.isoformat(timespec="seconds"),
            "ended_at": ended_at.isoformat(timespec="seconds"),
            "duration_seconds": int(time.monotonic() - self.started_monotonic),
            "summary": self._summary(metric_history),
            "metric_history": metric_history,
            "state_history": [
                {
                    "elapsed_seconds": sample.elapsed_seconds,
                    **sample.cognitive_state,
                }
                for sample in self.samples
            ],
            "events": self.events,
            "samples": [sample.to_dict() for sample in self.samples],
        }

    def save(self):
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        report = self.build_report()
        student_name = self._safe_name(
            report["student"]["name"] if report.get("student") else "unknown"
        )
        timestamp = self.started_at.strftime("%Y%m%d_%H%M%S")
        path = self.storage_dir / f"{timestamp}_{student_name}_{self.session_id[:8]}.json"

        with path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=2)

        self.saved_path = path
        return path

    def _metric_history(self):
        history = {}
        for sample in self.samples:
            for key, value in sample.metrics.items():
                if isinstance(value, (int, float, bool)):
                    history.setdefault(key, []).append(
                        {
                            "elapsed_seconds": sample.elapsed_seconds,
                            "value": value,
                        }
                    )
        return history

    def _summary(self, metric_history):
        return {
            "sample_count": len(self.samples),
            "average_attention": self._average(metric_history, "attention_score"),
            "average_distraction": self._average(metric_history, "distraction_score"),
            "average_eye_movement": self._average(metric_history, "eye_movement"),
            "peak_fatigue": self._maximum(metric_history, "fatigue_score"),
            "peak_distraction": self._maximum(metric_history, "distraction_score"),
            "peak_eye_movement": self._maximum(metric_history, "eye_movement"),
            "total_blinks": self._last(metric_history, "blink_count"),
            "focused_seconds": self._state_seconds("focus_state", "Focused"),
            "distracted_seconds": self._state_seconds("focus_state", "Distracted"),
            "monitoring_seconds": self._state_seconds("focus_state", "Monitoring"),
            "high_distraction_events": self._event_count("High distraction risk"),
            "distraction_events": self._event_count("Distraction detected"),
        }

    def _values(self, metric_history, key):
        return [
            point["value"]
            for point in metric_history.get(key, [])
            if isinstance(point["value"], (int, float))
        ]

    def _average(self, metric_history, key):
        values = self._values(metric_history, key)
        if not values:
            return 0
        return round(statistics.fmean(values), 1)

    def _maximum(self, metric_history, key):
        values = self._values(metric_history, key)
        if not values:
            return 0
        return round(max(values), 1)

    def _last(self, metric_history, key):
        values = self._values(metric_history, key)
        if not values:
            return 0
        return values[-1]

    def _state_seconds(self, state_key, value):
        return sum(
            1
            for sample in self.samples
            if sample.cognitive_state.get(state_key) == value
        )

    def _event_count(self, title):
        return sum(1 for event in self.events if event.get("title") == title)

    def _safe_name(self, value):
        return "".join(
            character.lower() if character.isalnum() else "_"
            for character in value
        ).strip("_")


class SavedSessionStore:

    def __init__(self, storage_dir=None):
        self.storage_dir = Path(storage_dir or "database/sessions")

    def list_sessions(self):
        if not self.storage_dir.exists():
            return []

        sessions = []
        for path in sorted(self.storage_dir.glob("*.json"), reverse=True):
            try:
                report = self.load_session(path)
            except (json.JSONDecodeError, OSError, KeyError):
                continue

            student = report.get("student") or {}
            sessions.append(
                {
                    "path": path,
                    "display_name": self._display_name(path, report, student),
                    "student_name": student.get("name", "Unknown"),
                    "started_at": report.get("started_at", ""),
                    "duration_seconds": report.get("duration_seconds", 0),
                }
            )
        return sessions

    def load_session(self, path):
        with Path(path).open("r", encoding="utf-8") as file:
            return json.load(file)

    def _display_name(self, path, report, student):
        started_at = report.get("started_at", path.stem)
        student_name = student.get("name", "Unknown")
        duration = report.get("duration_seconds", 0)
        return f"{started_at} - {student_name} ({duration}s)"
