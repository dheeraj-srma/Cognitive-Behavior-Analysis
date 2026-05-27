import cv2


class Camera:
    def __init__(self, camera_index=0):
        self.cap = cv2.VideoCapture(camera_index)

        # Optional webcam settings
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

    def get_frame(self):
        ret, frame = self.cap.read()

        if not ret:
            return None

        # Flip horizontally for mirror effect
        frame = cv2.flip(frame, 1)

        return frame

    def release(self):
        self.cap.release()