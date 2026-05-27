import customtkinter as ctk
import tkinter as tk


class ReportGraph(tk.Canvas):

    def __init__(self, parent, title, color):
        super().__init__(parent, height=130, bg="#0b1117", highlightthickness=0, bd=0)
        self.title = title
        self.color = color
        self.points = []
        self.bind("<Configure>", lambda _event: self.draw())

    def set_points(self, points):
        self.points = [
            point.get("value", 0)
            for point in points
            if isinstance(point.get("value", 0), (int, float))
        ]
        self.draw()

    def draw(self):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 2 or height <= 2:
            return

        self.create_text(12, 9, text=self.title, fill="#d9f7f3", anchor="nw", font=("Arial", 11, "bold"))

        for index in range(1, 4):
            y = 34 + ((height - 48) / 4) * index
            self.create_line(12, y, width - 12, y, fill="#16232c")

        if len(self.points) < 2:
            self.create_text(width / 2, height / 2, text="No graph data", fill="#4d5b66", font=("Arial", 11))
            return

        pad_x = 14
        top = 34
        bottom = height - 14
        step = (width - (pad_x * 2)) / (len(self.points) - 1)
        graph_points = []

        for index, value in enumerate(self.points):
            x = pad_x + index * step
            y = bottom - (max(0, min(100, value)) / 100) * (bottom - top)
            graph_points.extend((x, y))

        self.create_line(*graph_points, fill="#1d3b3f", width=5, smooth=True)
        self.create_line(*graph_points, fill=self.color, width=2, smooth=True)


class SessionViewerPanel(ctk.CTkFrame):

    SUMMARY_FIELDS = (
        ("average_attention", "Avg Attention", "%"),
        ("average_distraction", "Avg Distraction", "%"),
        ("peak_fatigue", "Peak Fatigue", "%"),
        ("peak_eye_movement", "Peak Eye Move", "%"),
        ("total_blinks", "Blinks", ""),
        ("distracted_seconds", "Distracted Sec", "s"),
    )

    GRAPHS = (
        ("attention_score", "Attention", "#34f5c5"),
        ("distraction_score", "Distraction", "#ff9f43"),
        ("fatigue_score", "Fatigue", "#ff6b8a"),
        ("eye_movement", "Eye Movement", "#f6e76d"),
    )

    def __init__(self, parent, session_store):
        super().__init__(parent, corner_radius=15)
        self.session_store = session_store
        self.sessions = []
        self.summary_labels = {}
        self.graphs = {}
        self.event_rows = []

        self.grid_columnconfigure(0, weight=0, minsize=360)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.list_panel = ctk.CTkFrame(self, corner_radius=10)
        self.list_panel.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        self.list_panel.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(self.list_panel, text="Saved Sessions", font=("Arial", 20, "bold"))
        title.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.session_menu = ctk.CTkOptionMenu(self.list_panel, values=["No saved sessions"], command=self.load_selected)
        self.session_menu.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 10))

        refresh_button = ctk.CTkButton(self.list_panel, text="Refresh Records", command=self.refresh_sessions)
        refresh_button.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 14))

        self.session_meta = ctk.CTkLabel(
            self.list_panel,
            text="Select a saved session to view its report.",
            justify="left",
            text_color="#8fa1ad",
            font=("Arial", 12)
        )
        self.session_meta.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 16))

        self.detail_panel = ctk.CTkScrollableFrame(self, corner_radius=10)
        self.detail_panel.grid(row=0, column=1, padx=(0, 12), pady=12, sticky="nsew")
        self.detail_panel.grid_columnconfigure((0, 1, 2), weight=1)

        self.report_title = ctk.CTkLabel(self.detail_panel, text="Session Report", font=("Arial", 22, "bold"))
        self.report_title.grid(row=0, column=0, columnspan=3, sticky="w", padx=12, pady=(12, 8))

        for index, (key, label, suffix) in enumerate(self.SUMMARY_FIELDS):
            card = ctk.CTkFrame(self.detail_panel, corner_radius=8)
            card.grid(row=1 + index // 3, column=index % 3, padx=8, pady=8, sticky="nsew")
            name = ctk.CTkLabel(card, text=label, font=("Arial", 12), text_color="#8fa1ad")
            name.pack(anchor="w", padx=12, pady=(10, 0))
            value = ctk.CTkLabel(card, text=f"--{suffix}", font=("Arial", 20, "bold"))
            value.pack(anchor="w", padx=12, pady=(0, 10))
            self.summary_labels[key] = (value, suffix)

        graph_frame = ctk.CTkFrame(self.detail_panel, corner_radius=8)
        graph_frame.grid(row=3, column=0, columnspan=3, padx=8, pady=8, sticky="nsew")
        graph_frame.grid_columnconfigure((0, 1), weight=1)

        for index, (key, title, color) in enumerate(self.GRAPHS):
            graph = ReportGraph(graph_frame, title, color)
            graph.grid(row=index // 2, column=index % 2, padx=8, pady=8, sticky="nsew")
            self.graphs[key] = graph

        events_title = ctk.CTkLabel(self.detail_panel, text="Events", font=("Arial", 16, "bold"))
        events_title.grid(row=4, column=0, columnspan=3, sticky="w", padx=12, pady=(16, 6))

        self.events_frame = ctk.CTkFrame(self.detail_panel, corner_radius=8)
        self.events_frame.grid(row=5, column=0, columnspan=3, sticky="ew", padx=8, pady=(0, 12))

        for _ in range(8):
            row = ctk.CTkLabel(self.events_frame, text="Waiting for report", anchor="w", font=("Arial", 12))
            row.pack(fill="x", padx=12, pady=5)
            self.event_rows.append(row)

        self.refresh_sessions()

    def refresh_sessions(self):
        self.sessions = self.session_store.list_sessions()
        values = [session["display_name"] for session in self.sessions] or ["No saved sessions"]
        self.session_menu.configure(values=values)
        self.session_menu.set(values[0])
        if self.sessions:
            self.load_selected(values[0])
        else:
            self.clear_report()

    def load_selected(self, display_name):
        for session in self.sessions:
            if session["display_name"] == display_name:
                report = self.session_store.load_session(session["path"])
                self.show_report(report)
                return

    def show_report(self, report):
        student = report.get("student") or {}
        self.report_title.configure(text=f"{student.get('name', 'Unknown')} - Session Report")
        self.session_meta.configure(
            text=(
                f"Student: {student.get('name', 'Unknown')}\n"
                f"Started: {report.get('started_at', '--')}\n"
                f"Duration: {report.get('duration_seconds', 0)} seconds"
            )
        )

        summary = report.get("summary", {})
        for key, (label, suffix) in self.summary_labels.items():
            label.configure(text=f"{summary.get(key, 0)}{suffix}")

        history = report.get("metric_history", {})
        for key, graph in self.graphs.items():
            graph.set_points(history.get(key, []))

        events = report.get("events", [])
        for index, row in enumerate(self.event_rows):
            if index < len(events):
                event = events[index]
                row.configure(text=f"{event.get('timestamp', '--:--')}  {event.get('title', 'Event')}")
            else:
                row.configure(text="")

    def clear_report(self):
        self.report_title.configure(text="Session Report")
        self.session_meta.configure(text="No saved sessions found.")
        for key, (label, suffix) in self.summary_labels.items():
            label.configure(text=f"--{suffix}")
        for graph in self.graphs.values():
            graph.set_points([])
        for row in self.event_rows:
            row.configure(text="")
