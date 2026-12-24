import os
from pathlib import Path

# على الكمبيوتر هذا هو مجلد src، وعلى الهاتف هو جذر التطبيق المفكوك
APP_DIR = Path(__file__).resolve().parents[1]
_env_assets = os.getenv("FLET_ASSETS_DIR")
ASSETS_DIR = Path(_env_assets) if _env_assets and Path(_env_assets).is_dir() else APP_DIR / "assets"
