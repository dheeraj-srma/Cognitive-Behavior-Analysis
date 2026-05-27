import cv2
import mediapipe as mp
from analytics.behavior_signals import BehaviorSignalAnalyzer


class FaceMeshDetector:
    # Sparse scan mesh inspired by the reference: forehead, brows, eyes, nose,
    # lips, cheeks, jaw, and chin.
    FACE_LINES = (
        # Forehead and upper face fan
        (10, 109), (10, 338), (10, 168),
        (109, 67), (338, 297), (67, 168), (297, 168),
        (67, 127), (297, 356), (127, 168), (356, 168),

        # Brows and eyes
        (127, 70), (70, 105), (105, 107), (107, 168),
        (356, 300), (300, 334), (334, 336), (336, 168),
        (127, 33), (133, 168),
        (356, 263), (362, 168),
        (127, 234), (234, 33), (133, 129),
        (356, 454), (454, 263), (362, 358),

        # Nose bridge, nose planes, and nostrils
        (168, 6), (6, 195), (195, 4), (4, 1),
        (6, 133), (6, 362), (195, 129), (195, 358),
        (129, 98), (358, 327), (98, 2), (327, 2),
        (4, 98), (4, 327),

        # Cheeks and outer face
        (127, 234), (234, 50), (50, 129), (129, 61),
        (356, 454), (454, 280), (280, 358), (358, 291),
        (234, 58), (454, 288), (58, 172), (288, 397),

        # Mouth and lower face
        (61, 13), (13, 291), (61, 14), (14, 291),
        (13, 0), (0, 14), (61, 17), (291, 17),
        (17, 152), (172, 152), (397, 152),
        (172, 58), (397, 288), (58, 17), (288, 17),

        # Large reference-style triangles across the face
        (10, 33), (10, 263),
        (234, 4), (454, 4), (61, 152), (291, 152),
        (234, 152), (454, 152)
    )

    KEY_POINTS = (
        # Forehead
        10,
        # Brows and temples
        127, 70, 105, 107, 168, 336, 334, 300, 356,
        # Eye perimeter anchors only
        33, 133, 362, 263,
        # Nose
        6, 195, 4, 1, 129, 358, 98, 327, 2,
        # Cheeks
        234, 50, 280, 454,
        # Mouth
        61, 13, 0, 291, 14, 17,
        # Jaw and chin
        58, 288, 172, 397, 152
    )

    def __init__(self):

        self.mp_face_mesh = mp.solutions.face_mesh

        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.signal_analyzer = BehaviorSignalAnalyzer()
        self.latest_signals = self.signal_analyzer.latest

    def process_frame(self, frame):
        if frame is None:
            return None

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb_frame.flags.writeable = False

        results = self.face_mesh.process(rgb_frame)
        rgb_frame.flags.writeable = True

        if results.multi_face_landmarks:

            face_landmarks = results.multi_face_landmarks[0]
            self.latest_signals = self.signal_analyzer.analyze(face_landmarks, frame.shape)
            self.draw_ai_scan_mesh(frame, face_landmarks)
        else:
            self.latest_signals = self.signal_analyzer.mark_face_missing()

        return frame

    def get_latest_signals(self):
        return self.latest_signals.to_dict()

    def draw_ai_scan_mesh(self, frame, face_landmarks):
        h, w, _ = frame.shape
        points = [
            (int(landmark.x * w), int(landmark.y * h))
            for landmark in face_landmarks.landmark
        ]

        for start, end in self.FACE_LINES:
            cv2.line(
                frame,
                points[start],
                points[end],
                (245, 250, 250),
                1,
                cv2.LINE_AA
            )

        for index in self.KEY_POINTS:
            cv2.circle(frame, points[index], 2, (255, 255, 255), -1, cv2.LINE_AA)

    def close(self):
        self.face_mesh.close()
