import customtkinter as ctk


class SidebarPanel(ctk.CTkFrame):

    FIELDS = (
        ("session_time", "Session"),
        ("face_status", "Face"),
        ("focus_state", "State"),
        ("fatigue_level", "Fatigue"),
        ("distraction_risk", "Distraction"),
        ("attention_stability", "Stability"),
        ("activity_state", "Activity"),
    )

    STATUS_COLORS = {
        "Focused": "#34f5c5",
        "Tracking": "#34f5c5",
        "Low": "#34f5c5",
        "Stable": "#34f5c5",
        "Still": "#34f5c5",
        "Monitoring": "#f6e76d",
        "Medium": "#f6e76d",
        "Variable": "#f6e76d",
        "Active": "#f6e76d",
        "Calibrating": "#f6e76d",
        "Distracted": "#ff6b8a",
        "Fatigue Rising": "#ff6b8a",
        "High": "#ff6b8a",
        "Unstable": "#ff6b8a",
        "Restless": "#ff6b8a",
        "Searching": "#8fa1ad",
        "Waiting": "#8fa1ad",
    }

    EVENT_COLORS = {
        "good": "#34f5c5",
        "info": "#8fa1ad",
        "warning": "#f6e76d",
        "alert": "#ff6b8a",
    }

    def __init__(
        self,
        parent,
        profile_manager,
        on_profile_change,
        on_save_session,
        on_start_monitoring,
        on_stop_monitoring,
        on_view_sessions
    ):
        super().__init__(parent, width=300, corner_radius=15)
        self.profile_manager = profile_manager
        self.on_profile_change = on_profile_change
        self.on_save_session = on_save_session
        self.on_start_monitoring = on_start_monitoring
        self.on_stop_monitoring = on_stop_monitoring
        self.on_view_sessions = on_view_sessions
        self.pack_propagate(False)
        self.state_labels = {}
        self.event_rows = []
        self.session_saved = False

        self.content = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.content.pack(fill="both", expand=True, padx=8, pady=8)

        self.title = ctk.CTkLabel(
            self.content,
            text="Student Profile",
            font=("Arial", 22, "bold")
        )
        self.title.pack(anchor="w", padx=22, pady=(22, 6))

        self.subtitle = ctk.CTkLabel(
            self.content,
            text="Live Cognitive Monitor",
            font=("Arial", 13),
            text_color="#8fa1ad"
        )
        self.subtitle.pack(anchor="w", padx=22, pady=(0, 18))

        self.profile_card = ctk.CTkFrame(self.content, corner_radius=8)
        self.profile_card.pack(fill="x", padx=16, pady=(0, 10))

        self.profile_label = ctk.CTkLabel(
            self.profile_card,
            text="Current Student",
            font=("Arial", 12),
            text_color="#8fa1ad"
        )
        self.profile_label.pack(anchor="w", padx=12, pady=(10, 4))

        selected_profile = self.profile_manager.get_selected_profile()
        selected_name = selected_profile.display_name() if selected_profile else "Guest Student"

        self.profile_menu = ctk.CTkOptionMenu(
            self.profile_card,
            values=self.profile_manager.get_display_names(),
            command=self.select_profile
        )
        self.profile_menu.pack(fill="x", padx=12, pady=(0, 8))
        self.profile_menu.set(selected_name)

        self.profile_meta = ctk.CTkLabel(
            self.profile_card,
            text="",
            font=("Arial", 11),
            text_color="#8fa1ad"
        )
        self.profile_meta.pack(anchor="w", padx=12, pady=(0, 8))

        self.add_profile_button = ctk.CTkButton(
            self.profile_card,
            text="Add Student",
            height=30,
            command=self.open_create_profile_dialog
        )
        self.add_profile_button.pack(fill="x", padx=12, pady=(0, 12))
        self.update_profile_display(selected_profile)

        self.session_card = ctk.CTkFrame(self.content, corner_radius=8)
        self.session_card.pack(fill="x", padx=16, pady=(0, 10))

        title_frame = ctk.CTkFrame(
            
        self.session_card,
        fg_color="transparent"
            )
        title_frame.pack(fill="x", padx=12, pady=(10, 2))

        self.session_title = ctk.CTkLabel(
            title_frame,
            text="Session Recording",
            font=("Arial", 13, "bold")
            )
        self.session_title.pack(anchor="w")

        self.session_status = ctk.CTkLabel(
        title_frame,
        text="(Recording live data)",
        font=("Arial", 11),
        text_color="#34f5c5"
            )
        self.session_status.pack(anchor="w", pady=(0, 8))

        buttons_frame = ctk.CTkFrame(
        self.session_card,
        fg_color="transparent"
        )
        buttons_frame.pack(fill="x", padx=12, pady=(6, 12))

        buttons_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.start_button = ctk.CTkButton(
    buttons_frame,
    text="▶",
    width=42,
    height=34,
    font=("Arial", 16),
    command=self.on_start_monitoring
)
        self.start_button.grid(
    row=0,
    column=0,
    padx=3,
    sticky="ew"
)

        self.stop_button = ctk.CTkButton(
    buttons_frame,
    text="■",
    width=42,
    height=34,
    font=("Arial", 15),
    fg_color="#33404a",
    command=self.on_stop_monitoring
)
        self.stop_button.grid(
    row=0,
    column=1,
    padx=3,
    sticky="ew"
)

        self.save_session_button = ctk.CTkButton(
    buttons_frame,
    text="💾",
    width=42,
    height=34,
    font=("Arial", 15),
    command=self.save_session
)
        self.save_session_button.grid(
    row=0,
    column=2,
    padx=3,
    sticky="ew"
)

        self.view_sessions_button = ctk.CTkButton(
    buttons_frame,
    text="📂",
    width=42,
    height=34,
    font=("Arial", 15),
    fg_color="#2f5f73",
    command=self.on_view_sessions
)
        self.view_sessions_button.grid(
    row=0,
    column=3,
    padx=3,
    sticky="ew"
)

        for key, label in self.FIELDS:
            row = ctk.CTkFrame(self.content, corner_radius=8)
            row.pack(fill="x", padx=16, pady=6)

            name = ctk.CTkLabel(row, text=label, font=("Arial", 12), text_color="#8fa1ad")
            name.pack(anchor="w", padx=12, pady=(9, 0))

            value = ctk.CTkLabel(row, text="--", font=("Arial", 18, "bold"))
            value.pack(anchor="w", padx=12, pady=(0, 9))

            self.state_labels[key] = value


    def update_state(self, state):
        for key, value_label in self.state_labels.items():
            value = state.get(key, "--")
            value_label.configure(
                text=value,
                text_color=self.STATUS_COLORS.get(value, "#ffffff")
            )

    def update_events(self, events):
        for index, (time_label, title_label) in enumerate(self.event_rows):
            if index < len(events):
                event = events[index]
                level = event.get("level", "info")
                time_label.configure(text=event.get("timestamp", "--:--"))
                title_label.configure(
                    text=event.get("title", "Event"),
                    text_color=self.EVENT_COLORS.get(level, "#ffffff")
                )
            else:
                time_label.configure(text="--:--")
                title_label.configure(text="Waiting for signal", text_color="#4d5b66")

    def select_profile(self, display_name):
        profile = self.profile_manager.select_profile_by_display_name(display_name)
        self.update_profile_display(profile)
        self.on_profile_change(profile)

    def refresh_profiles(self):
        selected_profile = self.profile_manager.get_selected_profile()
        selected_name = selected_profile.display_name() if selected_profile else "Guest Student"
        self.profile_menu.configure(values=self.profile_manager.get_display_names())
        self.profile_menu.set(selected_name)
        self.update_profile_display(selected_profile)

    def update_profile_display(self, profile):
        if profile is None:
            self.profile_meta.configure(text="No profile selected")
            return

        details = []
        if profile.student_code:
            details.append(f"ID: {profile.student_code}")
        if profile.group:
            details.append(f"Group: {profile.group}")
        self.profile_meta.configure(text="  |  ".join(details) if details else "Temporary session")

    def save_session(self):
        saved_path = self.on_save_session()
        if saved_path:
            self.session_saved = True
            self.session_status.configure(
                text=f"Saved: {saved_path.name}",
                text_color="#34f5c5"
            )
        else:
            self.session_status.configure(
                text="No session data yet",
                text_color="#f6e76d"
            )

    def update_recording_status(self, sample_count):
        if self.session_saved and sample_count <= 0:
            return

        self.session_saved = False
        if sample_count <= 0:
            self.session_status.configure(text="Recording live data", text_color="#34f5c5")
        else:
            self.session_status.configure(text=f"Recording: {sample_count} samples", text_color="#34f5c5")

    def set_monitoring_active(self, is_active):
        if is_active:
            self.session_status.configure(text="Monitoring active", text_color="#34f5c5")
        else:
            self.session_status.configure(text="Monitoring paused", text_color="#8fa1ad")

    def open_create_profile_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Student")
        dialog_width = 380
        dialog_height = 390
        parent = self.winfo_toplevel()
        parent.update_idletasks()
        x = parent.winfo_x() + int((parent.winfo_width() - dialog_width) / 2)
        y = parent.winfo_y() + int((parent.winfo_height() - dialog_height) / 2)
        dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()
        dialog.grid_columnconfigure(0, weight=1)
        dialog.grid_rowconfigure(4, weight=1)

        title = ctk.CTkLabel(dialog, text="Create Student Profile", font=("Arial", 18, "bold"))
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(18, 12))

        form = ctk.CTkFrame(dialog, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=20)
        form.grid_columnconfigure(0, weight=1)

        name_entry = self._dialog_entry(form, "Name")
        code_entry = self._dialog_entry(form, "Student ID")
        group_entry = self._dialog_entry(form, "Class / Group")

        error_label = ctk.CTkLabel(dialog, text="", text_color="#ff6b8a", font=("Arial", 11))
        error_label.grid(row=2, column=0, sticky="w", padx=20, pady=(6, 4))

        def save_profile():
            name = name_entry.get().strip()
            if not name:
                error_label.configure(text="Name is required.")
                return

            profile = self.profile_manager.create_profile(
                name=name,
                student_code=code_entry.get(),
                group=group_entry.get()
            )
            self.refresh_profiles()
            self.on_profile_change(profile)
            dialog.destroy()

        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.grid(row=5, column=0, sticky="ew", padx=20, pady=(8, 18))
        button_frame.grid_columnconfigure((0, 1), weight=1)

        save_button = ctk.CTkButton(button_frame, text="Create Profile", command=save_profile)
        save_button.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        cancel_button = ctk.CTkButton(button_frame, text="Cancel", fg_color="#33404a", command=dialog.destroy)
        cancel_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        dialog.bind("<Return>", lambda _event: save_profile())

        name_entry.focus_set()

    def _dialog_entry(self, parent, label):
        field_label = ctk.CTkLabel(parent, text=label, font=("Arial", 12), text_color="#8fa1ad")
        field_label.pack(anchor="w", pady=(4, 2))

        entry = ctk.CTkEntry(parent)
        entry.pack(fill="x", pady=(0, 8))
        return entry
