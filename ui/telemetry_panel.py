import customtkinter as ctk
from ui.graphs import RealtimeGraph


class TelemetryPanel(ctk.CTkFrame):

    METRICS = (
        ("attention_score", "Attention", "%"),
        ("fatigue_score", "Fatigue", "%"),
        ("eye_openness", "Eye Open", "%"),
        ("blink_rate", "Blink/min", ""),
        ("movement_intensity", "Movement", "%"),
        ("distraction_score", "Distract", "%"),
        ("eye_movement", "Eye Move", "%"),
        ("head_turn", "Head Turn", ""),
        ("gaze_balance", "Gaze", ""),
        ("blink_count", "Blinks", ""),
    )

    GRAPHS = (
        ("attention_score", "Attention", "#34f5c5"),
        ("fatigue_score", "Fatigue", "#ff6b8a"),
        ("distraction_score", "Distraction", "#ff9f43"),
        ("movement_intensity", "Movement", "#5aa9ff"),
    )

    def __init__(self, parent):
        super().__init__(parent, height=320, corner_radius=15)
        self.grid_propagate(False)
        self.metric_values = {}
        self.graphs = {}

        self.grid_columnconfigure(0, weight=1, minsize=360)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        self.metrics_frame = ctk.CTkFrame(self, corner_radius=8)
        self.metrics_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.metrics_frame.grid_columnconfigure((0, 1), weight=1)
        self.metrics_frame.grid_rowconfigure((0, 1, 2, 3, 4), weight=1)

        for index, (key, label, suffix) in enumerate(self.METRICS):
            card = ctk.CTkFrame(self.metrics_frame, corner_radius=8)
            card.grid(
                row=index // 2,
                column=index % 2,
                padx=7,
                pady=7,
                sticky="nsew"
            )

            card.grid_columnconfigure(0, weight=1)
            card.grid_columnconfigure(1, weight=0)

            name = ctk.CTkLabel(card, text=label, font=("Arial", 12), anchor="w")
            name.grid(row=0, column=0, padx=(12, 6), pady=10, sticky="ew")

            value = ctk.CTkLabel(card, text=f"--{suffix}", font=("Arial", 18, "bold"), anchor="e")
            value.grid(row=0, column=1, padx=(0, 12), pady=10, sticky="e")

            self.metric_values[key] = (value, suffix)

        self.graph_frame = ctk.CTkFrame(self, corner_radius=8)
        self.graph_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        self.graph_frame.grid_columnconfigure((0, 1), weight=1)
        self.graph_frame.grid_rowconfigure((0, 1), weight=1, minsize=140)

        for index, (key, title, color) in enumerate(self.GRAPHS):
            graph = RealtimeGraph(self.graph_frame, title, color)
            graph.grid(
                row=index // 2,
                column=index % 2,
                padx=8,
                pady=8,
                sticky="nsew"
            )
            self.graphs[key] = graph

    def update_metrics(self, metrics):
        for key, (label, suffix) in self.metric_values.items():
            value = metrics.get(key, 0)
            label.configure(text=f"{value}{suffix}")

        for key, graph in self.graphs.items():
            graph.add_value(metrics.get(key, 0))
