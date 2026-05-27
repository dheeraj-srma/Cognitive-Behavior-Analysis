import customtkinter as ctk


class EventsPanel(ctk.CTkFrame):

    EVENT_COLORS = {
        "good": "#34f5c5",
        "info": "#8fa1ad",
        "warning": "#f6e76d",
        "alert": "#ff6b8a",
    }

    def __init__(self, parent):
        super().__init__(parent, corner_radius=15)

        self.event_rows = []

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(
            self,
            text="Session Events",
            font=("Arial", 18, "bold")
        )
        self.title.grid(row=0, column=0, sticky="w", padx=18, pady=(16, 8))

        self.events_frame = ctk.CTkFrame(self, corner_radius=10)
        self.events_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

        for _ in range(8):

            row = ctk.CTkFrame(
                self.events_frame,
                corner_radius=8
            )
            row.pack(fill="x", padx=6, pady=5)

            time_label = ctk.CTkLabel(
                row,
                text="--:--",
                width=48,
                anchor="w",
                font=("Arial", 11),
                text_color="#8fa1ad"
            )
            time_label.pack(side="left", padx=(10, 8), pady=4)

            title_label = ctk.CTkLabel(
                row,
                text="Waiting for signal",
                anchor="w",
                font=("Arial", 11)
            )
            title_label.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(0, 10),
                pady=4
            )

            self.event_rows.append((time_label, title_label))

    def update_events(self, events):

        for index, (time_label, title_label) in enumerate(self.event_rows):

            if index < len(events):

                event = events[index]

                level = event.get("level", "info")

                time_label.configure(
                    text=event.get("timestamp", "--:--")
                )

                title_label.configure(
                    text=event.get("title", "Event"),
                    text_color=self.EVENT_COLORS.get(level, "#ffffff")
                )

            else:

                time_label.configure(text="--:--")

                title_label.configure(
                    text="Waiting for signal",
                    text_color="#4d5b66"
                )