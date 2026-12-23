"""Live preview renderer using the exact CandidateRow and HintBar popup widgets."""

from __future__ import annotations

import tkinter as tk
from dataclasses import replace

from ravan.core.events import Candidate, CandidateKind
from ravan.ui.overlay import CandidateRow, OverlayWindow
from ravan.ui.overlay_widgets import HintBar
from ravan.ui.theme import get_ui_font
from ravan.ui.theme_prediction_styles import PredictionStyleTokens


def _blend_hex(fg_hex: str, bg_hex: str, alpha: float) -> str:
    """Simulate window opacity by blending `fg_hex` over `bg_hex` (`alpha` in 0..1)."""
    try:
        a_int = int(fg_hex.strip().lstrip("#"), 16)
        b_int = int(bg_hex.strip().lstrip("#"), 16)
    except (ValueError, AttributeError):
        return fg_hex
    t = max(0.35, min(1.0, float(alpha)))
    channels = [
        round(((a_int >> shift) & 0xFF) * t + ((b_int >> shift) & 0xFF) * (1.0 - t))
        for shift in (16, 8, 0)
    ]
    return "#{:02x}{:02x}{:02x}".format(*channels)


def render_prediction_sample(
    container: tk.Frame,
    tokens: PredictionStyleTokens,
    rtl_ui: bool,
    *,
    font_size: int = 12,
    opacity: float = 0.95,
    max_candidates: int = 5,
    quickpick_digits: bool = True,
    accept_enter: bool = False,
    stage_dark: bool = True,
) -> None:
    """Mount simulated Sample input + actual floating popup widgets inside `container`."""
    stage_bg = "#10161B" if stage_dark else "#EDF2F5"
    stage_bd = "#222E38" if stage_dark else "#CFD9E0"
    inp_bg = "#162128" if stage_dark else "#FFFFFF"
    inp_bd = "#2A3A46" if stage_dark else "#C5D2DB"
    inp_fg = "#ECF2F6" if stage_dark else "#131B20"
    sub_fg = "#8B9AA6" if stage_dark else "#556570"

    container.configure(bg=stage_bg, highlightthickness=1, highlightbackground=stage_bd, padx=14, pady=12)

    input_canvas = tk.Canvas(container, height=58, bg=stage_bg, bd=0, highlightthickness=0)
    input_canvas.pack(fill="x", pady=(0, 8))

    def _draw_sample_input(w_in: int) -> None:
        cw = max(220, int(w_in))
        input_canvas.delete("all")
        lbl = "ورودی نمونه" if rtl_ui else "Sample input"
        input_canvas.create_text(
            cw - 4 if rtl_ui else 4, 9, text=lbl, fill=sub_fg,
            anchor="e" if rtl_ui else "w", font=get_ui_font(size=8, rtl=rtl_ui),
        )
        input_canvas.create_rectangle(2, 22, cw - 3, 55, fill=inp_bg, outline=inp_bd, width=1)
        tid = input_canvas.create_text(
            cw - 14, 38, text="سلا", fill=inp_fg, anchor="e",
            font=get_ui_font(size=max(10, font_size - 1), rtl=True),
        )
        tb = input_canvas.bbox(tid)
        cx_caret = (tb[0] - 2) if tb else (cw - 44)
        input_canvas.create_line(cx_caret, 29, cx_caret, 47, fill=inp_fg, width=1)

    _draw_sample_input(320)
    input_canvas.bind("<Configure>", lambda e: _draw_sample_input(e.width))

    eff_alpha = min(opacity, 0.75) if tokens.name == "glass" else (1.0 if tokens.name == "classic" else opacity)
    raw_pal = tokens.palette
    blended_bg = _blend_hex(raw_pal.bg, stage_bg, eff_alpha)
    blended_card = _blend_hex(raw_pal.card_bg, stage_bg, eff_alpha)
    eff_pal = replace(raw_pal, bg=blended_bg, card_bg=blended_card)
    eff_tokens = replace(tokens, palette=eff_pal)

    border_col = eff_tokens.border_color or eff_pal.border
    bd_w = max(1, eff_tokens.border_width)
    popup_wrap = tk.Frame(container, bg=stage_bg)
    popup_wrap.pack(fill="x", padx=(24, 0) if not rtl_ui else (0, 24))

    popup = tk.Frame(
        popup_wrap,
        bg=eff_pal.bg,
        bd=bd_w if eff_tokens.border_relief != "flat" else 0,
        relief=eff_tokens.border_relief,
        highlightthickness=bd_w if eff_tokens.border_relief == "flat" else 0,
        highlightbackground=border_col,
        padx=4,
        pady=4,
    )
    popup._row_bg = eff_pal.bg  # type: ignore[attr-defined]
    popup.pack(fill="x")

    horizontal = eff_tokens.layout == "horizontal"
    if eff_tokens.show_grip and eff_tokens.name != "compact" and not horizontal:
        grip_bg = "#0A246A" if eff_tokens.name == "classic" else eff_pal.bg
        grip_fg = "#FFFFFF" if eff_tokens.name == "classic" else (eff_pal.accent or eff_pal.subtext)
        tk.Label(
            popup,
            text=OverlayWindow._get_grip_text(eff_tokens.name),
            bg=grip_bg,
            fg=grip_fg,
            font=get_ui_font(size=max(8, font_size - 4)),
            anchor="w",
            padx=8,
            pady=2,
        ).pack(side="top", fill="x")

    all_samples = ("سلام علیکم", "سلام", "سلامتی", "سلامت", "سلام دوستان")
    count = min(3 if horizontal else max(1, min(5, max_candidates)), len(all_samples))
    samples = all_samples[:count]

    if eff_tokens.show_hint_bar and not horizontal:
        hint_bg = "#D4D0C8" if eff_tokens.name == "classic" else eff_pal.bg
        hint_fg = "#444444" if eff_tokens.name == "classic" else eff_pal.subtext
        kc_bg = "#ECE9D8" if eff_tokens.name == "classic" else ("#281B35" if eff_tokens.name == "neon" else eff_pal.card_bg)
        kc_bd = "#808080" if eff_tokens.name == "classic" else ("#4A3460" if eff_tokens.name == "neon" else eff_pal.border)
        kc_fg = "#000000" if eff_tokens.name == "classic" else eff_pal.fg
        sep_c = eff_tokens.separator_color or border_col
        hbar = HintBar(popup, bg=hint_bg, fg=hint_fg)
        hbar.update_hints(
            bg=hint_bg,
            fg=hint_fg,
            keycap_bg=kc_bg,
            keycap_border=kc_bd,
            keycap_fg=kc_fg,
            sep_color=sep_c,
            max_quick=count,
            quickpick_enabled=quickpick_digits,
            accept_enter=accept_enter,
            rtl_ui=rtl_ui,
        )
        hbar.pack(side="bottom", fill="x")

    rows_box = tk.Frame(popup, bg=eff_pal.bg)
    rows_box._row_bg = eff_pal.bg  # type: ignore[attr-defined]
    rows_box.pack(side="top", fill="x")

    pack_side = "right" if horizontal else "top"
    inset_x = 0 if eff_tokens.name in ("classic", "compact") else 4
    for index, word in enumerate(samples):
        if index and eff_tokens.show_separators:
            sep = tk.Frame(
                rows_box,
                bg=eff_tokens.separator_color or eff_pal.border,
                width=1 if horizontal else 0,
                height=18 if horizontal else 1,
            )
            if horizontal:
                sep.pack(side=pack_side, fill="y", padx=2, pady=3)
            else:
                sep.pack(side="top", fill="x", padx=8, pady=1)
        row = CandidateRow(
            rows_box,
            index,
            bg=eff_pal.bg,
            padx=eff_tokens.row_padding_x,
            pady=eff_tokens.row_padding_y,
        )
        row.set_candidate(
            Candidate(word, 0.95 - index * 0.15, CandidateKind.COMPLETION),
            index,
            index == 0,
            eff_tokens,
            font_size,
            horizontal,
        )
        if horizontal:
            row.pack(side=pack_side, padx=3, pady=2)
        else:
            row.pack(side="top", fill="x", padx=inset_x, pady=1)
