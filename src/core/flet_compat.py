from typing import Any
import flet as ft

def _pick(module: Any, names: list[str]) -> Any:
    if module is None:
        return None
    for n in names:
        if hasattr(module, n):
            return getattr(module, n)
    return None

def align_val(name: str) -> Any:
    low = name.lower()
    for mod_name in ("Alignment", "alignment"):
        mod = getattr(ft, mod_name, None)
        val = _pick(mod, [name.upper(), low])
        if val is not None:
            return val
    return None

def pad_sym(horizontal: float = 0, vertical: float = 0) -> Any:
    for mod_name in ("Padding", "padding"):
        mod = getattr(ft, mod_name, None)
        fn = _pick(mod, ["symmetric", "Symmetric"])
        if callable(fn):
            try:
                return fn(horizontal=horizontal, vertical=vertical)
            except TypeError:
                pass
    return int(max(horizontal, vertical))

def margin_only(*, left: float = 0, top: float = 0, right: float = 0, bottom: float = 0) -> Any:
    for mod_name in ("Margin", "margin"):
        mod = getattr(ft, mod_name, None)
        fn = _pick(mod, ["only", "Only"])
        if callable(fn):
            try:
                return fn(left=left, top=top, right=right, bottom=bottom)
            except TypeError:
                pass
    return int(max(left, top, right, bottom))

def border_all(width: float, color: str) -> Any:
    for mod_name in ("Border", "border"):
        mod = getattr(ft, mod_name, None)
        fn = _pick(mod, ["all", "All"])
        if callable(fn):
            try:
                return fn(width, color)
            except TypeError:
                try:
                    return fn(width=width, color=color)
                except TypeError:
                    pass
    if hasattr(ft, "BorderSide"):
        try:
            side = ft.BorderSide(width, color)
            if hasattr(ft, "Border"):
                return ft.Border(side, side, side, side)
        except Exception:
            pass
    return None

def radius_all(r: float) -> Any:
    for mod_name in ("BorderRadius", "border_radius"):
        mod = getattr(ft, mod_name, None)
        fn = _pick(mod, ["all", "All"])
        if callable(fn):
            try:
                return fn(r)
            except TypeError:
                pass
    return r

def make_button(label: str, on_click, *, bg: str = "#0EA5E9", fg: str = "#FFFFFF", icon: Any = None, variant: str = "filled") -> ft.Control:
    row_items: list[ft.Control] = []
    if icon is not None:
        row_items.append(ft.Icon(icon, size=18, color=fg))
    row_items.append(ft.Text(label, color=fg, weight=ft.FontWeight.BOLD, size=14))
    content = ft.Row(row_items, tight=True, spacing=6)
    border = border_all(1.5, "#CBD5E1" if variant == "outlined" else bg)
    return ft.Container(
        content=content,
        bgcolor=bg,
        border=border,
        border_radius=radius_all(16),
        padding=pad_sym(16, 11),
        on_click=on_click,
    )
