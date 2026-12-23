from pathlib import Path

def test_assets_sizes_and_no_png_in_v2():
    root = Path(__file__).resolve().parents[1]
    img_dir = root / "src/assets/images"
    audio_dir = root / "src/assets/audio"
    webps = list(img_dir.rglob("*.webp"))
    pngs = list(img_dir.rglob("*.png"))
    mp3s = list(audio_dir.rglob("*.mp3"))
    assert len(webps) == 60
    assert len(pngs) == 0
    assert len(mp3s) >= 60
    for w in webps:
        header = w.read_bytes()[:12]
        assert header[:4] == b"RIFF" and header[8:12] == b"WEBP"
