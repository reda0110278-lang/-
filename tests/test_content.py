import json
from pathlib import Path
from src.core.media_helper import resolve_image_path

def test_stories_count_and_webp_refs():
    root = Path(__file__).resolve().parents[1]
    stories = json.loads((root / "src/content/stories.json").read_text(encoding="utf-8"))
    items = stories if isinstance(stories, list) else stories["stories"]
    assert len(items) == 60
    ids = [s["id"] for s in items]
    assert len(set(ids)) == 60
    img_dir = root / "src/assets/images"
    webps = {p.name for p in img_dir.rglob("*.webp")}
    assert len(webps) == 60
    for idx, s in enumerate(items, start=1):
        d = dict(s)
        d.setdefault("id", idx)
        d.setdefault("number", idx)
        resolved = Path(resolve_image_path(root, d))
        assert resolved.exists() and resolved.suffix.lower() == ".webp"
