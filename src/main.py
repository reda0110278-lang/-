from pathlib import Path
import flet as ft
from core.app_state import AppState
from core.audio_manager import AudioManager
from core.content_loader import load_stories

from core.paths import APP_DIR, ASSETS_DIR

def main(page: ft.Page) -> None:
    page.title = "مدينة الخير"
    page.rtl = True
    root_dir = Path(__file__).resolve().parents[1]
    state = AppState(root_dir=root_dir)
    state.audio = AudioManager(ASSETS_DIR / "audio", page=page)
    stories = load_stories(root_dir)

    from screens.views import build_view

    def render() -> None:
        page.views.clear()
        for entry in state.nav._stack:
            page.views.append(
                build_view(
                    route=entry.name,
                    params=entry.params,
                    state=state,
                    stories=stories,
                    navigate=navigate,
                    go_back=go_back,
                )
            )
        page.update()

    def navigate(route: str, params: dict | None = None) -> None:
        if state.audio:
            state.audio.stop()
        state.nav.push(route, params)
        render()

    def go_back() -> None:
        if state.audio:
            state.audio.stop()
        if state.nav.pop() is not None:
            render()

    def on_view_pop(e: ft.ViewPopEvent) -> None:
        go_back()

    page.on_view_pop = on_view_pop
    render()

if __name__ == "__main__":
    assets_dir = str(Path(__file__).resolve().parent / "assets")
    ft.run(main, assets_dir=assets_dir)
