from pathlib import Path
from typing import Any

from core.paths import APP_DIR, ASSETS_DIR

def extract_media_name(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        s = value.strip()
        return Path(s).name if s else None
    if isinstance(value, dict):
        for key in ("webp", "mp3", "path", "src", "file", "filename", "name", "url", "audio", "image"):
            if key in value and value[key]:
                res = extract_media_name(value[key])
                if res:
                    return res
    return None

def _find_by_name(base_dir: Path, filename: str) -> Path | None:
    direct = base_dir / filename
    if direct.exists() and direct.stat().st_size > 0:
        return direct
    for p in base_dir.rglob(filename):
        if p.is_file() and p.stat().st_size > 0:
            return p
    return None

def resolve_image_path(root_dir: Path, story: dict[str, Any]) -> str:
    assets_root = ASSETS_DIR
    images_root = assets_root / "images"
    name = extract_media_name(story.get("image"))
    candidates: list[str] = []
    if name:
        candidates.append(name)
        candidates.append(f"{Path(name).stem}.webp")
    sid = story.get("number") or story.get("id")
    if sid is not None:
        try:
            n = int(sid)
            candidates.append(f"story_{n:03d}.webp")
        except Exception:
            pass
    for cand in candidates:
        found = _find_by_name(images_root, cand)
        if found:
            return str(found)
    fallback = _find_by_name(images_root, "story_001.webp")
    return str(fallback) if fallback else ""


def resolve_story_audio(root_dir, story, key="story", choice_index=None):
    audio_root = ASSETS_DIR / "audio"
    audio = story.get("audio")
    value = audio.get(key) if isinstance(audio, dict) else (audio if key == "story" else None)
    if key == "choices":
        if not isinstance(value, list) or choice_index is None or choice_index >= len(value):
            return None
        value = value[choice_index]
    name = extract_media_name(value)
    if not name or not audio_root.exists():
        return None
    for candidate in (name, f"{Path(name).stem}.mp3"):
        found = _find_by_name(audio_root, Path(candidate).name)
        if found:
            return found
    return None

def resolve_audio_file(root_dir, story):
    return resolve_story_audio(root_dir, story, "story")

def resolve_audio_name(story):
    audio = story.get("audio")
    return extract_media_name(audio.get("story")) if isinstance(audio, dict) else extract_media_name(audio)

