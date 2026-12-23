from pathlib import Path
from src.core.storage import ProgressStorage

def test_save_and_load_roundtrip(tmp_path: Path):
    storage = ProgressStorage(tmp_path / "progress_v2.json")
    state = storage.load()
    state["stars"] = 12
    state["read_stories"] = [1, 2]
    storage.save(state)
    loaded = storage.load()
    assert loaded["stars"] == 12
    assert loaded["read_stories"] == [1, 2]
