from collections import deque
from dataclasses import dataclass, asdict
import math
import time


@dataclass
class BehaviorSignals:
    face_detected: bool = False
    eye_openness: float = 0.0
    blink_count: int = 0
    blink_rate: float = 0.0
    gaze_balance: float = 0.0
    eye_movement: float = 0.0
    head_turn: float = 0.0
    head_tilt: float = 0.0
    mouth_openness: float = 0.0
    movement_intensity: float = 0.0
    distraction_score: float = 0.0
    attention_score: float = 0.0
    fatigue_score: float = 0.0

    def to_dict(self):
        return asdict(self)


class BehaviorSignalAnalyzer:
    LEFT_EYE = (33, 133, 159, 145, 158, 153)
    RIGHT_EYE = (362, 263, 386, 374, 385, 380)
    LEFT_IRIS = (468, 469, 470, 471, 472)
    RIGHT_IRIS = (473, 474, 475, 476, 477)
    MOUTH = (13, 14, 61, 291)
    FACE_CENTER = 1
    LEFT_FACE = 234
    RIGHT_FACE = 454
    LEFT_EYE_OUTER = 33
    RIGHT_EYE_OUTER = 263

    def __init__(self):
        self.blink_count = 0
        self.eye_closed = False
        self.ready_for_blinks = False
        self.blink_times = deque()
        self.previous_center = None
        self.previous_iris_center = None
        self.eye_history = deque(maxlen=8)
        self.eye_movement_history = deque(maxlen=8)
        self.movement_history = deque(maxlen=8)
        self.head_turn_history = deque(maxlen=8)
        self.distraction_history = deque(maxlen=8)
        self.latest = BehaviorSignals()

    def analyze(self, face_landmarks, frame_shape):
        h, w, _ = frame_shape
        points = [
            (landmark.x * w, landmark.y * h)
            for landmark in face_landmarks.landmark
        ]

        left_ear = self._eye_aspect_ratio(points, self.LEFT_EYE)
        right_ear = self._eye_aspect_ratio(points, self.RIGHT_EYE)
        eye_openness = self._clamp(((left_ear + right_ear) / 2 - 0.09) / 0.13)
        self.eye_history.append(eye_openness)
        eye_openness = sum(self.eye_history) / len(self.eye_history)

        self._update_blinks(eye_openness)

        mouth_openness = self._mouth_openness(points)
        gaze_balance = self._gaze_balance(points)
        eye_movement = self._eye_movement(points)
        self.eye_movement_history.append(eye_movement)
        eye_movement = sum(self.eye_movement_history) / len(self.eye_movement_history)
        head_turn = self._head_turn(points)
        self.head_turn_history.append(head_turn)
        head_turn = sum(self.head_turn_history) / len(self.head_turn_history)
        head_tilt = self._head_tilt(points)
        movement_intensity = self._movement_intensity(points, frame_shape)
        self.movement_history.append(movement_intensity)
        movement_intensity = sum(self.movement_history) / len(self.movement_history)

        distraction_score = self._clamp(
            0.40 * abs(head_turn)
            + 0.25 * eye_movement
            + 0.18 * movement_intensity
            + 0.12 * abs(gaze_balance)
            + 0.05 * (1 - eye_openness)
        )
        self.distraction_history.append(distraction_score)
        distraction_score = sum(self.distraction_history) / len(self.distraction_history)

        attention_score = self._clamp(
            0.55 * eye_openness
            + 0.18 * (1 - movement_intensity)
            + 0.15 * (1 - abs(head_turn))
            + 0.07 * (1 - abs(gaze_balance))
            + 0.05 * (1 - eye_movement)
        )
        fatigue_score = self._clamp(
            0.55 * (1 - eye_openness)
            + 0.25 * self._clamp(self._blink_rate() / 35)
            + 0.20 * movement_intensity
        )

        self.latest = BehaviorSignals(
            face_detected=True,
            eye_openness=round(eye_openness * 100, 1),
            blink_count=self.blink_count,
            blink_rate=round(self._blink_rate(), 1),
            gaze_balance=round(gaze_balance, 2),
            eye_movement=round(eye_movement * 100, 1),
            head_turn=round(head_turn, 2),
            head_tilt=round(head_tilt, 2),
            mouth_openness=round(mouth_openness * 100, 1),
            movement_intensity=round(movement_intensity * 100, 1),
            distraction_score=round(distraction_score * 100, 1),
            attention_score=round(attention_score * 100, 1),
            fatigue_score=round(fatigue_score * 100, 1),
        )
        return self.latest

    def mark_face_missing(self):
        self.previous_center = None
        self.previous_iris_center = None
        self.eye_closed = False
        self.latest = BehaviorSignals(
            blink_count=self.blink_count,
            blink_rate=round(self._blink_rate(), 1)
        )
        return self.latest

    def _update_blinks(self, eye_openness):
        closed_threshold = 0.25
        open_threshold = 0.45

        if eye_openness < closed_threshold and not self.eye_closed:
            self.eye_closed = True
            if self.ready_for_blinks:
                self.blink_count += 1
                self.blink_times.append(time.time())

        if eye_openness > open_threshold:
            self.eye_closed = False
            self.ready_for_blinks = True

        cutoff = time.time() - 60
        while self.blink_times and self.blink_times[0] < cutoff:
            self.blink_times.popleft()

    def _blink_rate(self):
        return len(self.blink_times)

    def _eye_aspect_ratio(self, points, eye):
        outer, inner, upper_1, lower_1, upper_2, lower_2 = eye
        width = self._distance(points[outer], points[inner])
        height_1 = self._distance(points[upper_1], points[lower_1])
        height_2 = self._distance(points[upper_2], points[lower_2])
        if width == 0:
            return 0.0
        return (height_1 + height_2) / (2 * width)

    def _gaze_balance(self, points):
        left = self._iris_balance(points, 33, 133, self.LEFT_IRIS)
        right = self._iris_balance(points, 362, 263, self.RIGHT_IRIS)
        return self._clamp((left + right) / 2, -1, 1)

    def _iris_balance(self, points, outer_eye, inner_eye, iris_indexes):
        eye_left = points[outer_eye][0]
        eye_right = points[inner_eye][0]
        iris_x = sum(points[index][0] for index in iris_indexes) / len(iris_indexes)
        width = eye_right - eye_left
        if width == 0:
            return 0.0
        return ((iris_x - eye_left) / width - 0.5) * 2

    def _eye_movement(self, points):
        left_iris = self._iris_center(points, self.LEFT_IRIS)
        right_iris = self._iris_center(points, self.RIGHT_IRIS)
        iris_center = (
            (left_iris[0] + right_iris[0]) / 2,
            (left_iris[1] + right_iris[1]) / 2
        )
        eye_width = self._distance(
            points[self.LEFT_EYE_OUTER],
            points[self.RIGHT_EYE_OUTER]
        )

        if self.previous_iris_center is None or eye_width == 0:
            self.previous_iris_center = iris_center
            return 0.0

        movement = self._distance(iris_center, self.previous_iris_center)
        self.previous_iris_center = iris_center
        return self._clamp(movement / (eye_width * 0.035))

    def _iris_center(self, points, iris_indexes):
        return (
            sum(points[index][0] for index in iris_indexes) / len(iris_indexes),
            sum(points[index][1] for index in iris_indexes) / len(iris_indexes)
        )

    def _mouth_openness(self, points):
        upper, lower, left, right = self.MOUTH
        width = self._distance(points[left], points[right])
        height = self._distance(points[upper], points[lower])
        if width == 0:
            return 0.0
        return self._clamp(height / width / 0.35)

    def _head_turn(self, points):
        nose = points[self.FACE_CENTER]
        left_face = points[self.LEFT_FACE]
        right_face = points[self.RIGHT_FACE]
        left_distance = self._distance(nose, left_face)
        right_distance = self._distance(nose, right_face)
        total_distance = left_distance + right_distance

        if total_distance == 0:
            return 0.0

        return self._clamp(
            ((left_distance - right_distance) / total_distance) * 2.4,
            -1.0,
            1.0
        )

    def _head_tilt(self, points):
        left_eye = points[self.LEFT_EYE_OUTER]
        right_eye = points[self.RIGHT_EYE_OUTER]
        face_width = self._distance(left_eye, right_eye)

        if face_width == 0:
            return 0.0

        vertical_shift = right_eye[1] - left_eye[1]
        return self._clamp(vertical_shift / (face_width * 0.35), -1.0, 1.0)

    def _movement_intensity(self, points, frame_shape):
        h, w, _ = frame_shape
        center = points[self.FACE_CENTER]
        if self.previous_center is None:
            self.previous_center = center
            return 0.0

        movement = self._distance(center, self.previous_center)
        self.previous_center = center
        return self._clamp(movement / (min(w, h) * 0.04))

    def _distance(self, point_a, point_b):
        return math.hypot(point_a[0] - point_b[0], point_a[1] - point_b[1])

    def _clamp(self, value, minimum=0.0, maximum=1.0):
        return max(minimum, min(maximum, value))
