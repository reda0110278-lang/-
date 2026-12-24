import json
from pathlib import Path
from typing import Any
from core.paths import APP_DIR, ASSETS_DIR
from core.media_helper import resolve_audio_file, resolve_story_audio, resolve_audio_name, resolve_image_path

def load_stories(root_dir: Path) -> list[dict[str, Any]]:
    path = APP_DIR / "content" / "stories.json"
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
        qf = resolve_story_audio(root_dir, d, "question")
        audio = d.get("audio")
        choices = audio.get("choices", []) if isinstance(audio, dict) else []
        d["resolved_audio_path"] = str(af) if af else ""
        d["resolved_question_audio"] = qf.name if qf else None
        d["resolved_question_audio_path"] = str(qf) if qf else ""
        d["resolved_choices_audio_paths"] = [
            str(resolve_story_audio(root_dir, d, "choices", i) or "")
            for i in range(len(choices))
        ]
        normalized.append(d)
    return normalized
