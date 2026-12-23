"""Grouped sidebar, section header, and pinned keycap footer chrome for SettingsWindow."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from typing import Any

from ravan import __version__
from ravan.core.i18n import t
from ravan.ui.theme import Palette, get_ui_font
from ravan.ui.widgets import FluentEntry, FluentPillButton, get_icon

SECTION_SUBTITLES_EN: dict[int, str] = {
    0: "Manage appearance, Windows integration, and Persian typing.",
    1: "Automatically detect and repair text typed in the wrong keyboard layout.",
    2: "Customize how suggestions look while you type.",
    3: "Configure global keyboard shortcuts for layout conversion and tools.",
    4: "Keep Ravaan inactive inside specific applications or games.",
    5: "Tailor typing behavior automatically per active application.",
    6: "Create text expansion triggers and browse offline community packs.",
    7: "Synchronize personal vocabulary and snippets via Gist or WebDAV.",
    8: "Configure AI providers and local offline Whisper voice dictation.",
    9: "Version details, local-first privacy architecture, and capabilities.",
}

SECTION_SUBTITLES_FA: dict[int, str] = {
    0: "مدیریت ظاهر برنامه، یکپارچگی با ویندوز و ابزارهای هوشمند تایپ فارسی.",
    1: "تشخیص و اصلاح خودکار متن‌هایی که با زبان اشتباه کیبورد تایپ شده‌اند.",
    2: "سفارشی‌سازی ظاهر و رفتار پنجرهٔ پیشنهادها هنگام تایپ.",
    3: "تنظیم میان‌برهای سراسری کیبورد برای تبدیل چیدمان و ابزارها.",
    4: "غیرفعال نگه داشتن روان در برنامه‌ها یا بازی‌های مشخص.",
    5: "تنظیم خودکار رفتار تایپ به تفکیک هر برنامه.",
    6: "ساخت میان‌برهای متنی و مرور بسته‌های آمادهٔ مخزن Hub.",
    7: "همگام‌سازی واژگان شخصی و اسنیپت‌ها از طریق Gist یا WebDAV.",
    8: "پیکربندی هوش مصنوعی و دیکتهٔ صوتی آفلاین Whisper.",
    9: "مشخصات نسخه، معماری حریم خصوصی محلی و قابلیت‌ها.",
}


def make_keycap(parent: tk.Misc, key_text: str, bg: str, border: str, fg: str) -> tk.Label:
    """Create a subtle bordered keycap chip for shortcut hints."""
    return tk.Label(
        parent,
        text=key_text,
        bg=bg,
        fg=fg,
        font=get_ui_font(size=8, bold=True, rtl=False),
        padx=6,
        pady=1,
        bd=0,
        highlightthickness=1,
        highlightbackground=border,
    )


class NavRowButton(tk.Frame):
    """Grouped sidebar navigation row with leading mint active indicator bar."""

    def __init__(
        self,
        parent: tk.Misc,
        title: str,
        icon_name: str,
        rail_bg: str,
        hover_bg: str,
        active_bg: str,
        active_bar: str,
        fg_normal: str,
        fg_active: str,
        icon_muted: str,
        icon_active: str,
        dpi: float,
        rtl: bool,
        command: Callable[[], None],
        master_root: tk.Misc,
    ) -> None:
        super().__init__(parent, bg=rail_bg, bd=0, highlightthickness=0, cursor="hand2")
        self._rail_bg, self._hover_bg, self._active_bg = rail_bg, hover_bg, active_bg
        self._active_bar, self._fg_normal, self._fg_active = active_bar, fg_normal, fg_active
        self._icon_name, self._icon_muted, self._icon_active = icon_name, icon_muted, icon_active
        self._dpi, self._rtl, self._command, self._master_root = dpi, rtl, command, master_root
        self._active = False
        self._initialized = False
        self._compact: bool | None = None
        self._state = "normal"
        self._icon_muted_photo = get_icon(self._icon_name, size=15, color=icon_muted, dpi=dpi, master=master_root)
        self._icon_active_photo = get_icon(self._icon_name, size=15, color=icon_active, dpi=dpi, master=master_root)
        self._icon_photo: Any = self._icon_muted_photo

        side = "right" if rtl else "left"
        self._bar = tk.Frame(self, width=3, bg=rail_bg, bd=0, highlightthickness=0)
        self._bar.pack(side=side, fill="y", padx=(4, 0) if rtl else (0, 6), pady=4)

        self._ic_lbl = tk.Label(self, bg=rail_bg, bd=0)
        self._ic_lbl.pack(side=side, padx=(4, 6) if rtl else (6, 8), pady=7)

        self._txt_lbl = tk.Label(
            self,
            text=title,
            bg=rail_bg,
            fg=fg_normal,
            font=get_ui_font(size=9, bold=False, rtl=rtl),
            anchor="e" if rtl else "w",
        )
        self._txt_lbl.pack(side=side, fill="x", expand=True, pady=7, padx=(6, 0) if rtl else (0, 6))

        for w in (self, self._bar, self._ic_lbl, self._txt_lbl):
            w.bind("<Button-1>", self._on_click)
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
        self.set_active(False)

    def _on_click(self, _e: Any = None) -> str:
        if self._state != "disabled":
            self._command()
        return "break"

    def invoke(self) -> None:
        self._on_click()

    def _on_enter(self, _e: Any = None) -> None:
        if self._state != "disabled" and not self._active:
            self._apply_bg(self._hover_bg)

    def _on_leave(self, _e: Any = None) -> None:
        if self._state != "disabled" and not self._active:
            self._apply_bg(self._rail_bg)

    def _apply_bg(self, bg_col: str) -> None:
        super().configure(bg=bg_col)
        self._ic_lbl.configure(bg=bg_col)
        self._txt_lbl.configure(bg=bg_col)
        if not self._active:
            self._bar.configure(bg=bg_col)

    def set_active(self, active: bool) -> None:
        if self._initialized and self._active == active and self._state != "disabled":
            return
        self._initialized = True
        self._active = active
        bg_col = self._active_bg if active else self._rail_bg
        fg_col = self._fg_active if active else self._fg_normal
        self._icon_photo = self._icon_active_photo if active else self._icon_muted_photo
        super().configure(bg=bg_col)
        self._bar.configure(bg=self._active_bar if active else bg_col)
        self._ic_lbl.configure(bg=bg_col, image=self._icon_photo if self._icon_photo else "")
        self._txt_lbl.configure(bg=bg_col, fg=fg_col, font=get_ui_font(size=9, bold=active, rtl=self._rtl))

    def set_compact(self, compact: bool) -> None:
        if self._compact is compact:
            return
        self._compact = compact
        pad_y = 3 if compact else 7
        self._ic_lbl.pack_configure(pady=pad_y)
        self._txt_lbl.pack_configure(pady=pad_y)

    def config(self, **kwargs: Any) -> None:  # type: ignore[override]
        if "state" in kwargs:
            new_st = str(kwargs.pop("state"))
            if new_st != self._state:
                self._state = new_st
                super().configure(cursor="arrow" if self._state == "disabled" else "hand2")
                if self._state == "disabled":
                    self._apply_bg(self._rail_bg)
                    self._txt_lbl.configure(fg=self._icon_muted)
                else:
                    self._initialized = False
                    self.set_active(self._active)
        for k in ("bg", "fg", "disabledforeground", "activebackground", "activeforeground", "font", "image"):
            kwargs.pop(k, None)
        if kwargs:
            super().configure(**kwargs)

    configure = config


def build_footer_bar(win: Any, parent: tk.Misc, palette: Palette, rtl: bool) -> tk.Frame:
    """Build pinned bottom action bar with keycap shortcut hints and Save/Close pills."""
    is_dark = palette.name in ("dark", "high_contrast")
    foot_bg = "#10161A" if palette.name == "dark" else palette.bg_surface
    kc_bg = "#1A232A" if is_dark else "#E8EEF1"
    footer_bar = tk.Frame(
        parent,
        bg=foot_bg,
        highlightthickness=1,
        highlightbackground=palette.border_subtle,
        padx=18,
        pady=10,
    )
    footer_bar.pack(side="bottom", fill="x")
    btn_side, hint_side = ("left", "right") if rtl else ("right", "left")

    hints_frm = tk.Frame(footer_bar, bg=foot_bg)
    hints_frm.pack(side=hint_side)
    pairs = (
        [("Ctrl+Enter", "ذخیره"), ("Esc", "بستن"), ("Ctrl+Tab", "بخش بعدی")]
        if rtl
        else [("Ctrl+Enter", "Save"), ("Esc", "Close"), ("Ctrl+Tab", "Switch section")]
    )
    for key_lbl, desc_lbl in pairs:
        make_keycap(hints_frm, key_lbl, kc_bg, palette.border_subtle, palette.fg).pack(side=hint_side, padx=(4, 4))
        tk.Label(
            hints_frm,
            text=desc_lbl,
            bg=foot_bg,
            fg=palette.subtext,
            font=get_ui_font(size=8, rtl=rtl),
        ).pack(side=hint_side, padx=(0, 12) if not rtl else (12, 0))

    win._saved_label = tk.Label(
        footer_bar, text="", bg=foot_bg, fg=palette.success, font=get_ui_font(size=9, bold=True, rtl=rtl)
    )
    win._saved_label.pack(side=btn_side, padx=10)
    FluentPillButton(
        footer_bar,
        text=t("settings.btn_close", "Close"),
        variant="secondary",
        palette=palette,
        parent_bg=foot_bg,
        rtl=rtl,
        width=84,
        height=32,
        command=win._close,
    ).pack(side=btn_side, padx=4)
    FluentPillButton(
        footer_bar,
        text=t("settings.btn_save", "Save Settings"),
        icon="check",
        variant="primary",
        palette=palette,
        parent_bg=foot_bg,
        rtl=rtl,
        width=136,
        height=32,
        command=win._save,
    ).pack(side=btn_side, padx=4)
    return footer_bar


def build_sidebar_and_header(
    win: Any,
    frm: tk.Misc,
    palette: Palette,
    dpi: float,
    rtl: bool,
    nav_items: list[tuple[Any, str, str, list[str]]],
    on_select: Callable[[int], None],
) -> tuple[tk.Frame, tk.Label, tk.Label, Callable[[int], None]]:
    """Build grouped sidebar rail and clean top section header with search pill."""
    high_contrast = palette.name == "high_contrast"
    is_light = palette.name == "light"
    rail = palette.bg_surface if high_contrast else ("#EBF1F3" if is_light else "#11171B")
    ink = palette.fg if (high_contrast or is_light) else "#DCE6EC"
    muted = palette.subtext if (high_contrast or is_light) else "#7B8C98"
    group_fg = palette.subtext if (high_contrast or is_light) else "#6D7F8C"
    selected_bg = palette.highlight if high_contrast else ("#D9F2E8" if is_light else "#1B352F")
    selected_fg = palette.highlight_fg if high_contrast else ("#0A543D" if is_light else "#FFFFFF")
    active_bar = palette.accent if (high_contrast or is_light) else "#7EE2B8"
    hover = palette.button_hover if (high_contrast or is_light) else "#182228"
    side = "right" if rtl else "left"

    sidebar = tk.Frame(
        frm, bg=rail, width=220, padx=12, pady=16, highlightthickness=1, highlightbackground=palette.border_subtle
    )
    sidebar.pack(side=side, fill="y")
    sidebar.pack_propagate(False)

    brand = tk.Frame(sidebar, bg=rail)
    brand.pack(fill="x", padx=4, pady=(0, 16))
    badge_bg = palette.badge_bg if (high_contrast or is_light) else "#18332C"
    badge_bd = palette.border_subtle if (high_contrast or is_light) else "#295246"
    logo_box = tk.Frame(brand, bg=badge_bg, padx=7, pady=7, highlightthickness=1, highlightbackground=badge_bd)
    logo_box.pack(side=side, padx=(10, 0) if rtl else (0, 10))
    win._brand_icon = get_icon("feather", size=18, color=active_bar, dpi=dpi, master=win._root)
    tk.Label(logo_box, image=win._brand_icon, bg=badge_bg, bd=0).pack()

    brand_txt = tk.Frame(brand, bg=rail)
    brand_txt.pack(side=side, fill="x")
    tk.Label(
        brand_txt,
        text="روان" if rtl else "Ravaan",
        bg=rail,
        fg=selected_fg if not high_contrast else ink,
        font=get_ui_font(size=12, bold=True, rtl=rtl),
        anchor="e" if rtl else "w",
    ).pack(fill="x")
    tk.Label(
        brand_txt,
        text=f"v{__version__}",
        fg=muted,
        bg=rail,
        font=get_ui_font(size=8),
        anchor="e" if rtl else "w",
    ).pack(fill="x")

    groups = {
        0: "ترجیحات" if rtl else "PREFERENCES",
        3: "جریان کار" if rtl else "WORKFLOW",
        7: "بیشتر" if rtl else "MORE",
    }
    group_labels: list[tk.Label] = []
    win._nav_buttons = []
    for idx, (_tab_outer, icon_name, title, _kws) in enumerate(nav_items):
        if idx in groups:
            glbl = tk.Label(
                sidebar,
                text=groups[idx],
                bg=rail,
                fg=group_fg,
                font=get_ui_font(size=8, bold=True, rtl=rtl),
                anchor="e" if rtl else "w",
                padx=6,
            )
            glbl.pack(fill="x", pady=(12 if idx > 0 else 2, 4))
            group_labels.append(glbl)
        row_btn = NavRowButton(
            sidebar,
            title=title,
            icon_name=icon_name,
            rail_bg=rail,
            hover_bg=hover,
            active_bg=selected_bg,
            active_bar=active_bar,
            fg_normal=ink,
            fg_active=selected_fg,
            icon_muted=muted,
            icon_active=active_bar,
            dpi=dpi,
            rtl=rtl,
            command=lambda i=idx: on_select(i),
            master_root=win._root,
        )
        row_btn.pack(fill="x", pady=1)
        win._nav_buttons.append(row_btn)

    fit_state: dict[str, bool | None] = {"compact": None}

    def _fit_sidebar(event: tk.Event) -> None:
        compact = event.height < 560 * dpi
        if fit_state["compact"] is compact:
            return
        fit_state["compact"] = compact
        for btn in win._nav_buttons:
            btn.set_compact(compact)
        for idx_g, gl in enumerate(group_labels):
            gl.pack_configure(pady=(6 if idx_g > 0 else 1, 2) if compact else (12 if idx_g > 0 else 2, 4))

    sidebar.bind("<Configure>", _fit_sidebar)

    content_host = tk.Frame(frm, bg=palette.bg_base, padx=22, pady=14)
    content_host.pack(fill="both", expand=True)

    header = tk.Frame(content_host, bg=palette.bg_base)
    header.pack(fill="x", pady=(0, 12))

    title_col = tk.Frame(header, bg=palette.bg_base)
    title_col.pack(side=side, fill="x", expand=True)
    heading = tk.Label(
        title_col,
        bg=palette.bg_base,
        fg=palette.fg,
        font=get_ui_font(size=18, bold=True, rtl=rtl),
        anchor="e" if rtl else "w",
    )
    heading.pack(fill="x")
    subheading = tk.Label(
        title_col,
        bg=palette.bg_base,
        fg=palette.subtext,
        font=get_ui_font(size=9, rtl=rtl),
        anchor="e" if rtl else "w",
    )
    subheading.pack(fill="x", pady=(2, 0))

    search_wrap = tk.Frame(header, bg=palette.bg_interactive, highlightthickness=1, highlightbackground=palette.border_subtle, padx=4, pady=2)
    search_wrap.pack(side="left" if rtl else "right", anchor="n", pady=4)
    win._search_var = tk.StringVar(value="")
    win._search_entry = FluentEntry(
        search_wrap,
        textvariable=win._search_var,
        placeholder="جستجو در تنظیمات" if rtl else "Search settings",
        width=20,
        palette=palette,
        rtl=rtl,
        leading_icon="search",
        clearable=True,
    )
    win._search_entry.configure(highlightthickness=0)
    win._search_entry.pack(side=side)
    kc_bg = "#1D262E" if palette.name in ("dark", "high_contrast") else "#E6ECEF"
    make_keycap(search_wrap, "Ctrl+F", kc_bg, palette.border_subtle, palette.subtext).pack(
        side="left" if rtl else "right", padx=4
    )
    win._root.bind("<Control-f>", lambda _: win._search_entry.entry.focus_set())

    nav_state = {"active": -1}

    def _update_nav_highlight(active_idx: int) -> None:
        if nav_state["active"] == active_idx:
            return
        nav_state["active"] = active_idx
        heading.configure(text=nav_items[active_idx][2])
        subs = SECTION_SUBTITLES_FA if rtl else SECTION_SUBTITLES_EN
        subheading.configure(text=subs.get(active_idx, ""))
        for i, btn in enumerate(win._nav_buttons):
            btn.set_active(i == active_idx)

    return content_host, heading, subheading, _update_nav_highlight
