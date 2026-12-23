import flet as ft
from src.core.flet_compat import border_all, make_button, pad_sym, radius_all

def build_back_button(on_back, label: str = "رجوع") -> ft.Control:
    icon = getattr(getattr(ft, "Icons", ft), "ARROW_FORWARD_ROUNDED", None) or getattr(getattr(ft, "Icons", ft), "ARROW_FORWARD", None)
    return make_button(label, lambda _: on_back(), bg="#FFFFFF", fg="#1E293B", icon=icon, variant="outlined")
