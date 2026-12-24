"""Settings window (Tkinter) — Fluent 2 workspace with grouped sidebar, search, and live preview."""

from __future__ import annotations

import logging
import tkinter as tk
from collections.abc import Callable
from tkinter import ttk
from typing import Any

from ravan.core.config import Config, Snippet
from ravan.core.i18n import is_rtl, t
from ravan.ui.settings_builder import _ScrollableTab
from ravan.ui.settings_chrome import build_footer_bar, build_sidebar_and_header
from ravan.ui.settings_preview import SettingsPreviewMixin
from ravan.ui.theme import (
    apply_theme_to_ttk,
    apply_window_decorations,
    create_managed_toplevel,
    destroy_managed_toplevel,
    freeze_window_redraw,
    get_dpi_scale,
    get_settings_palette,
)

log = logging.getLogger(__name__)


class SettingsWindow(SettingsPreviewMixin):
    """Settings window driven by the app's main loop (no own mainloop)."""

    def __init__(
        self, cfg: Config, on_saved: Callable[[Config], None] | None = None,
        learning_engine: Any = None, parent: tk.Misc | None = None,
    ) -> None:
        self.cfg, self.on_saved, self.learning_engine, self._parent = cfg, on_saved, learning_engine, parent
        self._open = self._built = False
        self._root: tk.Toplevel | None = None
        self._owned_tk_root: tk.Tk | None = None
        self._saved_flash_job: str | None = None
        self._snippet_editor: Any = None
        self._managed_snippets = list(self.cfg.snippets)
        self._last_snip_text = ""
        self._excl_text: tk.Text | None = None
        self._snip_text: tk.Text | None = None
        self._detected_app_var: tk.StringVar | None = None
        self._add_detected_btn: Any = None
        self._nav_buttons: list[Any] = []

    @property
    def open(self) -> bool:
        return self._open

    def show(self) -> None:
        already_built = self._open and self._built and self._root is not None
        self._open = True
        if already_built:
            self._bring_to_front()

    def _bring_to_front(self) -> None:
        if self._root is None or not self._root.winfo_exists():
            return
        try:
            if self._root.state() == "iconic":
                self._root.deiconify()
            self._root.attributes("-topmost", True)
            self._root.lift()
            self._root.update_idletasks()
            self._root.attributes("-topmost", False)
            self._root.focus_force()
        except tk.TclError:
            pass

    def tick(self) -> None:
        if not self._open:
            return
        if not self._built:
            self._built = True
            try:
                self._build()
            except Exception as exc:  # noqa: BLE001
                self._open = False
                destroy_managed_toplevel(self._root, self._owned_tk_root)
                self._root = self._owned_tk_root = None
                log.exception("SettingsWindow build failed: %s", exc)
                return
        if self._snippet_editor is not None and self._snippet_editor.open:
            self._snippet_editor.tick()
        if self._root is not None:
            try:
                self._root.update_idletasks()
                self._root.update()
            except (tk.TclError, RuntimeError):
                pass

    def _build(self) -> None:
        self._root, self._owned_tk_root = create_managed_toplevel(self._parent)
        self._root.withdraw()
        self._root.resizable(True, True)
        self._root.minsize(720, 480)
        self._root.protocol("WM_DELETE_WINDOW", self._save_then_close)
        palette = get_settings_palette(getattr(self.cfg, "theme_mode", "auto"))
        apply_window_decorations(self._root, palette)
        apply_theme_to_ttk(self._root, palette)
        self._center()
        self._render_ui()
        self._root.update_idletasks()
        self._root.deiconify()
        self._bring_to_front()

    def _render_ui(self) -> None:
        if self._root is None:
            return
        rtl = is_rtl()
        self._root.title(t("settings.title", "Ravaan Settings"))
        for ch in self._root.winfo_children():
            ch.destroy()

        palette = get_settings_palette(getattr(self.cfg, "theme_mode", "auto"))
        apply_theme_to_ttk(self._root, palette)
        dpi = get_dpi_scale(self._root)
        pad = {"padx": 10, "pady": 5}
        frm = tk.Frame(self._root, bg=palette.bg_base)
        frm.pack(fill="both", expand=True)

        build_footer_bar(self, frm, palette, rtl)

        dummy_nb_items: list[tuple[Any, str, str, list[str]]] = [
            (None, "settings", t("settings.tab_general", "General"), ["lang", "startup", "sound", "calc", "theme", "orthography", "toolbar", "undo", "offline", "زبان", "شروع", "صدا", "آفلاین"]),
            (None, "bolt", t("settings.tab_autofix", "Auto-Fix"), ["autofix", "layout", "undo", "switch", "اصلاح", "چیدمان"]),
            (None, "sparkle", t("settings.tab_prediction", "Prediction"), ["predict", "autocorrect", "zwnj", "words", "style", "learn", "neon", "پیش‌بینی", "نیم‌فاصله", "استایل", "یادگیری"]),
            (None, "keyboard", t("settings.tab_hotkeys", "Hotkeys"), ["f12", "hotkey", "convert", "clip", "case", "کلید", "میانبر"]),
            (None, "shield", t("settings.tab_exclusions", "Excluded Apps"), ["exclude", "blacklist", "app", "مستثنی"]),
            (None, "sliders", t("settings.tab_profiles", "App Profiles"), ["profile", "code", "chat", "formal", "app", "layout", "پروفایل", "برنامه"]),
            (None, "code", t("settings.tab_snippets_hub", "اسنیپت و مخزن Hub" if rtl else "Snippets & Hub"), ["snippet", "trigger", "hub", "pack", "ravaanpack", "متن", "قطعه", "بسته", "مخزن"]),
            (None, "cloud", t("settings.tab_sync", "Cloud Sync"), ["sync", "gist", "webdav", "همگام", "ابری"]),
            (None, "mic", t("settings.tab_ai_voice", "هوش مصنوعی و صدا" if rtl else "AI & Voice"), ["ai", "ollama", "openai", "gemini", "groq", "voice", "whisper", "mic", "dictation", "هوش", "صوت", "میکروفن", "مدل"]),
            (None, "info", t("settings.tab_about", "About"), ["about", "version", "درباره"]),
        ]

        def _select_nav(idx: int) -> None:
            tabs = nb.tabs()
            if not (0 <= idx < len(tabs)):
                return
            try:
                if nb.index("current") == idx:
                    _update_nav_highlight(idx)
                    tabs_list[idx].scroll_to_top()
                    return
            except tk.TclError:
                pass
            with freeze_window_redraw(self._root):
                _update_nav_highlight(idx)
                try:
                    nb.select(tabs[idx])
                except tk.TclError:
                    pass
                tabs_list[idx].refresh_scrollregion()

        content_host, _h, _sh, _update_nav_highlight = build_sidebar_and_header(
            self, frm, palette, dpi, rtl, dummy_nb_items, _select_nav
        )

        try:
            nb = ttk.Notebook(content_host, style="Hidden.TNotebook")
        except tk.TclError:
            nb = ttk.Notebook(content_host)
        nb.pack(fill="both", expand=True)
        self._nb = nb

        est_tab_w = max(560, min(1100, int(self._root.winfo_screenwidth() * 0.85)) - 284)
        tabs_list = [_ScrollableTab(nb, palette, rtl=rtl, padding=4, initial_width=est_tab_w) for _ in range(10)]
        self._tabs_list = tabs_list
        nb.bind("<Configure>", lambda e: [tb.set_width(max(200, e.width - 14)) for tb in tabs_list])
        nav_items = [
            (tabs_list[i].outer, icon_name, title, kws)
            for i, (_none, icon_name, title, kws) in enumerate(dummy_nb_items)
        ]
        for tab_outer, _ic, title, _kws in nav_items:
            nb.add(tab_outer, text=title)

        nb.bind("<<NotebookTabChanged>>", lambda _e=None: _update_nav_highlight(nb.index("current")))
        _update_nav_highlight(0)

        from ravan.ui.settings_builder import prepare_sections

        self._finish_sections = prepare_sections(self, tabs_list, nb, pad)

        def _filter_tabs(*_args: Any) -> None:
            q = self._search_entry.get().strip().lower() if hasattr(self, "_search_entry") else self._search_var.get().strip().lower()
            first_idx = None
            for idx, (tab_widget, _icon, title, kws) in enumerate(nav_items):
                if not q or q in title.lower() or any(q in kw for kw in kws):
                    nb.tab(tab_widget, state="normal")
                    self._nav_buttons[idx].config(state="normal")
                    if first_idx is None:
                        first_idx = idx
                else:
                    nb.tab(tab_widget, state="hidden")
                    self._nav_buttons[idx].config(state="disabled")
            if first_idx is not None and q:
                _select_nav(first_idx)
            elif not q:
                try:
                    _update_nav_highlight(nb.index("current"))
                except Exception:
                    pass

        self._search_var.trace_add("write", _filter_tabs)
        self._root.bind("<Control-Tab>", lambda _e: (_select_nav((nb.index("current") + 1) % len(nb.tabs())) if nb.tabs() else None) or "break")
        self._root.bind("<Control-Shift-Tab>", lambda _e: (_select_nav((nb.index("current") - 1) % len(nb.tabs())) if nb.tabs() else None) or "break")
        self._root.bind("<Escape>", lambda _: self._close())
        self._root.bind("<Control-Return>", lambda _: self._save())

        def _active_tab() -> _ScrollableTab | None:
            try:
                idx = nb.index("current")
                return tabs_list[idx] if 0 <= idx < len(tabs_list) else None
            except (tk.TclError, IndexError):
                return None

        def _on_global_wheel(e: tk.Event) -> str | None:
            tb = _active_tab()
            return tb.handle_mousewheel(e) if tb is not None else None

        def _on_nav_key(action: str, e: tk.Event) -> str | None:
            w = e.widget
            if isinstance(w, (tk.Entry, tk.Text, ttk.Entry, ttk.Combobox, ttk.Spinbox, ttk.Treeview, tk.Listbox)):
                return None
            tb = _active_tab()
            if tb is None:
                return None
            tb.handle_key_scroll(action)
            return "break"

        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self._root.bind(seq, _on_global_wheel)
        for key_seq, act in (
            ("<Prior>", "page_up"),
            ("<Next>", "page_down"),
            ("<Home>", "home"),
            ("<End>", "end"),
        ):
            self._root.bind(key_seq, lambda e, a=act: _on_nav_key(a, e))

    def _on_language_changed(self, _event: object = None) -> None:
        if not hasattr(self, "_ui_language_var"):
            return
        from ravan.core.i18n import set_locale
        from ravan.ui.settings_voice_panel import stop_voice_preview

        stop_voice_preview(self)
        val = self._ui_language_var.get()
        self.cfg.ui_language = "fa" if "فارسی" in val else ("en" if "English" in val else "auto")
        set_locale(self.cfg.ui_language)
        if self._root:
            with freeze_window_redraw(self._root):
                self._render_ui()

    def _center(self) -> None:
        if self._root is None:
            return
        self._root.update_idletasks()
        sw, sh = self._root.winfo_screenwidth(), self._root.winfo_screenheight()
        target_w, target_h = min(1100, max(780, int(sw * 0.85))), min(790, max(540, int(sh * 0.84)))
        self._root.geometry(f"{target_w}x{target_h}+{max(20, (sw - target_w) // 2)}+{max(20, (sh - target_h) // 3)}")

    def _get_current_exclusions_from_text(self) -> list[str]:
        if self._excl_text is None:
            return list(self.cfg.excluded_apps)
        return [line.strip().lower() for line in self._excl_text.get("1.0", "end").strip().splitlines() if line.strip()]

    def _detect_active_app(self) -> None:
        from ravan.core.config import is_app_excluded
        from ravan.platform.focus import active_window_info

        exe = active_window_info().get("exe")
        if not exe:
            if self._detected_app_var is not None:
                self._detected_app_var.set("Active app: could not detect")
            if self._add_detected_btn is not None:
                self._add_detected_btn.config(state="disabled")
            return
        status = "EXCLUDED" if is_app_excluded(exe, self._get_current_exclusions_from_text()) else "ACTIVE"
        self._last_detected_exe = exe
        if self._detected_app_var is not None:
            self._detected_app_var.set(f"{exe}  [{status}]")
        if self._add_detected_btn is not None:
            self._add_detected_btn.config(state="normal")

    def _add_exclusion_item(self, item: str) -> None:
        item = item.strip().lower()
        if not item or self._excl_text is None:
            return
        if item not in self._get_current_exclusions_from_text():
            text = self._excl_text.get("1.0", "end").rstrip()
            self._excl_text.delete("1.0", "end")
            self._excl_text.insert("1.0", (f"{text}\n{item}\n" if text else f"{item}\n"))
        self._detect_active_app()

    def _add_detected_to_exclusions(self) -> None:
        exe = getattr(self, "_last_detected_exe", None)
        if exe:
            self._add_exclusion_item(exe)

    def _open_window_picker(self) -> None:
        from ravan.ui.window_picker import WindowPickerWindow

        if self._root is not None:
            WindowPickerWindow(self._root, on_pick=self._add_exclusion_item).show()

    def _update_snip_display(self) -> None:
        if self._snip_text is None:
            return
        nl_esc = "\\n"
        lines = [f"{s.trigger} => {s.replacement.replace(chr(10), nl_esc)}" for s in self._managed_snippets]
        text = "\n".join(lines)
        self._snip_text.delete("1.0", "end")
        self._snip_text.insert("1.0", text)
        self._last_snip_text = text

    def _open_snippet_editor(self) -> None:
        from ravan.ui.snippet_editor import SnippetEditorWindow

        def on_editor_saved(snippets: list[Snippet]) -> None:
            self._managed_snippets = snippets
            self._update_snip_display()

        self._snippet_editor = SnippetEditorWindow(
            self._managed_snippets, on_saved=on_editor_saved, groups=getattr(self.cfg, "snippet_groups", None), parent=self._root
        )
        self._snippet_editor.show()

    def _save_then_close(self) -> None:
        try:
            self._save()
        except Exception:  # noqa: BLE001
            log.exception("Save-on-close failed; closing without saving")
        self._close()

    def flash_saved(self) -> None:
        if self._root is None or not self._root.winfo_exists():
            return
        try:
            self._saved_label.config(text="✓ " + t("settings.saved_flash", "Saved & applied"))
            if getattr(self, "_saved_flash_job", None):
                self._root.after_cancel(self._saved_flash_job)
            self._saved_flash_job = self._root.after(2500, lambda: self._saved_label.config(text=""))
        except Exception:  # noqa: BLE001
            pass

    def _close(self) -> None:
        self._open = self._built = False
        from ravan.ui.settings_voice_panel import stop_voice_preview

        stop_voice_preview(self)
        if self._saved_flash_job is not None and self._root is not None:
            try:
                self._root.after_cancel(self._saved_flash_job)
            except Exception:  # noqa: BLE001
                pass
            self._saved_flash_job = None
        if self._snippet_editor is not None:
            try:
                self._snippet_editor._close()
            except Exception:  # noqa: BLE001
                pass
            self._snippet_editor = None
        destroy_managed_toplevel(self._root, self._owned_tk_root)
        self._root = self._owned_tk_root = None

    def _reset_tab_defaults(self, tab_name: str) -> None:
        from ravan.ui.settings_reset import reset_tab_defaults

        reset_tab_defaults(self, tab_name)

    def _save(self) -> None:
        from ravan.ui.settings_save import save_settings_window

        self._finish_sections()
        save_settings_window(self)

    def _sync_push(self) -> None:
        from ravan.ui.settings_sync import do_sync_push

        do_sync_push(self)

    def _sync_pull(self) -> None:
        from ravan.ui.settings_sync import do_sync_pull

        do_sync_pull(self)
