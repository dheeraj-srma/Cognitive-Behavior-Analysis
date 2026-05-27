from dataclasses import asdict, dataclass
import json
from pathlib import Path
import uuid


@dataclass
class StudentProfile:
    profile_id: str
    name: str
    student_code: str = ""
    group: str = ""

    def display_name(self):
        if self.student_code:
            return f"{self.name} ({self.student_code})"
        return self.name

    def to_dict(self):
        return asdict(self)


class StudentProfileManager:

    def __init__(self, storage_path=None):
        self.storage_path = Path(storage_path or "database/student_profiles.json")
        self.profiles = []
        self.selected_profile_id = None
        self.load_profiles()

    def load_profiles(self):
        if not self.storage_path.exists():
            self.profiles = [self._guest_profile()]
            self.selected_profile_id = self.profiles[0].profile_id
            self.save_profiles()
            return

        with self.storage_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        self.profiles = [
            StudentProfile(**profile)
            for profile in data.get("profiles", [])
        ]

        if not self.profiles:
            self.profiles = [self._guest_profile()]

        self.selected_profile_id = data.get("selected_profile_id") or self.profiles[0].profile_id
        if self.get_selected_profile() is None:
            self.selected_profile_id = self.profiles[0].profile_id

    def save_profiles(self):
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with self.storage_path.open("w", encoding="utf-8") as file:
            json.dump(
                {
                    "selected_profile_id": self.selected_profile_id,
                    "profiles": [profile.to_dict() for profile in self.profiles],
                },
                file,
                indent=2
            )

    def create_profile(self, name, student_code="", group=""):
        profile = StudentProfile(
            profile_id=str(uuid.uuid4()),
            name=name.strip(),
            student_code=student_code.strip(),
            group=group.strip()
        )
        self.profiles.append(profile)
        self.selected_profile_id = profile.profile_id
        self.save_profiles()
        return profile

    def select_profile_by_display_name(self, display_name):
        for profile in self.profiles:
            if profile.display_name() == display_name:
                self.selected_profile_id = profile.profile_id
                self.save_profiles()
                return profile
        return self.get_selected_profile()

    def get_selected_profile(self):
        for profile in self.profiles:
            if profile.profile_id == self.selected_profile_id:
                return profile
        return None

    def get_display_names(self):
        return [profile.display_name() for profile in self.profiles]

    def _guest_profile(self):
        return StudentProfile(
            profile_id="guest",
            name="Guest Student",
            student_code="",
            group=""
        )
