RTL_ENABLED = True  # TextDirection.RTL
from typing import Any, Callable
import flet as ft
from components.back_button import build_back_button
from core.flet_compat import align_val, border_all, make_button, margin_only, pad_sym, radius_all
from core.app_state import AppState
from core.constants import APP_TITLE, MAIN_CHARACTERS, REGIONS, SECONDARY_CHARACTERS

REGION_META = {
    "بيت النظافة": ("#0EA5E9", "#E0F2FE", "العناية بالصحة والنظافة اليومية"),
    "حديقة الأخلاق": ("#10B981", "#D1FAE5", "الصدق والتعاون والرحمة بين الأصدقاء"),
    "عالم المعرفة": ("#6366F1", "#E0E7FF", "اكتشاف العلوم والأسئلة الممتعة"),
    "شارع السلامة": ("#F59E0B", "#FEF3C7", "قواعد الطريق والوقاية الذكية"),
    "مكتبة الحكايات": ("#EC4899", "#FCE7F3", "60 قصة مصورة بصوت وقيم"),
    "مركز المهارات": ("#8B5CF6", "#EDE9FE", "تحديات ذكاء وإبداع متدرجة"),
}


def _pill_btn(label: str, bg: str, fg: str, on_click, icon=None) -> ft.Control:
    children = []
    if icon is not None:
        children.append(ft.Icon(icon, size=18, color=fg))
    children.append(ft.Text(label, color=fg, weight=ft.FontWeight.BOLD, size=14))
    return ft.Container(
        content=ft.Row(children, tight=True, spacing=6),
        bgcolor=bg,
        border_radius=radius_all(16),
        padding=pad_sym(16, 11),
        on_click=on_click,
    )

def _pill_btn(label: str, bg: str, fg: str, on_click, icon=None) -> ft.Control:
    variant = "outlined" if bg in ("#FFFFFF", "#F8FAFC", "#E2E8F0") and fg == "#0F172A" else "filled"
    return make_button(label, on_click, bg=bg, fg=fg, icon=icon, variant=variant)

def _shell(
    title: str,
    subtitle: str,
    body: ft.Control,
    on_back: Callable[[], None] | None,
    accent: str = "#0EA5E9",
    badge_text: str | None = None,
    extra_actions: list[ft.Control] | None = None,
) -> ft.View:
    leading = build_back_button(on_back) if on_back else None
    actions = list(extra_actions or [])
    if badge_text:
        actions.append(
            ft.Container(
                content=ft.Text(badge_text, color="#0F172A", weight=ft.FontWeight.BOLD, size=12),
                bgcolor="#FEF08A",
                border_radius=radius_all(12),
                padding=pad_sym(10, 6),
                margin=margin_only(left=8),
            )
        )
    appbar = ft.AppBar(
        title=ft.Column([ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color="#0F172A"), ft.Text(subtitle, size=11, color="#475569")], spacing=0, tight=True),
        leading=leading,
        leading_width=105 if leading else None,
        actions=actions,
        bgcolor="#FFFFFF",
        elevation=1,
    )
    return ft.View(
        route="/" + title,
        bgcolor="#F1F5F9",
        appbar=appbar,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Container(
                content=body,
                padding=pad_sym(18, 16),
                expand=True,
            )
        ],
    )

