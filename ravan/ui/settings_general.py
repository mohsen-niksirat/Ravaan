"""General and Hotkeys tab builders for SettingsWindow using Fluent 2 widgets."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from ravan.core.config import hotkey_to_text
from ravan.core.i18n import is_rtl, t
from ravan.ui.theme import Palette, get_settings_palette
from ravan.ui.widgets import FluentCard, FluentPillButton, FluentToggleSwitch


def _get_win_palette(win: Any) -> Palette:
    mode = getattr(getattr(win, "cfg", None), "theme_mode", "auto")
    return get_settings_palette(mode)


def _row_divider(card: tk.Misc, palette: Palette, row: int, cols: int = 3) -> int:
    div_col = "#222D36" if palette.name == "dark" else palette.border_subtle
    tk.Frame(card, height=1, bg=div_col, bd=0).grid(
        row=row, column=0, columnspan=cols, sticky="ew", padx=6, pady=2
    )
    return row + 1


def _bind_live_capture(entry: tk.Widget, var: tk.StringVar) -> None:
    def on_key(event: Any) -> str:
        if event.keysym in ("BackSpace", "Delete"):
            var.set("")
            return "break"
        if event.keysym in (
            "Control_L", "Control_R", "Alt_L", "Alt_R", "Shift_L", "Shift_R", "Win_L", "Win_R",
        ):
            return "break"
        mods = []
        if event.state & 0x0004:
            mods.append("Ctrl")
        if event.state & 0x20000 or event.state & 0x0008 or event.state & 0x0080:
            mods.append("Alt")
        if event.state & 0x0001:
            mods.append("Shift")
        var.set("+".join([*mods, event.keysym.upper()]))
        return "break"

    entry.bind("<KeyPress>", on_key)


def build_hotkeys_section(win: Any, frm: ttk.Frame, start_row: int, pad: dict[str, Any]) -> int:
    rtl = is_rtl()
    palette = _get_win_palette(win)
    row = start_row
    align = "e" if rtl else "w"
    frm.columnconfigure(0, weight=1)

    card_title = "🎯 میانبرهای سراسری کیبورد" if rtl else "🎯 Global Keyboard Shortcuts"
    hk_card = FluentCard(frm, card_title, padding=12, palette=palette, rtl=rtl, icon="keyboard")
    hk_card.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 10))
    hk_card.columnconfigure(0, weight=1)
    row += 1

    entries_spec = [
        (t("settings.hotkey_convert", "Convert last word:"), "_convert_var", win.cfg.convert_hotkey, "e.g. Pause"),
        (t("settings.hotkey_lang", "Show language chip:"), "_lang_var", win.cfg.lang_indicator_hotkey, "e.g. Alt+L"),
        (t("settings.hotkey_clip", "Clipboard history:"), "_clip_var", win.cfg.clipboard_history_hotkey, "e.g. Alt+V"),
        (t("settings.hotkey_norm", "Normalize text:"), "_norm_var", win.cfg.normalize_hotkey, "e.g. Ctrl+F12"),
        (t("settings.hotkey_case", "Cycle text case:"), "_case_var", win.cfg.case_hotkey, "e.g. Shift+F12"),
        (t("settings.hotkey_undo", "Undo last autocorrect:"), "_undo_var", win.cfg.undo_autocorrect_hotkey, "e.g. Ctrl+Shift+Z"),
        (t("settings.hotkey_stats", "Quick text stats:"), "_stats_var", getattr(win.cfg, "quick_stats_hotkey", None) or win.cfg.quick_stats_hotkey, "e.g. Ctrl+Alt+S"),
        (t("settings.hotkey_pause", "Pause / Resume Ravaan:"), "_pause_var", getattr(win.cfg, "pause_hotkey", None) or win.cfg.pause_hotkey, "e.g. Ctrl+Alt+Pause"),
        (t("settings.hotkey_translit", "Phonetic Finglish (Experimental):"), "_translit_hotkey_var", getattr(win.cfg, "translit_hotkey", None) or win.cfg.translit_hotkey, "e.g. Ctrl+Alt+T"),
    ]

    c_row = 0
    for idx_e, (label_text, var_attr, hotkey_spec, hint) in enumerate(entries_spec):
        if idx_e > 0:
            c_row = _row_divider(hk_card, palette, c_row)
        ttk.Label(hk_card, text=label_text, style="Card.TLabel").grid(row=c_row, column=0, sticky=align, **pad)
        var = tk.StringVar(value=hotkey_to_text(hotkey_spec))
        setattr(win, var_attr, var)
        entry = ttk.Entry(hk_card, textvariable=var, width=20, justify="center")
        entry.grid(row=c_row, column=1, sticky="e", **pad)
        _bind_live_capture(entry, var)
        ttk.Label(hk_card, text=hint, style="CardSub.TLabel").grid(row=c_row, column=2, sticky="w", **pad)
        c_row += 1

        if var_attr == "_convert_var":
            ttk.Label(
                hk_card,
                text=t("settings.convert_scope_label", "  ↳ Scope without selection:"),
                style="CardSub.TLabel",
            ).grid(row=c_row, column=0, sticky=align, **pad)
            scope_cur = getattr(win.cfg, "convert_scope", "sentence")
            scope_var = tk.StringVar(value=scope_cur)
            win._convert_scope_var = scope_var
            scope_map = {
                t("settings.convert_scope_sentence", "Last sentence / phrase (Default)"): "sentence",
                t("settings.convert_scope_word", "Last word only"): "word",
            }
            inv_scope = {v: k for k, v in scope_map.items()}
            display_var = tk.StringVar(value=inv_scope.get(scope_cur, inv_scope["sentence"]))
            win._convert_scope_display_var = display_var

            def _on_scope_change(*_, sv=scope_var, dv=display_var, sm=scope_map):
                sv.set(sm.get(dv.get(), "sentence"))

            display_var.trace_add("write", _on_scope_change)
            scope_combo = ttk.Combobox(
                hk_card, textvariable=display_var, values=list(scope_map.keys()), state="readonly", width=28,
            )
            scope_combo.grid(row=c_row, column=1, columnspan=2, sticky="e", **pad)
            c_row += 1

    FluentPillButton(
        frm, text=t("settings.reset_tab_btn", "Reset tab defaults"), icon="reset",
        variant="secondary", palette=palette, rtl=rtl, parent_bg=palette.bg_base,
        command=lambda: win._reset_tab_defaults("hotkeys"),
    ).grid(row=row, column=0, sticky=align, pady=(4, 4))
    return row + 1


def build_general_section(win: Any, frm: ttk.Frame, start_row: int, pad: dict[str, Any]) -> int:
    from ravan.platform.protocol import is_protocol_registered
    from ravan.platform.startup import is_startup_enabled
    from ravan.ui.tooltip import ToolTip

    rtl = is_rtl()
    palette = _get_win_palette(win)
    row = start_row
    align = "e" if rtl else "w"
    frm.columnconfigure(0, weight=1)

    # ── Card 1: Appearance, Language & Indicator ──
    card1_title = "زبان، ظاهر و نشانگر زبان کیبورد" if rtl else "Appearance, Language & Indicator"
    card1 = FluentCard(frm, card1_title, padding=14, palette=palette, rtl=rtl, icon="palette")
    card1.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 12))
    lbl_col, ctrl_col = (1, 0) if rtl else (0, 1)
    ctrl_sticky = "w" if rtl else "e"
    card1.columnconfigure(lbl_col, weight=1)
    card1.columnconfigure(ctrl_col, weight=0)
    row += 1

    c1_r = _row_divider(card1, palette, 0, cols=2)
    ttk.Label(card1, text=t("settings.ui_language", "UI language").rstrip(":"), style="Card.TLabel").grid(
        row=c1_r, column=lbl_col, sticky=align, padx=8, pady=6
    )
    cur_lang = getattr(win.cfg, "ui_language", "auto")
    display_lang = (
        t("settings.lang_fa", "فارسی")
        if cur_lang == "fa"
        else (t("settings.lang_en", "English") if cur_lang == "en" else t("settings.lang_auto", "Auto (follow Windows)"))
    )
    win._ui_language_var = tk.StringVar(value=display_lang)
    lang_box = ttk.Combobox(
        card1,
        textvariable=win._ui_language_var,
        values=[
            t("settings.lang_auto", "Auto (follow Windows)"),
            t("settings.lang_en", "English"),
            t("settings.lang_fa", "فارسی"),
        ],
        state="readonly",
        width=32,
    )
    lang_box.grid(row=c1_r, column=ctrl_col, sticky=ctrl_sticky, padx=8, pady=6)
    lang_box.bind("<<ComboboxSelected>>", win._on_language_changed)
    c1_r = _row_divider(card1, palette, c1_r + 1, cols=2)

    ttk.Label(card1, text=t("settings.theme_mode", "Theme mode").rstrip(":"), style="Card.TLabel").grid(
        row=c1_r, column=lbl_col, sticky=align, padx=8, pady=6
    )
    win._theme_mode_var = tk.StringVar(value=getattr(win.cfg, "theme_mode", "auto"))
    theme_box = ttk.Combobox(
        card1, textvariable=win._theme_mode_var,
        values=["auto", "dark", "light", "high_contrast"], state="readonly", width=32,
    )
    theme_box.grid(row=c1_r, column=ctrl_col, sticky=ctrl_sticky, padx=8, pady=6)
    c1_r = _row_divider(card1, palette, c1_r + 1, cols=2)

    win._lang_placement_map = {
        t("settings.placement.bottom_right", "Bottom right (above the tray icons)"): "bottom_right",
        t("settings.placement.bottom_left", "Bottom left"): "bottom_left",
        t("settings.placement.top_right", "Top right"): "top_right",
        t("settings.placement.top_left", "Top left"): "top_left",
        t("settings.placement.click", "At click position (near caret)"): "click",
    }
    code_to_label = {v: k for k, v in win._lang_placement_map.items()}
    win._lang_placement_var = tk.StringVar(
        value=code_to_label.get(
            getattr(win.cfg, "lang_indicator_placement", "bottom_right"),
            next(iter(win._lang_placement_map)),
        )
    )
    ttk.Label(
        card1, text=t("settings.lang_indicator_placement", "Language chip position").rstrip(":"), style="Card.TLabel",
    ).grid(row=c1_r, column=lbl_col, sticky=align, padx=8, pady=6)
    placement_box = ttk.Combobox(
        card1, textvariable=win._lang_placement_var, values=list(win._lang_placement_map.keys()),
        state="readonly", width=32,
    )
    placement_box.grid(row=c1_r, column=ctrl_col, sticky=ctrl_sticky, padx=8, pady=6)
    placement_box.bind("<<ComboboxSelected>>", lambda _e: win.on_lang_placement_changed())
    c1_r = _row_divider(card1, palette, c1_r + 1, cols=2)

    win._show_lang_on_click_var = tk.BooleanVar(value=getattr(win.cfg, "show_lang_on_click", True))
    lang_click_ex = t(
        "settings.show_lang_on_click_example",
        "Example: Clicking in any text box automatically shows whether typing in FA or EN",
    )
    sw_lang_click = FluentToggleSwitch(
        card1,
        text=t("settings.show_lang_on_click", "Show keyboard language indicator on mouse click"),
        variable=win._show_lang_on_click_var,
        palette=palette,
        rtl=rtl,
    )
    sw_lang_click.grid(row=c1_r, column=0, columnspan=2, sticky="ew", padx=8, pady=5)
    ToolTip(sw_lang_click, lang_click_ex)

    # ── Card 2: System & Startup Integration ──
    card2_title = "سیستم و اجرای خودکار" if rtl else "System & Startup Integration"
    card2 = FluentCard(frm, card2_title, padding=14, palette=palette, rtl=rtl, icon="sliders")
    card2.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 12))
    card2.columnconfigure(0, weight=1)
    row += 1

    c2_r = _row_divider(card2, palette, 0, cols=1)
    sys_toggles = [
        ("_startup_var", is_startup_enabled(), t("settings.launch_at_startup", "Launch at Windows startup")),
        ("_protocol_var", is_protocol_registered(), t("settings.register_protocol", "Register the ravan:// URL protocol handler")),
        ("_offline_var", win.cfg.strict_offline, "آفلاین سخت‌گیرانه (مسدود کردن همهٔ درخواست‌ها، حتی Ollama)" if rtl else "Strict offline (block all requests, including Ollama)"),
        ("_sound_var", win.cfg.sound_feedback_enabled, t("settings.sound_feedback", "Audio feedback on keyboard layout switch")),
    ]
    for idx_s, (attr_n, init_v, lbl_s) in enumerate(sys_toggles):
        if idx_s > 0:
            c2_r = _row_divider(card2, palette, c2_r, cols=1)
        bv_s = tk.BooleanVar(value=init_v)
        setattr(win, attr_n, bv_s)
        FluentToggleSwitch(card2, text=lbl_s, variable=bv_s, palette=palette, rtl=rtl).grid(
            row=c2_r, column=0, sticky="ew", padx=8, pady=5
        )
        c2_r += 1

    # ── Card 3: Smart Persian Typing & Productivity Tools ──
    card3_title = "ابزارهای هوشمند نگارش و بهره‌وری" if rtl else "Smart Persian Typing & Productivity Tools"
    card3 = FluentCard(frm, card3_title, padding=14, palette=palette, rtl=rtl, icon="feather")
    card3.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(0, 12))
    card3.columnconfigure(0, weight=1)
    row += 1

    c3_r = _row_divider(card3, palette, 0, cols=1)
    smart_toggles = [
        ("_zwnj_var", win.cfg.auto_zwnj_enabled, t("settings.auto_zwnj", "Smart Persian half-space (ZWNJ) for prefixes and suffixes"), t("settings.auto_zwnj_example", "Example: می روم → می‌روم")),
        ("_shift_space_var", win.cfg.shift_space_zwnj, t("settings.shift_space_zwnj", "Convert Shift+Space to a half-space (ZWNJ)"), t("settings.shift_space_zwnj_example", "Example: Press Shift+Space anywhere to insert half-space (‌)")),
        ("_punct_spacing_var", win.cfg.fix_punctuation_spacing, t("settings.fix_punctuation", "Fix spaces before punctuation"), t("settings.fix_punctuation_example", "Example: سلام . → سلام.")),
        ("_cliphist_var", win.cfg.clipboard_history_enabled, t("settings.enable_cliphist", "Enable clipboard history (Alt+V)"), t("settings.enable_cliphist_example", "Example: Press Alt+V to search and paste recent clipboard items")),
        ("_calc_var", win.cfg.inline_calc_enabled, t("settings.enable_calc", "Inline calculator on '=' (1200*1.09=)"), t("settings.enable_calc_example", "Example: 2500*4= → 10000")),
        ("_hints_var", getattr(win.cfg, "enable_feature_hints", True), t("settings.enable_hints", "Show helpful feature tips (max once per feature)"), t("settings.enable_hints_example", "Example: Friendly tips max once per feature")),
        ("_translit_var", getattr(win.cfg, "translit_enabled", False), t("settings.enable_translit", "Phonetic Finglish typing (Experimental)"), t("settings.enable_translit_example", "Example: salam → سلام")),
        ("_orthography_guard_var", getattr(win.cfg, "orthography_guard_enabled", True), t("settings.enable_orthography_guard", "Real-time Persian Orthography Guard"), t("settings.enable_orthography_guard_example", "Example: انشاالله → ان‌شاءالله، حتما → حتماً")),
        ("_quick_undo_chip_var", getattr(win.cfg, "quick_undo_chip_enabled", True), t("settings.enable_quick_undo_chip", "Show Quick-Undo chip with auto-exception learn"), t("settings.enable_quick_undo_chip_example", "Example: Revert auto-ZWNJ in 1 click")),
        ("_selection_toolbar_var", getattr(win.cfg, "selection_toolbar_enabled", True), t("settings.enable_selection_toolbar", "Floating mini-toolbar on selected text"), t("settings.enable_selection_toolbar_example", "Example: Quick actions near selected text")),
    ]
    for idx_t, (attr_name, init_val, label_txt, ex_txt) in enumerate(smart_toggles):
        if idx_t > 0:
            c3_r = _row_divider(card3, palette, c3_r, cols=1)
        bvar = tk.BooleanVar(value=init_val)
        setattr(win, attr_name, bvar)
        sw = FluentToggleSwitch(card3, text=label_txt, subtitle=ex_txt, variable=bvar, palette=palette, rtl=rtl)
        sw.grid(row=c3_r, column=0, sticky="ew", padx=8, pady=5)
        ToolTip(sw, ex_txt)
        c3_r += 1

    c3_r = _row_divider(card3, palette, c3_r, cols=1)
    ortho_row = tk.Frame(card3, bg=palette.bg_surface)
    ortho_row.grid(row=c3_r, column=0, sticky="ew", padx=8, pady=(6, 2))
    ttk.Label(ortho_row, text=t("settings.orthography_mode_label", "Orthography Guard strictness:"), style="Card.TLabel").pack(
        side="right" if rtl else "left"
    )
    win._orthography_mode_var = tk.StringVar(value=getattr(win.cfg, "orthography_guard_mode", "safe"))
    ttk.Combobox(ortho_row, textvariable=win._orthography_mode_var, values=["safe", "strict", "off"], state="readonly", width=14).pack(
        side="left" if rtl else "right"
    )

    FluentPillButton(
        frm, text=t("settings.reset_tab_btn", "Reset tab defaults"), icon="reset",
        variant="secondary", palette=palette, rtl=rtl, parent_bg=palette.bg_base,
        command=lambda: win._reset_tab_defaults("general"),
    ).grid(row=row, column=0, sticky=align, pady=(2, 6))
    return row + 1
