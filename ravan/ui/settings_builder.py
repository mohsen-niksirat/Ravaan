"""Shared Settings UI section helpers and facade re-exports."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from ravan.core.i18n import is_rtl
from ravan.ui.settings_ai_voice import build_ai_voice_section
from ravan.ui.settings_general import (
    _bind_live_capture,
    _get_win_palette,
    build_general_section,
    build_hotkeys_section,
)
from ravan.ui.settings_prediction import (
    _style_text_widget,
    build_prediction_section,
)
from ravan.ui.settings_tabs_misc import (
    build_about_section,
    build_exclusions_section,
    build_snippets_section,
    build_sync_section,
)
from ravan.ui.theme import Palette, get_active_palette
from ravan.ui.widgets import FluentCard, FluentSectionBanner


class _ScrollableTab:
    """Scrollable container for Notebook tabs with smart scrollbar, wheel routing, and clean repaint."""

    def __init__(
        self,
        notebook: ttk.Notebook,
        palette: Palette,
        rtl: bool = False,
        padding: int = 8,
        initial_width: int = 780,
    ) -> None:
        self.rtl = rtl
        self.outer = ttk.Frame(notebook)
        self.canvas = tk.Canvas(
            self.outer,
            bg=palette.bg_base,
            highlightthickness=0,
            borderwidth=0,
            yscrollincrement=18,
        )
        self.scrollbar = ttk.Scrollbar(self.outer, orient="vertical", command=self._on_scrollbar)
        self._sb_visible = False
        self._sb_side = "left" if rtl else "right"
        self.canvas.configure(yscrollcommand=self._set_scrollbar)
        self.canvas.pack(side="right" if rtl else "left", fill="both", expand=True)

        self.inner = ttk.Frame(self.canvas, padding=padding)
        self._last_w = max(100, int(initial_width))
        self.win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw", width=self._last_w)
        self._refresh_job: str | None = None
        self._on_wheel = self.handle_mousewheel

        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.inner.bind("<Configure>", lambda _e: self.refresh_scrollregion())

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.set_width(event.width)
        self.refresh_scrollregion()

    def _on_scrollbar(self, *args: object) -> None:
        if not self.canvas.winfo_exists():
            return
        self.canvas.yview(*args)
        self.canvas.update_idletasks()

    def _set_scrollbar(self, first: str, last: str) -> None:
        if not self.scrollbar.winfo_exists():
            return
        f, lo = float(first), float(last)
        needs_scroll = (f > 0.001) or (lo < 0.999)
        if needs_scroll and not self._sb_visible:
            self._sb_visible = True
            self.scrollbar.pack(side=self._sb_side, fill="y", before=self.canvas)
        elif not needs_scroll and self._sb_visible:
            self._sb_visible = False
            self.scrollbar.pack_forget()
        if needs_scroll:
            self.scrollbar.set(first, last)

    def refresh_scrollregion(self) -> None:
        if not self.canvas.winfo_exists() or self._refresh_job is not None:
            return

        def _apply() -> None:
            self._refresh_job = None
            if not self.canvas.winfo_exists() or not self.inner.winfo_exists():
                return
            bbox = self.canvas.bbox("all")
            if bbox:
                self.canvas.configure(scrollregion=(0, 0, bbox[2], bbox[3]))
                f, lo = self.canvas.yview()
                self._set_scrollbar(str(f), str(lo))
                # Clamp scroll offset when window grows taller so no empty gap remains below content
                if f > 0.0 and lo >= 0.999 and bbox[3] <= self.canvas.winfo_height():
                    self.canvas.yview_moveto(0.0)

        try:
            self._refresh_job = self.canvas.after_idle(_apply)
        except tk.TclError:
            self._refresh_job = None

    def set_width(self, width: int) -> None:
        w = max(100, int(width))
        if w != self._last_w and self.canvas.winfo_exists():
            self._last_w = w
            self.canvas.itemconfig(self.win_id, width=w)

    def scroll_to_top(self) -> None:
        if self.canvas.winfo_exists():
            self.canvas.yview_moveto(0.0)
            self.canvas.update_idletasks()

    def _can_scroll(self) -> bool:
        if not self.canvas.winfo_exists():
            return False
        f, lo = self.canvas.yview()
        return (f > 0.001) or (lo < 0.999)

    @staticmethod
    def _is_inside(widget: tk.Misc, ancestor: tk.Misc) -> bool:
        cur: tk.Misc | None = widget
        while cur is not None:
            if cur is ancestor:
                return True
            cur = getattr(cur, "master", None)
        return False

    def handle_mousewheel(self, e: tk.Event) -> str | None:
        if not self.canvas.winfo_exists() or not self.outer.winfo_ismapped():
            return None
        w = getattr(e, "widget", None)
        if w is not None and not self._is_inside(w, self.outer):
            return None
        # Let scrollable inner controls keep wheel events when they actually overflow
        if isinstance(w, (tk.Text, tk.Listbox, ttk.Treeview)):
            try:
                f, lo = w.yview()
                if f > 0.001 or lo < 0.999:
                    return None
            except tk.TclError:
                pass
        if not self._can_scroll():
            return "break" if isinstance(w, (ttk.Combobox, ttk.Spinbox)) else None
        if getattr(e, "num", None) in (4, 5):
            steps = -3 if e.num == 4 else 3
        else:
            delta = int(getattr(e, "delta", 0) or 0)
            if delta == 0:
                return None
            # Support both standard wheel ticks (120) and precision trackpads (<120)
            steps = -1 if delta > 0 else 1
            if abs(delta) >= 60:
                steps = int(-1 * round(delta / 120.0) * 3)
        self.canvas.yview_scroll(steps, "units")
        self.canvas.update_idletasks()
        return "break"

    def handle_key_scroll(self, action: str) -> None:
        if not self._can_scroll():
            return
        if action == "page_up":
            self.canvas.yview_scroll(-1, "pages")
        elif action == "page_down":
            self.canvas.yview_scroll(1, "pages")
        elif action == "home":
            self.canvas.yview_moveto(0.0)
        elif action == "end":
            self.canvas.yview_moveto(1.0)
        self.canvas.update_idletasks()

    def bind_recursive_scroll(self, widget: tk.Widget) -> None:
        """Retained for compatibility; global root handler now routes wheel events cleanly."""
        del widget


def _make_section_banner(
    parent: ttk.Frame | tk.Misc,
    icon: str,
    title: str,
    subtitle: str,
    palette: Palette,
    rtl: bool,
) -> tk.Frame:
    """Create a prominent Fluent 2 section title banner at the top of a tab page."""
    return FluentSectionBanner(
        parent=parent,
        icon=icon,
        title=title,
        subtitle=subtitle,
        palette=palette,
        rtl=rtl,
    )


def _make_card(
    parent: ttk.Frame | tk.Misc,
    title: str,
    padding: int = 12,
    palette: Palette | None = None,
    rtl: bool | None = None,
    icon: str | None = None,
) -> FluentCard:
    """Create a Fluent 2 grouped settings card with vector header icon and 1px hairline border."""
    pal = palette or get_active_palette("auto")
    is_rtl_mode = is_rtl() if rtl is None else rtl
    return FluentCard(
        parent=parent,
        title=title,
        padding=padding,
        palette=pal,
        rtl=is_rtl_mode,
        icon=icon,
    )


__all__ = [
    "_bind_live_capture",
    "_get_win_palette",
    "_make_card",
    "_make_section_banner",
    "_style_text_widget",
    "build_about_section",
    "build_ai_voice_section",
    "build_exclusions_section",
    "build_general_section",
    "build_hotkeys_section",
    "build_prediction_section",
    "build_snippets_section",
    "build_sync_section",
]


def prepare_sections(win, tabs, notebook, pad):
    """Build embedded tabs on demand. Standalone callers can access all controls immediately."""
    from ravan.ui.settings_autofix import build_autofix_section
    from ravan.ui.settings_profiles import build_profiles_section

    builders = (
        build_general_section, build_autofix_section, build_prediction_section,
        build_hotkeys_section, build_exclusions_section, build_profiles_section,
        build_snippets_section, build_sync_section, build_ai_voice_section,
    )
    pending = set(range(len(tabs)))

    def build(index):
        if index not in pending:
            return
        pending.remove(index)
        tab = tabs[index]
        if index == len(builders):
            build_about_section(tab.inner, win.cfg.theme_mode)
        else:
            builders[index](win, tab.inner, 0, pad)
        tab.bind_recursive_scroll(tab.inner)

    def finish():
        for index in sorted(pending):
            build(index)

    # Statically build all sections upfront while the window is still withdrawn so
    # switching tabs never constructs widgets on the fly or flashes an empty canvas.
    finish()
    return finish