def build_view(
    route: str,
    params: dict[str, Any],
    state: AppState,
    stories: list[dict[str, Any]],
    navigate: Callable[[str, dict[str, Any] | None], None],
    go_back: Callable[[], None],
) -> ft.View:
    d = state.data
    hud_badge = f" {d.get('stars', 0)} | Lv.{d.get('level', 1)}"

    if route == "library":
        categories = ["الكل"] + sorted({str(s.get("category", "عام")) for s in stories if s.get("category")})
        selected_cat = {"val": "الكل"}
        grid = ft.ResponsiveRow(run_spacing=14, spacing=14)

        def rebuild_cards(do_update: bool = False) -> None:
            grid.controls.clear()
            filtered = stories if selected_cat["val"] == "الكل" else [s for s in stories if str(s.get("category")) == selected_cat["val"]]
            read_set = set(state.data.get("read_stories", []))
            for s in filtered:
                sid = s["id"]
                is_read = sid in read_set
                img_src = s.get("resolved_image") or ""
                grid.controls.append(
                    ft.Container(
                        col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
                        bgcolor="#FFFFFF",
                        border_radius=radius_all(20),
                        border=border_all(1.5, "#10B981" if is_read else "#E2E8F0"),
                        padding=10,
                        content=ft.Column(
                            [
                                ft.Stack(
                                    [
                                        ft.Image(src=img_src, height=145, width=float("inf"), fit=ft.BoxFit.COVER, border_radius=radius_all(14)),
                                        ft.Container(
                                            content=ft.Text("مقروءة " if is_read else f"#{s.get('number', sid)}", size=11, color="#FFFFFF", weight=ft.FontWeight.BOLD),
                                            bgcolor="#10B981" if is_read else "#0F172A",
                                            border_radius=radius_all(10),
                                            padding=pad_sym(8, 4),
                                            right=8,
                                            top=8,
                                        ),
                                    ]
                                ),
                                ft.Text(s.get("title", "قصة"), size=15, weight=ft.FontWeight.BOLD, color="#0F172A", max_lines=2),
                                ft.Text(str(s.get("category", "")), size=12, color="#64748B"),
                                _pill_btn("اقرأ القصة", "#0EA5E9", "#FFFFFF", lambda _, i=sid: navigate("story", {"id": i})),
                            ],
                            spacing=8,
                        ),
                    )
                )
            if do_update and getattr(grid, "page", None) is not None:
                grid.update()

        def set_cat(cat: str) -> None:
            selected_cat["val"] = cat
            rebuild_cards(True)

        tabs_bar = ft.Row(wrap=True, spacing=8, run_spacing=8)

        def rebuild_tabs(do_update: bool = False) -> None:
            tabs_bar.controls.clear()
            for cat in categories[:7]:
                active = cat == selected_cat["val"]
                btn = ft.Container(
                    content=ft.Text(
                        cat,
                        color="#FFFFFF" if active else "#0F172A",
                        weight=ft.FontWeight.BOLD,
                        size=14,
                    ),
                    bgcolor="#0F172A" if active else "#FFFFFF",
                    border=border_all(2, "#0284C7" if active else "#CBD5E1"),
                    border_radius=radius_all(16),
                    padding=pad_sym(16, 10),
                    on_click=lambda _, c=cat: set_cat(c),
                )
                tabs_bar.controls.append(btn)
            if do_update and getattr(tabs_bar, "page", None) is not None:
                tabs_bar.update()

        def set_cat(cat: str) -> None:
            selected_cat["val"] = cat
            rebuild_tabs(True)
            rebuild_cards(True)

        rebuild_tabs(False)
        rebuild_cards(False)
        body = ft.Column([tabs_bar, grid], spacing=14)
        return _shell("مكتبة الحكايات", f"{len(stories)} قصة مصورة  اختر فئة أو ابدأ القراءة", body, go_back, accent="#EC4899", badge_text=hud_badge)

    if route == "story":
        sid = params.get("id", 1)
        story = next((s for s in stories if s["id"] == sid), stories[0])
        img_src = story.get("resolved_image") or ""
        audio_path = state.audio.resolve(story.get("resolved_audio_path") or story.get("resolved_audio")) if state.audio else None
        backend_lbl = getattr(state.audio, "backend", "unavailable")
        audio_status = ft.Text(f"الصوت: {audio_path.name if audio_path else 'غير متاح'} | المشغّل: {backend_lbl}", size=12, color="#0369A1", weight=ft.FontWeight.BOLD)

        async def on_play_audio(_) -> None:
            if not state.audio:
                return
            ok, msg = await state.audio.play_story(audio_path)
            audio_status.value = msg
            audio_status.color = "#065F46" if ok else "#991B1B"
            audio_status.update()

        async def on_stop_audio(_) -> None:
            if not state.audio:
                return
            await state.audio.stop_async()
            audio_status.value = "تم إيقاف الصوت"
            audio_status.color = "#475569"
            audio_status.update()
        feedback = ft.Container(visible=False, bgcolor="#ECFDF5", border_radius=radius_all(14), padding=12, content=ft.Text("", weight=ft.FontWeight.BOLD, color="#065F46"))

        def answer(idx: int) -> None:
            txt = feedback.content
            feedback.visible = True
            if idx == story.get("correct_index", 0):
                state.award_story(story["id"])
                feedback.bgcolor = "#ECFDF5"
                txt.color = "#065F46"
                txt.value = f"أحسنت! {story.get('lesson', '')} (+2 نجمة)"
            else:
                feedback.bgcolor = "#FEF2F2"
                txt.color = "#991B1B"
                txt.value = "محاولة جميلة! اقرأ القصة مرة أخرى واختر الإجابة الأنسب."
            feedback.update()

        question_audio = story.get("resolved_question_audio_path")
        choices_audio = story.get("resolved_choices_audio_paths") or []

        async def on_question_click(_) -> None:
            if state.audio:
                await state.audio.play_clip(question_audio)

        def make_choice_handler(idx: int):
            async def on_choice_click(_) -> None:
                answer(idx)
                correct = idx == story.get("correct_index", 0)
                for number, button in enumerate(choices):
                    fill, edge = "#F8FAFC", "#CBD5E1"
                    if number == idx:
                        fill, edge = ("#BBF7D0", "#16A34A") if correct else ("#FECACA", "#DC2626")
                    button.bgcolor = fill
                    button.border = border_all(1.5 if number != idx else 3, edge)
                    button.update()
                if state.audio:
                    choice_audio = choices_audio[idx] if idx < len(choices_audio) else None
                    result_name = "أحسنت.mp3" if correct else "حاول مرة أخرى.mp3"
                    await state.audio.play_then(choice_audio, state.audio.audio_dir / result_name)

            return on_choice_click

        choices = [
            _pill_btn(c, "#F8FAFC", "#0F172A", make_choice_handler(idx))
            for idx, c in enumerate(story.get("choices", []))
        ]
        hero = ft.Container(
            bgcolor="#FFFFFF",
            border_radius=radius_all(22),
            padding=16,
            content=ft.Column(
                [
                    ft.Image(src=img_src, height=260, width=float("inf"), fit=ft.BoxFit.CONTAIN, border_radius=radius_all(16)),
                    ft.Row(
                        [
                            ft.Text(story.get("title", ""), size=22, weight=ft.FontWeight.BOLD, color="#0F172A", expand=True),
                            ft.Row(
                                [
                                    _pill_btn("تشغيل الصوت", "#0284C7", "#FFFFFF", on_play_audio),
                                    _pill_btn("إيقاف", "#E2E8F0", "#0F172A", on_stop_audio),
                                ],
                                spacing=6,
                            ),
                        ]
                    ),
                    ft.Text(story.get("text", ""), size=17, color="#1E293B"),
                    audio_status,
                ],
                spacing=12,
            ),
        )
        quiz = ft.Container(
            bgcolor="#FFFFFF",
            border_radius=radius_all(22),
            padding=16,
            content=ft.Column(
                [
                    ft.Text("سؤال الفهم", size=17, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Container(
                        content=ft.Text(story.get("question", ""), size=15, color="#334155"),
                        on_click=on_question_click,
                    ),
                    ft.Column(choices, spacing=8),
                    feedback,
                ],
                spacing=10,
            ),
        )
        return _shell(story.get("title", "قصة"), str(story.get("category", "حكاية")), ft.Column([hero, quiz], spacing=14), go_back, badge_text=hud_badge)

    if route == "region":
        region_name = params.get("name", REGIONS[0])
        accent, tint, desc = REGION_META.get(region_name, ("#0EA5E9", "#E0F2FE", ""))
        acts = [
            ("مهمة التفاعل اليومية", "act_1", "رتّب السلوك الصحيح وادعم أصدقاء المنطقة.", "تحدي عملي"),
            ("تطبيق القيمة في المدينة", "act_2", "اختر التصرف الأفضل في موقف واقعي داخل المنطقة.", "تقييم سريع"),
        ]
        cards = [
            ft.Container(
                bgcolor="#FFFFFF",
                border_radius=radius_all(18),
                padding=16,
                border=border_all(1.5, "#E2E8F0"),
                content=ft.Row(
                    [
                        ft.Column(
                            [
                                ft.Text(title, size=17, weight=ft.FontWeight.BOLD, color="#0F172A"),
                                ft.Text(detail, size=13, color="#475569"),
                            ],
                            expand=True,
                            spacing=4,
                        ),
                        _pill_btn("ابدأ النشاط", accent, "#FFFFFF", lambda _, a=aid, t=title, det=detail: navigate("activity", {"id": a, "region": region_name, "title": t, "details": det})),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
            )
            for title, aid, detail, _ in acts
        ]
        banner = ft.Container(
            bgcolor=tint,
            border_radius=radius_all(20),
            padding=18,
            content=ft.Column([ft.Text(region_name, size=22, weight=ft.FontWeight.BOLD, color="#0F172A"), ft.Text(desc, size=14, color="#334155")], spacing=4),
        )
        return _shell(region_name, desc, ft.Column([banner] + cards, spacing=12), go_back, accent=accent, badge_text=hud_badge)

    if route == "activity":
        act_id = params.get("id", "act_1")
        region_name = params.get("region", REGIONS[0])
        title = params.get("title", "نشاط")
        accent, _, _ = REGION_META.get(region_name, ("#0EA5E9", "#E0F2FE", ""))
        status_box = ft.Container(visible=False, bgcolor="#ECFDF5", border_radius=radius_all(14), padding=12, content=ft.Text("", weight=ft.FontWeight.BOLD, color="#065F46"))

        def finish(_) -> None:
            state.complete_activity(act_id, region_name)
            status_box.visible = True
            status_box.content.value = "رائع! تم إكمال النشاط وحفظ النجوم وفتح المنطقة التالية."
            status_box.update()

        card = ft.Container(
            bgcolor="#FFFFFF",
            border_radius=radius_all(22),
            padding=20,
            content=ft.Column(
                [
                    ft.Text(f"منطقة {region_name}", size=13, weight=ft.FontWeight.BOLD, color=accent),
                    ft.Text(title, size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(params.get("details", ""), size=15, color="#334155"),
                    ft.Row(
                        [
                            _pill_btn("إتمام وحفظ (+3 )", "#10B981", "#FFFFFF", finish),
                            _pill_btn("تفاصيل المهمة", "#E2E8F0", "#0F172A", lambda _: navigate("details", {"id": act_id, "region": region_name, "title": title})),
                        ],
                        wrap=True,
                        spacing=10,
                    ),
                    status_box,
                ],
                spacing=12,
            ),
        )
        return _shell(title, region_name, card, go_back, accent=accent, badge_text=hud_badge)

    if route == "details":
        card = ft.Container(
            bgcolor="#FFFFFF",
            border_radius=radius_all(22),
            padding=20,
            content=ft.Column(
                [
                    ft.Text(params.get("title", "تفاصيل"), size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(f"المنطقة: {params.get('region', '')}", size=15, color="#334155"),
                    ft.Text(f"الأبطال المشاركون: {'  '.join(MAIN_CHARACTERS)}", size=14, color="#0F172A"),
                ],
                spacing=10,
            ),
        )
        return _shell("تفاصيل النشاط", "معلومات إضافية", card, go_back, badge_text=hud_badge)

    if route == "parent":
        stats = [
            ("النجوم", str(d.get("stars", 0)), "#FEF08A"),
            ("النقاط", str(d.get("points", 0)), "#DBEAFE"),
            ("المستوى", str(d.get("level", 1)), "#DCFCE7"),
            ("القصص المقروءة", f"{len(d.get('read_stories', []))}/{len(stories)}", "#FCE7F3"),
            ("الأنشطة المكتملة", str(len(d.get("completed_activities", []))), "#EDE9FE"),
        ]
        row = ft.ResponsiveRow(
            [
                ft.Container(
                    col={"xs": 6, "md": 4},
                    bgcolor=bg,
                    border_radius=radius_all(18),
                    padding=16,
                    content=ft.Column([ft.Text(lbl, size=13, color="#334155"), ft.Text(val, size=24, weight=ft.FontWeight.BOLD, color="#0F172A")], spacing=4),
                )
                for lbl, val, bg in stats
            ],
            run_spacing=12,
            spacing=12,
        )
        card = ft.Container(
            bgcolor="#FFFFFF",
            border_radius=radius_all(22),
            padding=18,
            content=ft.Column(
                [
                    ft.Text("المناطق المفتوحة", size=16, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text("  ".join(d.get("unlocked_regions", [])), size=14, color="#334155"),
                ],
                spacing=8,
            ),
        )
        return _shell("ركن الأهل", "لوحة متابعة مستقلة لبيانات V2", ft.Column([row, card], spacing=14), go_back, badge_text=hud_badge)

    # الشاشة الرئيسية التفاعلية للمدينة
    unlocked = set(d.get("unlocked_regions", ["بيت النظافة"]))
    hero = ft.Container(
        border_radius=radius_all(24),
        padding=22,
        gradient=ft.LinearGradient(colors=["#0284C7", "#0EA5E9", "#10B981"], begin=align_val('TOP_RIGHT'), end=align_val('BOTTOM_LEFT')),
        content=ft.Column(
            [
                ft.Text(f"أهلًا بكم في {APP_TITLE}", size=26, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                ft.Text(f"أبطال المدينة: {'  '.join(MAIN_CHARACTERS)}", size=15, color="#F0F9FF"),
                ft.Text(f"الأصدقاء: {'  '.join(SECONDARY_CHARACTERS)}", size=12, color="#DCFCE7"),
                ft.Row(
                    [
                        _pill_btn("مكتبة الحكايات (60)", "#FFFFFF", "#0F172A", lambda _: navigate("library", {})),
                        _pill_btn("ركن الأهل", "#FEF08A", "#0F172A", lambda _: navigate("parent", {})),
                    ],
                    wrap=True,
                    spacing=10,
                ),
            ],
            spacing=8,
        ),
    )

    region_cards = []
    for r in REGIONS:
        accent, tint, desc = REGION_META.get(r, ("#0EA5E9", "#E0F2FE", ""))
        is_open = r in unlocked
        region_cards.append(
            ft.Container(
                col={"xs": 12, "sm": 6, "md": 4},
                bgcolor="#FFFFFF",
                border_radius=radius_all(22),
                padding=16,
                border=border_all(2, accent if is_open else "#CBD5E1"),
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Container(bgcolor=tint, border_radius=radius_all(12), padding=10, content=ft.Icon(ft.Icons.LOCATION_CITY_ROUNDED, color=accent, size=24)),
                                ft.Container(
                                    bgcolor="#DCFCE7" if is_open else "#F1F5F9",
                                    border_radius=radius_all(10),
                                    padding=pad_sym(10, 4),
                                    content=ft.Text("مفتوحة" if is_open else "متاحة للتحدي", size=11, weight=ft.FontWeight.BOLD, color="#166534" if is_open else "#475569"),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(r, size=18, weight=ft.FontWeight.BOLD, color="#0F172A"),
                        ft.Text(desc, size=13, color="#475569", max_lines=2),
                        _pill_btn("دخول المنطقة", accent, "#FFFFFF", lambda _, name=r: navigate("region", {"name": name})),
                    ],
                    spacing=10,
                ),
            )
        )

    return _shell(
        APP_TITLE,
        "عالم تفاعلي عربي للأطفال",
        ft.Column([hero, ft.ResponsiveRow(region_cards, run_spacing=14, spacing=14)], spacing=16),
        None,
        badge_text=hud_badge,
    )
