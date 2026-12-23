import json
from pathlib import Path
from src.core.audio_manager import AudioManager

def test_audio_manager_stop_and_resolve():
    root = Path(__file__).resolve().parents[1]
    audio_dir = root / "src/assets/audio"
    stories_raw = json.loads((root / "src/content/stories.json").read_text(encoding="utf-8"))
    stories = stories_raw if isinstance(stories_raw, list) else stories_raw.get("stories", [])
    assert len(stories) == 60

    mgr = AudioManager(audio_dir=audio_dir, page=None)
    sample = audio_dir / "story_008.mp3"
    assert sample.exists() and sample.stat().st_size > 0
    resolved = mgr.resolve("story_008.mp3")
    assert resolved is not None and resolved.exists()
    mgr.stop()
    assert mgr.is_playing is False
