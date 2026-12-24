from pathlib import Path
import asyncio
import inspect
import subprocess
from typing import Any
import flet as ft
from core.media_helper import extract_media_name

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

    async def _call_player(self, method_name: str) -> None:
        fn = getattr(self._player, method_name, None)
        if callable(fn):
            result = fn()
            if inspect.isawaitable(result):
                await result

    async def play_clip(self, relative_or_name: Any) -> bool:
        """تشغيل صوت السؤال أو الاختيار دون المساس بتشغيل القصة."""
        try:
            resolved = self.resolve(relative_or_name)
            if not resolved:
                return False
            self._clip_request = getattr(self, "_clip_request", 0) + 1
            request = self._clip_request

            if self._player is None or self.backend != "flet_audio.service":
                ok, _ = self.play(resolved)
                return ok

            self._stop_windows_mp3()
            if self._player.src:
                try:
                    await self._call_player("pause")
                except Exception as exc:
                    self.last_error = f"{type(exc).__name__}: {exc}"
            if request != self._clip_request:
                return False  # ضغطة أحدث حلّت محل هذه

            source = str(resolved)
            replay = self._player.src == source
            self._player.src = source
            self._player.autoplay = True
            self._player.update()
            if replay:
                await self._call_player("play")
            self.current_track = resolved
            self.is_playing = True
            return True
        except Exception as exc:
            self.last_error = f"{type(exc).__name__}: {exc}"
            print(f"clip audio error: {self.last_error}")
            return False

    async def play_story(self, relative_or_name: Any) -> tuple[bool, str]:
        self._clip_request = getattr(self, "_clip_request", 0) + 1
        resolved = self.resolve(relative_or_name)
        replay = bool(resolved and self._player is not None and self._player.src == str(resolved))
        ok, msg = self.play(relative_or_name)
        if ok and replay and self.backend == "flet_audio.service":
            try:
                await self._call_player("play")
            except Exception as exc:
                self.last_error = f"{type(exc).__name__}: {exc}"
                print(f"story audio error: {self.last_error}")
        return ok, msg

    async def stop_async(self) -> None:
        self._clip_request = getattr(self, "_clip_request", 0) + 1
        self.is_playing = False
        self._stop_windows_mp3()
        if self._player is not None and self._player.src:
            try:
                await self._call_player("pause")
            except Exception as exc:
                self.last_error = f"{type(exc).__name__}: {exc}"
                print(f"stop audio error: {self.last_error}")

    def _on_audio_state(self, e: Any) -> None:
        if str(getattr(e.state, "value", e.state)).lower().endswith("completed"):
            self._clip_done = True

    async def play_then(self, first: Any, second: Any) -> None:
        """يشغّل المقطع الأول، ثم الثاني بعد انتهائه ما لم تحدث ضغطة أحدث."""
        start = getattr(self, "_clip_request", 0)
        expected = start + 1 if self.resolve(first) else start
        service = self._player is not None and self.backend == "flet_audio.service"
        if service:
            self._player.on_state_change = self._on_audio_state
        self._clip_done = False
        played = await self.play_clip(first)
        if getattr(self, "_clip_request", 0) != expected:
            return
        if played:
            # مسار Windows البديل لا يبلّغ بانتهاء المقطع، فننتظر 3 ثوانٍ
            for _ in range(150 if service else 30):
                if self._clip_done or self._clip_request != expected:
                    break
                await asyncio.sleep(0.1)
        if getattr(self, "_clip_request", 0) == expected:
            await self.play_clip(second)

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
