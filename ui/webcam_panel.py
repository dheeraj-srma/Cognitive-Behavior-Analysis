import customtkinter as ctk
from PIL import Image
import cv2
from vision.camera import Camera
from vision.face_mesh import FaceMeshDetector

class WebcamPanel(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, corner_radius=15)

        self.camera = None
        self.is_monitoring = False
        self.frame_job = None
        self.label = ctk.CTkLabel(
            self,
            text="Monitoring paused",
            font=("Arial", 22, "bold"),
            text_color="#8fa1ad"
        )
        self.label.pack(fill="both", expand=True)
        self.face_mesh = FaceMeshDetector()

    def start_monitoring(self):
        if self.is_monitoring:
            return

        self.camera = Camera()
        self.is_monitoring = True
        self.label.configure(text="")
        self.update_frame()

    def stop_monitoring(self):
        self.is_monitoring = False
        if self.frame_job is not None:
            self.after_cancel(self.frame_job)
            self.frame_job = None
        if self.camera is not None:
            self.camera.release()
            self.camera = None
        self.label.configure(image=None, text="Monitoring paused")

    def update_frame(self):
        if not self.is_monitoring or self.camera is None:
            return

        frame = self.camera.get_frame()

        if frame is not None:
            frame = self.face_mesh.process_frame(frame)

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            image = Image.fromarray(frame)

            desired_width = 720

            aspect_ratio = frame.shape[0] / frame.shape[1]

            desired_height = int(desired_width * aspect_ratio)

            image = image.resize((desired_width, desired_height))

            photo = ctk.CTkImage(
                light_image=image,
                dark_image=image,
                size=(desired_width, desired_height)
            )

            self.label.configure(image=photo)

            self.label.image = photo

        self.frame_job = self.after(15, self.update_frame)

    def get_latest_signals(self):
        return self.face_mesh.get_latest_signals()

    def destroy(self):
        self.stop_monitoring()
        self.face_mesh.close()
        super().destroy()
