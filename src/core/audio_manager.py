from pathlib import Path
import subprocess
from typing import Any
import flet as ft
from src.core.media_helper import extract_media_name

try:
    import flet_audio as fa  # type: ignore
except Exception:
    fa = None


class AudioManager:
    def __init__(self, audio_dir: Path, page: ft.Page | None = None) -> None:
        self.audio_dir = audio_dir
        self.page = page
        self.current_track: Path | None = None
        self.is_playing: bool = False
        self._player: Any = None
        self._win_proc: subprocess.Popen | None = None
        self.backend: str = "uninitialized"
        self.last_error: str = ""
        self._init_service_player()

    def attach_page(self, page: ft.Page | None) -> None:
        if page is not None and page is not self.page:
            self.page = page
            self._init_service_player()

    def _init_service_player(self) -> None:
        if fa is None or self.page is None:
            self.backend = "windows_media_player"
            return
        try:
            player = fa.Audio(src=None, autoplay=False, volume=1.0)
            services = getattr(self.page, "services", None)
            if isinstance(services, list):
                if player not in services:
                    services.append(player)
                    if hasattr(self.page, "update"):
                        self.page.update()
            self._player = player
            self.backend = "flet_audio.service"
            self.last_error = ""
        except Exception as exc:
            self._player = None
            self.backend = "windows_media_player"
            self.last_error = f"{type(exc).__name__}: {exc}"

    def resolve(self, relative_or_name: Any) -> Path | None:
        if isinstance(relative_or_name, (str, Path)) and str(relative_or_name).strip():
            p = Path(str(relative_or_name))
            if p.is_absolute() and p.exists() and p.stat().st_size > 0:
                return p
        name = extract_media_name(relative_or_name)
        if not name:
            return None
        for c in [self.audio_dir / name, self.audio_dir / "stories" / name]:
            if c.exists() and c.stat().st_size > 0:
                return c
        for found in self.audio_dir.rglob(name):
            if found.is_file() and found.stat().st_size > 0:
                return found
        return None

    def _stop_windows_mp3(self) -> None:
        if self._win_proc is not None and self._win_proc.poll() is None:
            try:
                self._win_proc.terminate()
            except Exception:
                pass
        self._win_proc = None

    def play(self, relative_or_name: Any) -> tuple[bool, str]:
        resolved = self.resolve(relative_or_name)
        if not resolved:
            return False, "ملف الصوت غير موجود"
        self.current_track = resolved
        self.stop()

        if self._player is not None and self.backend == "flet_audio.service":
            try:
                self._player.src = str(resolved)
                self._player.autoplay = True
                if hasattr(self._player, "update"):
                    self._player.update()
                if hasattr(self._player, "play"):
                    self._player.play()
                self.is_playing = True
                return True, f"جاري التشغيل (flet_audio.service): {resolved.name}"
            except Exception as exc:
                self.last_error = f"{type(exc).__name__}: {exc}"
                self.backend = "windows_media_player"

        safe_path = str(resolved).replace("'", "''")
        ps_cmd = (
            "Add-Type -AssemblyName presentationCore; "
            "$p = New-Object System.Windows.Media.MediaPlayer; "
            f"$p.Open([Uri]::new('{safe_path}')); "
            "$timeout = 0; "
            "while (-not $p.NaturalDuration.HasTimeSpan -and $timeout -lt 30) { Start-Sleep -Milliseconds 100; $timeout++ } "
            "$p.Volume = 1.0; $p.Play(); "
            "Start-Sleep -Seconds 180"
        )
        try:
            self._win_proc = subprocess.Popen(
                ["powershell", "-NoProfile", "-STA", "-WindowStyle", "Hidden", "-Command", ps_cmd],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self.is_playing = True
            return True, f"جاري التشغيل (Windows): {resolved.name}"
        except Exception as exc:
            self.is_playing = False
            self.last_error = str(exc)
            return False, f"تعذر تشغيل الصوت: {exc}"

    def stop(self) -> None:
        self.is_playing = False
        self._stop_windows_mp3()
        if self._player is not None:
            for method_name in ("pause", "release", "stop"):
                fn = getattr(self._player, method_name, None)
                if callable(fn):
                    try:
                        fn()
                    except Exception:
                        pass
