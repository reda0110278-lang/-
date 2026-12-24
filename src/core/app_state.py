import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from core.paths import APP_DIR, ASSETS_DIR
from core.storage import ProgressStorage
from core.audio_manager import AudioManager
from core.navigation import NavigationController

@dataclass
class AppState:
    root_dir: Path
    nav: NavigationController = field(default_factory=lambda: NavigationController("home"))
    data: dict[str, Any] = field(default_factory=dict)
    storage: ProgressStorage | None = None
    audio: AudioManager | None = None

    def __post_init__(self) -> None:
        if self.storage is None:
            data_dir = os.getenv("FLET_APP_STORAGE_DATA")
            folder = Path(data_dir) if data_dir else self.root_dir / "storage"
            self.storage = ProgressStorage(folder / "progress_v2.json")
        if self.audio is None:
            self.audio = AudioManager(ASSETS_DIR / "audio")
        if not self.data:
            self.data = self.storage.load()

    def save(self) -> None:
        assert self.storage is not None
        self.storage.save(self.data)

    def award_story(self, story_id: int) -> None:
        read = set(self.data.get("read_stories", []))
        first_time = story_id not in read
        read.add(story_id)
        self.data["read_stories"] = sorted(read)
        if first_time:
            self.data["stars"] = int(self.data.get("stars", 0)) + 2
            self.data["points"] = int(self.data.get("points", 0)) + 20
            self.data["level"] = 1 + (int(self.data["points"]) // 100)
        self.save()

    def complete_activity(self, activity_id: str, region: str) -> None:
        done = set(self.data.get("completed_activities", []))
        first_time = activity_id not in done
        done.add(activity_id)
        self.data["completed_activities"] = sorted(done)
        unlocked = list(self.data.get("unlocked_regions", ["بيت النظافة"]))
        if region not in unlocked:
            unlocked.append(region)
        from core.constants import REGIONS
        idx = REGIONS.index(region) if region in REGIONS else -1
        if idx >= 0 and idx + 1 < len(REGIONS) and REGIONS[idx + 1] not in unlocked:
            unlocked.append(REGIONS[idx + 1])
        self.data["unlocked_regions"] = unlocked
        if first_time:
            self.data["stars"] = int(self.data.get("stars", 0)) + 3
            self.data["points"] = int(self.data.get("points", 0)) + 30
            self.data["level"] = 1 + (int(self.data["points"]) // 100)
        self.save()
