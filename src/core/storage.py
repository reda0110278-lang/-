import json
from pathlib import Path
from typing import Any

DEFAULT_STATE: dict[str, Any] = {
    "stars": 0,
    "points": 0,
    "level": 1,
    "badges": [],
    "unlocked_regions": ["بيت النظافة"],
    "completed_activities": [],
    "read_stories": [],
    "story_progress": {},
}

class ProgressStorage:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path

    def load(self) -> dict[str, Any]:
        if not self.file_path.exists():
            return json.loads(json.dumps(DEFAULT_STATE))
        try:
            raw = json.loads(self.file_path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                return json.loads(json.dumps(DEFAULT_STATE))
            merged = json.loads(json.dumps(DEFAULT_STATE))
            merged.update(raw)
            return merged
        except Exception:
            backup = self.file_path.with_suffix(".corrupt.bak")
            if not backup.exists():
                self.file_path.replace(backup)
            return json.loads(json.dumps(DEFAULT_STATE))

    def save(self, state: dict[str, Any]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.file_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.file_path)
