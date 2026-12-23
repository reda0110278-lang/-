import json
from pathlib import Path
from typing import Any
from src.core.media_helper import resolve_audio_file, resolve_audio_name, resolve_image_path

def load_stories(root_dir: Path) -> list[dict[str, Any]]:
    path = root_dir / "src" / "content" / "stories.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    items = raw if isinstance(raw, list) else raw.get("stories", [])
    normalized: list[dict[str, Any]] = []
    for idx, item in enumerate(items, start=1):
        d = dict(item)
        d.setdefault("id", idx)
        d.setdefault("number", idx)
        d["resolved_image"] = resolve_image_path(root_dir, d)
        d["resolved_audio"] = resolve_audio_name(d)
        af = resolve_audio_file(root_dir, d)
        d["resolved_audio_path"] = str(af) if af else ""
        normalized.append(d)
    return normalized
