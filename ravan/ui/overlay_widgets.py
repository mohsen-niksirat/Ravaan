"""Structured key-hint footer bar shared by OverlayWindow and Settings Live Preview."""

from __future__ import annotations

import tkinter as tk
from typing import Any

from ravan.core.i18n import is_rtl
from ravan.ui.theme import get_ui_font


class HintBar(tk.Frame):
    """Bottom keycap hint bar displaying quick-select, confirm, and close shortcuts."""

    def __init__(self, master: tk.Misc, bg: str = "#1C1324", fg: str = "#A794B8", **kwargs: Any) -> None:
        kwargs.pop("text", None)
        kwargs.pop("font", None)
        kwargs.pop("justify", None)
        super().__init__(master, bg=bg, bd=0, highlightthickness=0, **kwargs)
        self._bg = bg
        self._fg = fg
        self._sep = tk.Frame(self, height=1, bg="#2E2238")
        self._sep.pack(side="top", fill="x", padx=6, pady=(2, 4))
        self._inner = tk.Frame(self, bg=bg)
        self._inner.pack(side="top", fill="x", padx=8, pady=(0, 5))
        self._last_sig: tuple[Any, ...] | None = None

    def update_hints(
        self,
        *,
        bg: str,
        fg: str,
        keycap_bg: str,
        keycap_border: str,
        keycap_fg: str,
        sep_color: str,
        max_quick: int = 5,
        quickpick_enabled: bool = True,
        accept_enter: bool = True,
        rtl_ui: bool | None = None,
    ) -> None:
        rtl = is_rtl() if rtl_ui is None else rtl_ui
        confirm_key = "Enter" if accept_enter else "Tab"
        n_hi = max(1, min(9, int(max_quick)))
        range_lbl = "1" if n_hi == 1 else f"1–{n_hi}"
        sig = (bg, fg, keycap_bg, keycap_border, keycap_fg, sep_color, range_lbl, quickpick_enabled, confirm_key, rtl)
        if sig == self._last_sig:
            return
        self._last_sig = sig
        self._bg, self._fg = bg, fg
        super().configure(bg=bg)
        self._sep.configure(bg=sep_color)
        self._inner.configure(bg=bg)
        for ch in self._inner.winfo_children():
            ch.destroy()

        items: list[tuple[str, str]] = []
        if quickpick_enabled:
            items.append((range_lbl, "انتخاب سریع" if rtl else "Quick select"))
        items.append((confirm_key, "تأیید" if rtl else "Confirm"))
        items.append(("Esc", "بستن" if rtl else "Close"))

        total = len(items)
        for idx, (k_txt, lbl_txt) in enumerate(items):
            self._inner.columnconfigure(idx, weight=1)
            cell = tk.Frame(self._inner, bg=bg)
            sticky = "w" if idx == 0 else ("e" if idx == total - 1 else "")
            cell.grid(row=0, column=idx, sticky=sticky, padx=3)
            kc = tk.Label(
                cell,
                text=k_txt,
                bg=keycap_bg,
                fg=keycap_fg,
                font=get_ui_font(size=8, bold=True, rtl=False),
                padx=5,
                pady=0,
                bd=0,
                highlightthickness=1,
                highlightbackground=keycap_border,
            )
            desc = tk.Label(
                cell,
                text=lbl_txt,
                bg=bg,
                fg=fg,
                font=get_ui_font(size=8, rtl=rtl),
            )
            if rtl:
                kc.pack(side="right", padx=(3, 0))
                desc.pack(side="right")
            else:
                kc.pack(side="left", padx=(0, 4))
                desc.pack(side="left")

    def config(self, cnf: dict[str, Any] | None = None, **kwargs: Any) -> Any:  # type: ignore[override]
        opts = {**(cnf or {}), **kwargs}
        for k in ("text", "font", "justify", "padx", "pady"):
            opts.pop(k, None)
        if "bg" in opts:
            self._bg = opts["bg"]
            self._inner.configure(bg=self._bg)
        if "fg" in opts:
            self._fg = opts.pop("fg")
        return super().configure(**opts) if opts else None

    configure = config
