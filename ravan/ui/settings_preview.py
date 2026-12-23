"""Live suggestion-box preview and color preset handlers for SettingsWindow."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from ravan.core.i18n import is_rtl
from ravan.ui.prediction_sample import render_prediction_sample
from ravan.ui.theme import (
    freeze_window_redraw,
    get_prediction_style,
    get_settings_palette,
    get_ui_font,
)

_STYLE_LABELS: dict[str, str] = {
    "lagoon": "Lagoon",
    "folio": "Folio",
    "macos": "macOS",
    "fluent": "Fluent 11",
    "material": "Material",
    "modern": "Modern",
    "ios": "iOS",
    "glass": "Glass",
    "minimal": "Minimal",
    "compact": "Compact",
    "classic": "Classic",
    "neon": "Neon HUD",
}


class SettingsPreviewMixin:
    """Mixin providing live suggestion-box style preview and custom color pickers."""

    cfg: Any
    on_saved: Any
    _root: tk.Toplevel | None

    @staticmethod
    def _blend_hex(fg_hex: str, bg_hex: str, t: float) -> str:
        """Blend two '#rrggbb' colors; t = share of bg_hex (0..1)."""
        try:
            a = int(fg_hex.lstrip("#"), 16)
            b = int(bg_hex.lstrip("#"), 16)
        except (ValueError, AttributeError):
            return fg_hex
        t = max(0.0, min(1.0, t))
        ch = [round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) for s in (16, 8, 0)]
        return "#{:02x}{:02x}{:02x}".format(*ch)

    def on_prediction_style_changed(self) -> None:
        """Apply-on-change: live-update the suggestion box design (no disk write)."""
        if hasattr(self, "_prediction_ui_style_var"):
            self.cfg.prediction_ui_style = self._prediction_ui_style_var.get()
        if hasattr(self, "_prediction_use_custom_colors_var"):
            self._prediction_use_custom_colors_var.set(False)
            self.cfg.prediction_use_custom_colors = False
        if hasattr(self, "_refresh_style_gallery"):
            try:
                self._refresh_style_gallery()
            except Exception:  # noqa: BLE001
                pass
        self._render_style_preview()
        if self.on_saved:
            self.on_saved(self.cfg)

    def on_prediction_layout_changed(self) -> None:
        """Apply-on-change: live-update suggestion box layout (vertical vs horizontal)."""
        if hasattr(self, "_prediction_layout_var"):
            self.cfg.prediction_layout = self._prediction_layout_var.get()
        self._render_style_preview()
        if self.on_saved:
            self.on_saved(self.cfg)

    def on_prediction_appearance_tweaked(self) -> None:
        """Refresh the Live preview safely whenever spinboxes or key toggles change."""
        try:
            self._render_style_preview()
        except (tk.TclError, ValueError):
            pass

    def on_prediction_colors_changed(self) -> None:
        """Apply-on-change: live-update custom prediction colors."""
        if hasattr(self, "_prediction_use_custom_colors_var"):
            self.cfg.prediction_use_custom_colors = self._prediction_use_custom_colors_var.get()
        for f in ("bg", "fg", "accent", "border", "highlight"):
            var = getattr(self, f"_prediction_custom_{f}_var", None)
            if var is not None:
                setattr(self.cfg, f"prediction_custom_{f}", var.get())
        self._render_style_preview()
        if self.on_saved:
            self.on_saved(self.cfg)

    def pick_prediction_color(self, field_name: str) -> None:
        """Open native color picker and update color swatch and preview."""
        import tkinter.colorchooser as cc

        var = getattr(self, f"_{field_name}_var", None)
        btn = getattr(self, f"_{field_name}_btn", None)
        if not var:
            return
        curr = var.get()
        picker_title = "انتخاب رنگ" if is_rtl() else "Choose Color"
        chosen = cc.askcolor(color=curr, parent=self._root, title=picker_title)
        if chosen and chosen[1]:
            hex_col = chosen[1].upper()
            var.set(hex_col)
            if btn:
                btn.config(bg=hex_col, activebackground=hex_col)
            if hasattr(self, "_prediction_use_custom_colors_var"):
                self._prediction_use_custom_colors_var.set(True)
            self.on_prediction_colors_changed()

    def reset_prediction_colors_to_style(self) -> None:
        """Reset custom color variables to match the currently selected style's palette."""
        style = (
            self._prediction_ui_style_var.get()
            if hasattr(self, "_prediction_ui_style_var")
            else "macos"
        )
        mode = getattr(self.cfg, "theme_mode", "auto")
        tokens = get_prediction_style(style, mode)
        pal = tokens.palette

        color_map = {
            "prediction_custom_bg": pal.bg,
            "prediction_custom_fg": pal.fg,
            "prediction_custom_accent": pal.accent,
            "prediction_custom_border": tokens.border_color or pal.border,
            "prediction_custom_highlight": pal.highlight,
        }
        for field, col in color_map.items():
            var = getattr(self, f"_{field}_var", None)
            btn = getattr(self, f"_{field}_btn", None)
            if var:
                var.set(col)
            if btn:
                btn.config(bg=col, activebackground=col)
        self.on_prediction_colors_changed()

    def apply_color_preset(
        self, bg: str, fg: str, accent: str, border: str, highlight: str
    ) -> None:
        """Apply a curated color preset and update preview immediately."""
        color_map = {
            "prediction_custom_bg": bg,
            "prediction_custom_fg": fg,
            "prediction_custom_accent": accent,
            "prediction_custom_border": border,
            "prediction_custom_highlight": highlight,
        }
        for field, col in color_map.items():
            var = getattr(self, f"_{field}_var", None)
            btn = getattr(self, f"_{field}_btn", None)
            if var:
                var.set(col)
            if btn:
                btn.config(bg=col, activebackground=col)

        if hasattr(self, "_prediction_use_custom_colors_var"):
            self._prediction_use_custom_colors_var.set(True)
        self.on_prediction_colors_changed()

    def on_lang_placement_changed(self) -> None:
        """Apply-on-change: live-update the language chip placement."""
        mapping = getattr(self, "_lang_placement_map", {})
        if hasattr(self, "_lang_placement_var"):
            self.cfg.lang_indicator_placement = mapping.get(
                self._lang_placement_var.get(), "bottom_right"
            )
        if self.on_saved:
            self.on_saved(self.cfg)

    def _safe_int(self, attr_name: str, default: int, low: int, high: int) -> int:
        var = getattr(self, attr_name, None)
        if var is None:
            return default
        try:
            return max(low, min(high, int(var.get())))
        except (tk.TclError, ValueError, TypeError):
            return default

    def _render_style_preview(self) -> None:
        """Update the static floating popup widgets inside the Live preview card in-place."""
        preview = getattr(self, "_style_preview", None)
        if preview is None or not preview.winfo_exists():
            return

        style = (
            self._prediction_ui_style_var.get()
            if hasattr(self, "_prediction_ui_style_var")
            else getattr(self.cfg, "prediction_ui_style", "macos")
        )
        mode = getattr(self.cfg, "theme_mode", "auto")
        win_pal = get_settings_palette(mode)
        layout = (
            self._prediction_layout_var.get()
            if hasattr(self, "_prediction_layout_var")
            else getattr(self.cfg, "prediction_layout", "vertical")
        )
        use_custom = (
            self._prediction_use_custom_colors_var.get()
            if hasattr(self, "_prediction_use_custom_colors_var")
            else getattr(self.cfg, "prediction_use_custom_colors", False)
        )
        custom_colors = None
        if use_custom:
            custom_colors = {
                "bg": getattr(self, "_prediction_custom_bg_var", tk.StringVar(value="#202024")).get(),
                "fg": getattr(self, "_prediction_custom_fg_var", tk.StringVar(value="#F5F5F7")).get(),
                "accent": getattr(self, "_prediction_custom_accent_var", tk.StringVar(value="#0A84FF")).get(),
                "border": getattr(self, "_prediction_custom_border_var", tk.StringVar(value="#3A3A42")).get(),
                "highlight": getattr(self, "_prediction_custom_highlight_var", tk.StringVar(value="#0A84FF")).get(),
            }

        tokens = get_prediction_style(style, mode, custom_colors=custom_colors, layout=layout)
        rtl_ui = is_rtl()
        font_sz = self._safe_int("_prediction_font_size_var", int(getattr(self.cfg, "prediction_font_size", 12)), 9, 18)
        opacity_pct = self._safe_int("_prediction_opacity_var", int(float(getattr(self.cfg, "prediction_opacity", 0.95)) * 100), 60, 100)
        max_cands = self._safe_int("_maxcand_var", int(getattr(self.cfg, "prediction_max_candidates", 5)), 1, 9)
        qp_digits = bool(self._digits_var.get()) if hasattr(self, "_digits_var") else bool(getattr(self.cfg, "quickpick_digits", True))
        acc_enter = (
            bool(self._suggestion_accept_enter_var.get())
            if hasattr(self, "_suggestion_accept_enter_var")
            else bool(getattr(self.cfg, "suggestion_accept_enter", False))
        )

        is_dark_stage = win_pal.name in ("dark", "high_contrast")
        from ravan.ui.preview_graphics import render_style_chassis

        is_horiz = layout == "horizontal"
        self._preview_chassis_img = render_style_chassis(
            style=style,
            width=276 if is_horiz else 260,
            height=64 if is_horiz else 216,
            is_dark=is_dark_stage,
            custom_colors=custom_colors,
            layout=layout,
        )

        with freeze_window_redraw(preview):
            badge = getattr(self, "_preview_style_badge", None)
            if badge is not None and badge.winfo_exists():
                lbl_txt = _STYLE_LABELS.get(style, style.upper())
                if style == "neon" and not use_custom:
                    badge.configure(text=lbl_txt, bg="#2E1B42", fg="#E3A3F7", highlightbackground="#5D3A7E")
                else:
                    badge.configure(text=lbl_txt, bg=win_pal.badge_bg, fg=win_pal.badge_fg, highlightbackground=win_pal.border_subtle)

            children = preview.winfo_children()
            if len(children) == 2 and isinstance(children[0], tk.Frame) and isinstance(children[1], tk.Label):
                stage, cap_lbl = children[0], children[1]
                stage.configure(bg=win_pal.bg_surface)
            else:
                for ch in children:
                    ch.destroy()
                stage = tk.Frame(preview, bg=win_pal.bg_surface)
                stage.pack(fill="both", expand=True)
                cap_lbl = tk.Label(preview, bg=win_pal.bg_surface)
                cap_lbl.pack(fill="x", pady=(8, 2))

            render_prediction_sample(
                stage,
                tokens,
                rtl_ui,
                font_size=font_sz,
                opacity=opacity_pct / 100.0,
                max_candidates=max_cands,
                quickpick_digits=qp_digits,
                accept_enter=acc_enter,
                stage_dark=is_dark_stage,
            )

            caption = (
                "نمونهٔ پیشنهادها با تنظیمات ظاهری فعلی."
                if rtl_ui
                else "Sample suggestions for the current appearance settings."
            )
            cap_lbl.configure(
                text=caption,
                bg=win_pal.bg_surface,
                fg=win_pal.subtext,
                font=get_ui_font(size=8, rtl=rtl_ui),
                anchor="e" if rtl_ui else "w",
            )
