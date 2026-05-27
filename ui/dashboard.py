import customtkinter as ctk

from analytics.cognitive_state import CognitiveStateAnalyzer
from database.session_storage import SavedSessionStore, SessionRecorder
from database.student_profiles import StudentProfileManager
from ui.sidebar import SidebarPanel
from ui.session_viewer import SessionViewerPanel
from ui.telemetry_panel import TelemetryPanel
from ui.webcam_panel import WebcamPanel
from ui.events_panel import EventsPanel


class Dashboard(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Cognitive Behavioral Analytics System")
        self.window_width = 1400
        self.window_height = 860
        self.minsize(1200, 760)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.cognitive_state = CognitiveStateAnalyzer()
        self.profile_manager = StudentProfileManager()
        self.current_student = self.profile_manager.get_selected_profile()
        self.session_recorder = SessionRecorder(self.current_student)
        self.session_store = SavedSessionStore()
        self.is_monitoring = False
        self.center_window()

        # Configure grid
        self.grid_columnconfigure(0, weight=0, minsize=300)
        self.grid_columnconfigure(1, weight=0, minsize=290)
        self.grid_columnconfigure(2, weight=1)

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0, minsize=330)

        # Left Profile Panel
        self.profile_panel = SidebarPanel(
            self,
            profile_manager=self.profile_manager,
            on_profile_change=self.change_student_profile,
            on_save_session=self.save_current_session,
            on_start_monitoring=self.start_monitoring,
            on_stop_monitoring=self.stop_monitoring,
            on_view_sessions=self.show_saved_sessions
        )

        self.profile_panel.grid(
            row=0,
            column=0,
            rowspan=2,
            padx=15,
            pady=15,
            sticky="nsew"
        )

        # Events Panel
        self.events_panel = EventsPanel(self)

        self.events_panel.grid(
            row=0,
            column=1,
            padx=(0, 10),
            pady=15,
            sticky="nsew"
        )

        # Webcam Panel
        self.webcam_panel = WebcamPanel(self)

        self.webcam_panel.grid(
            row=0,
            column=2,
            padx=15,
            pady=15,
            sticky="nsew"
        )

        # Telemetry Section
        self.telemetry_panel = TelemetryPanel(self)

        self.telemetry_panel.grid(
            row=1,
            column=1,
            columnspan=2,
            padx=0,
            pady=(0, 15),
            sticky="nsew"
        )

        self.session_viewer = SessionViewerPanel(self, self.session_store)

        self.update_telemetry()

    def update_telemetry(self):
        if self.is_monitoring:
            metrics = self.webcam_panel.get_latest_signals()
            cognitive_state = self.cognitive_state.analyze(metrics).to_dict()
            events = self.cognitive_state.get_recent_events()

            self.session_recorder.record(metrics, cognitive_state, events)

            self.profile_panel.update_state(cognitive_state)
            self.events_panel.update_events(events)
            self.profile_panel.update_recording_status(len(self.session_recorder.samples))

            self.telemetry_panel.update_metrics(metrics)

        self.after(250, self.update_telemetry)

    def change_student_profile(self, profile):
        self.current_student = profile
        self.cognitive_state = CognitiveStateAnalyzer()
        self.session_recorder = SessionRecorder(self.current_student)

    def save_current_session(self):
        if not self.session_recorder.has_data():
            return None

        saved_path = self.session_recorder.save()

        self.session_recorder = SessionRecorder(self.current_student)

        self.session_viewer.refresh_sessions()

        return saved_path

    def start_monitoring(self):
        self.show_live_session()

        self.is_monitoring = True

        self.cognitive_state = CognitiveStateAnalyzer()

        self.session_recorder = SessionRecorder(self.current_student)

        self.webcam_panel.start_monitoring()

        self.profile_panel.set_monitoring_active(True)

    def stop_monitoring(self):
        self.is_monitoring = False

        self.webcam_panel.stop_monitoring()

        self.profile_panel.set_monitoring_active(False)

    def show_live_session(self):

        self.session_viewer.grid_forget()

        self.webcam_panel.grid(
            row=0,
            column=2,
            padx=15,
            pady=15,
            sticky="nsew"
        )

        self.telemetry_panel.grid(
            row=1,
            column=1,
            padx=0,
            pady=(0, 15),
            sticky="nsew"
        )

    def show_saved_sessions(self):

        self.stop_monitoring()

        self.webcam_panel.grid_forget()
        self.telemetry_panel.grid_forget()

        self.session_viewer.refresh_sessions()

        self.session_viewer.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=15,
            pady=15,
            sticky="nsew"
        )

    def center_window(self):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        width = min(self.window_width, screen_width - 80)
        height = min(self.window_height, screen_height - 80)

        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)

        self.geometry(f"{width}x{height}+{x}+{y}")