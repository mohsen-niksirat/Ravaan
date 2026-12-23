"""Static in-place Live Preview renderer using the exact CandidateRow and HintBar popup widgets."""

from __future__ import annotations

import tkinter as tk
from dataclasses import replace

from ravan.core.events import Candidate, CandidateKind
from ravan.ui.overlay import CandidateRow, OverlayWindow
from ravan.ui.overlay_widgets import HintBar
from ravan.ui.theme import get_ui_font
from ravan.ui.theme_prediction_styles import PredictionStyleTokens

_ALL_SAMPLES = ("سلام علیکم", "سلام", "سلامتی", "سلامت", "سلام دوستان")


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


class PredictionSampleView:
    """Persistent static widget tree for the Settings Live Preview (zero destroy flicker)."""

    def __init__(self, container: tk.Frame) -> None:
        self.container = container
        self.input_canvas = tk.Canvas(container, height=58, bd=0, highlightthickness=0)
        self.input_canvas.pack(fill="x", pady=(0, 8))
        self._canvas_width = 320
        self._input_state: tuple[bool, int, bool] = (False, 12, True)
        self.input_canvas.bind("<Configure>", self._on_canvas_configure)

        self.popup_wrap = tk.Frame(container)
        self.popup_wrap.pack(fill="x")

        self.popup = tk.Frame(self.popup_wrap, padx=4, pady=4)
        self.popup.pack(fill="x")

        self.grip_lbl = tk.Label(self.popup, anchor="w", padx=8, pady=2)
        self.hbar = HintBar(self.popup)
        self.rows_box = tk.Frame(self.popup)
        self.rows: list[CandidateRow] = []
        self.seps: list[tk.Frame] = []
        self._last_pack_sig: tuple[object, ...] | None = None

    def _on_canvas_configure(self, event: tk.Event) -> None:
        w = max(220, int(event.width))
        if w != self._canvas_width:
            self._canvas_width = w
            self._draw_sample_input()

    def _draw_sample_input(self) -> None:
        rtl_ui, font_size, stage_dark = self._input_state
        stage_bg = "#10161B" if stage_dark else "#EDF2F5"
        inp_bg = "#162128" if stage_dark else "#FFFFFF"
        inp_bd = "#2A3A46" if stage_dark else "#C5D2DB"
        inp_fg = "#ECF2F6" if stage_dark else "#131B20"
        sub_fg = "#8B9AA6" if stage_dark else "#556570"
        cw = max(220, self._canvas_width)

        self.input_canvas.configure(bg=stage_bg)
        self.input_canvas.delete("all")
        lbl = "ورودی نمونه" if rtl_ui else "Sample input"
        self.input_canvas.create_text(
            cw - 4 if rtl_ui else 4, 9, text=lbl, fill=sub_fg,
            anchor="e" if rtl_ui else "w", font=get_ui_font(size=8, rtl=rtl_ui),
        )
        self.input_canvas.create_rectangle(2, 22, cw - 3, 55, fill=inp_bg, outline=inp_bd, width=1)
        tid = self.input_canvas.create_text(
            cw - 14, 38, text="سلا", fill=inp_fg, anchor="e",
            font=get_ui_font(size=max(10, font_size - 1), rtl=True),
        )
        tb = self.input_canvas.bbox(tid)
        cx_caret = (tb[0] - 2) if tb else (cw - 44)
        self.input_canvas.create_line(cx_caret, 29, cx_caret, 47, fill=inp_fg, width=1)

    def update(
        self,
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
        stage_bg = "#10161B" if stage_dark else "#EDF2F5"
        stage_bd = "#222E38" if stage_dark else "#CFD9E0"
        self.container.configure(bg=stage_bg, highlightthickness=1, highlightbackground=stage_bd, padx=14, pady=12)

        new_inp_state = (rtl_ui, font_size, stage_dark)
        if new_inp_state != self._input_state or not self.input_canvas.find_all():
            self._input_state = new_inp_state
            self._draw_sample_input()

        eff_alpha = min(opacity, 0.75) if tokens.name == "glass" else (1.0 if tokens.name == "classic" else opacity)
        raw_pal = tokens.palette
        blended_bg = _blend_hex(raw_pal.bg, stage_bg, eff_alpha)
        blended_card = _blend_hex(raw_pal.card_bg, stage_bg, eff_alpha)
        eff_pal = replace(raw_pal, bg=blended_bg, card_bg=blended_card)
        eff_tokens = replace(tokens, palette=eff_pal)

        border_col = eff_tokens.border_color or eff_pal.border
        bd_w = max(1, eff_tokens.border_width)
        self.popup_wrap.configure(bg=stage_bg)
        self.popup_wrap.pack_configure(padx=(24, 0) if not rtl_ui else (0, 24))

        self.popup.configure(
            bg=eff_pal.bg,
            bd=bd_w if eff_tokens.border_relief != "flat" else 0,
            relief=eff_tokens.border_relief,
            highlightthickness=bd_w if eff_tokens.border_relief == "flat" else 0,
            highlightbackground=border_col,
        )
        self.popup._row_bg = eff_pal.bg  # type: ignore[attr-defined]
        self.rows_box.configure(bg=eff_pal.bg)
        self.rows_box._row_bg = eff_pal.bg  # type: ignore[attr-defined]

        horizontal = eff_tokens.layout == "horizontal"
        show_grip = bool(eff_tokens.show_grip and eff_tokens.name != "compact" and not horizontal)
        show_hint = bool(eff_tokens.show_hint_bar and not horizontal)
        count = min(3 if horizontal else max(1, min(5, max_candidates)), len(_ALL_SAMPLES))
        samples = _ALL_SAMPLES[:count]
        inset_x = 0 if eff_tokens.name in ("classic", "compact") else 4

        if show_grip:
            grip_bg = "#0A246A" if eff_tokens.name == "classic" else eff_pal.bg
            grip_fg = "#FFFFFF" if eff_tokens.name == "classic" else (eff_pal.accent or eff_pal.subtext)
            self.grip_lbl.configure(
                text=OverlayWindow._get_grip_text(eff_tokens.name),
                bg=grip_bg, fg=grip_fg, font=get_ui_font(size=max(8, font_size - 4)),
            )

        if show_hint:
            hint_bg = "#D4D0C8" if eff_tokens.name == "classic" else eff_pal.bg
            hint_fg = "#444444" if eff_tokens.name == "classic" else eff_pal.subtext
            kc_bg = "#ECE9D8" if eff_tokens.name == "classic" else ("#281B35" if eff_tokens.name == "neon" else eff_pal.card_bg)
            kc_bd = "#808080" if eff_tokens.name == "classic" else ("#4A3460" if eff_tokens.name == "neon" else eff_pal.border)
            kc_fg = "#000000" if eff_tokens.name == "classic" else eff_pal.fg
            sep_c = eff_tokens.separator_color or border_col
            self.hbar.update_hints(
                bg=hint_bg, fg=hint_fg, keycap_bg=kc_bg, keycap_border=kc_bd, keycap_fg=kc_fg,
                sep_color=sep_c, max_quick=count, quickpick_enabled=quickpick_digits,
                accept_enter=accept_enter, rtl_ui=rtl_ui,
            )

        # Resize static row pool ONLY when candidate count changes (keeps winfo_children exact)
        while len(self.rows) > count:
            self.rows.pop().destroy()
        while len(self.seps) > max(0, count - 1):
            self.seps.pop().destroy()
        while len(self.rows) < count:
            self.rows.append(CandidateRow(self.rows_box, len(self.rows), bg=eff_pal.bg))
        while len(self.seps) < max(0, count - 1):
            self.seps.append(tk.Frame(self.rows_box))

        pack_sig = (horizontal, show_grip, show_hint, count, bool(eff_tokens.show_separators), inset_x)
        if pack_sig != self._last_pack_sig:
            self._last_pack_sig = pack_sig
            self.grip_lbl.pack_forget()
            self.hbar.pack_forget()
            self.rows_box.pack_forget()
            for r in self.rows:
                r.pack_forget()
            for s in self.seps:
                s.pack_forget()

            if show_grip:
                self.grip_lbl.pack(side="top", fill="x")
            if show_hint:
                self.hbar.pack(side="bottom", fill="x")
            self.rows_box.pack(side="top", fill="x")

            pack_side = "right" if horizontal else "top"
            for idx in range(count):
                if idx and eff_tokens.show_separators:
                    sep = self.seps[idx - 1]
                    if horizontal:
                        sep.pack(side=pack_side, fill="y", padx=2, pady=3)
                    else:
                        sep.pack(side="top", fill="x", padx=8, pady=1)
                if horizontal:
                    self.rows[idx].pack(side=pack_side, padx=3, pady=2)
                else:
                    self.rows[idx].pack(side="top", fill="x", padx=inset_x, pady=1)

        sep_col = eff_tokens.separator_color or eff_pal.border
        for idx, word in enumerate(samples):
            if idx and eff_tokens.show_separators:
                self.seps[idx - 1].configure(
                    bg=sep_col, width=1 if horizontal else 0, height=18 if horizontal else 1
                )
            row = self.rows[idx]
            row.configure(padx=eff_tokens.row_padding_x, pady=eff_tokens.row_padding_y)
            row.set_candidate(
                Candidate(word, 0.95 - idx * 0.15, CandidateKind.COMPLETION),
                idx,
                idx == 0,
                eff_tokens,
                font_size,
                horizontal,
            )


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
) -> PredictionSampleView:
    """Mount or update the static floating popup preview inside `container` without destroying widgets."""
    view: PredictionSampleView | None = getattr(container, "_sample_view", None)
    if view is None or not view.input_canvas.winfo_exists():
        for ch in container.winfo_children():
            ch.destroy()
        view = PredictionSampleView(container)
        container._sample_view = view  # type: ignore[attr-defined]
    view.update(
        tokens,
        rtl_ui,
        font_size=font_size,
        opacity=opacity,
        max_candidates=max_candidates,
        quickpick_digits=quickpick_digits,
        accept_enter=accept_enter,
        stage_dark=stage_dark,
    )
    return view
