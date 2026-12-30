"""Dialog opening and management mixin for RavanApp."""

from __future__ import annotations

import logging
from typing import Any

log = logging.getLogger(__name__)


class AppDialogsMixin:
    """Mixin for opening auxiliary windows and dialogs in RavanApp."""

    def open_settings(self: Any) -> None:
        if self._settings_window is not None and self._settings_window.open:
            return
        from ravan.ui.settings import SettingsWindow

        self._settings_window = SettingsWindow(
            self.cfg,
            on_saved=self._on_settings_saved,
            learning_engine=getattr(getattr(self, "predictor", None), "learning", None),
            parent=getattr(self.overlay, "_root", None),
        )
        self._settings_window.show()

    def open_snippet_editor(self: Any) -> None:
        if self._snippet_window is not None and self._snippet_window.open:
            return
        from ravan.ui.snippet_editor import SnippetEditorWindow

        self._snippet_window = SnippetEditorWindow(
            self.cfg.snippets,
            on_saved=self._on_snippets_saved,
            groups=getattr(self.cfg, "snippet_groups", None),
            parent=getattr(self.overlay, "_root", None),
        )
        self._snippet_window.show()

    def _on_snippets_saved(self: Any, snippets: list[Any]) -> None:
        self.cfg.snippets = snippets
        from ravan.core.config import save_config
        from ravan.core.snippet import SnippetEngine

        self.snippets = SnippetEngine.from_config(self.cfg)
        save_config(self.cfg)
        from ravan.core.i18n import t

        self.tray.notify(
            t(
                "notifications.snippets_saved",
                "Saved {count} snippets",
                count=len(snippets),
            )
        )

    def open_diagnostics(self: Any) -> None:
        if self._diagnostics_window is not None and self._diagnostics_window.open:
            return
        from ravan.ui.diagnostics import DiagnosticsWindow

        self._diagnostics_window = DiagnosticsWindow(
            snapshot_fn=self._get_diagnostics_snapshot,
            parent=getattr(self.overlay, "_root", None),
        )
        self._diagnostics_window.show()

    def _show_update_dialog(self: Any, release_info: dict[str, Any]) -> None:
        from ravan.ui.update_dialog import UpdateDialog

        def on_exit() -> None:
            if hasattr(self, "_single_instance") and self._single_instance:
                self._single_instance.release()
            self.stop()

        dialog = UpdateDialog(release_info, on_ready_to_exit=on_exit)
        dialog.show()

    def _show_onboarding(self: Any) -> None:
        if getattr(self, "_wizard_window", None) is not None and self._wizard_window.open:
            return
        from ravan.ui.wizard import FirstRunWizard

        parent = getattr(self.overlay, "_root", None)
        self._wizard_window = FirstRunWizard(
            self.cfg,
            on_complete=None,
            parent=parent,
        )
        self._wizard_window.show()

    def _drain_ui_actions(self: Any) -> None:
        import queue

        while True:
            try:
                action, arg = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            if action == "quit":
                self.stop()
                break
            elif action == "show_lang":
                self._show_lang_indicator()
            elif action == "settings":
                self.open_settings()
            elif action == "snippets":
                self.open_snippet_editor()
            elif action == "diagnostics":
                self.open_diagnostics()
            elif action == "set_prediction":
                self.set_prediction_enabled(bool(arg))
            elif action == "set_autocorrect":
                self.set_autocorrect_enabled(bool(arg))
            elif action == "set_autofix":
                self.set_autofix_enabled(bool(arg))
            elif action == "set_auto_zwnj":
                self.set_auto_zwnj_enabled(bool(arg))
            elif action == "toggle_pause":
                self.toggle_pause(10 if arg is None else int(arg))
            elif action == "toggle_manual_pause":
                self.toggle_pause(minutes=None)
            elif action == "quick_stats":
                self._show_quick_text_stats()
            elif action == "show_update":
                self._show_update_dialog(arg)
            elif action == "toggle_power_mode":
                self.toggle_power_mode()
            elif action == "set_power_mode":
                self.toggle_power_mode(force_state=bool(arg))
            elif action == "start_macro_recording":
                self.start_macro_recording()
            elif action == "stop_macro_recording":
                self.stop_macro_recording()
            elif action == "toggle_translit":
                if hasattr(self, "_toggle_translit"):
                    self._toggle_translit()
            elif action == "set_translit":
                if hasattr(self, "set_translit_enabled"):
                    self.set_translit_enabled(bool(arg))
                else:
                    self.cfg.translit_enabled = bool(arg)
                    from ravan.core.config import save_config

                    save_config(self.cfg)
            elif action == "clean_clipboard":
                if hasattr(self, "_clean_clipboard_text"):
                    self._clean_clipboard_text()
            elif action == "editor":
                from ravan.ui.offline_editor import open_editor

                open_editor(self.overlay._root, self.cfg)
            elif action == "quick_tips":
                self._show_quick_tips()
            elif action == "toast":
                if hasattr(self, "_show_toast_sync"):
                    self._show_toast_sync(str(arg))
                elif hasattr(self, "_show_toast"):
                    self._show_toast(str(arg))
            elif action in ("voice_pill_recording", "voice_pill_transcribing", "voice_pill_hide"):
                if hasattr(self, "_apply_voice_pill_action"):
                    self._apply_voice_pill_action(action, arg)
            elif action == "voice_auto_stop":
                if hasattr(self, "_finish_voice_dictation"):
                    self._finish_voice_dictation()
            elif action == "apply_bg_sync":
                from ravan.core.config import save_config
                from ravan.core.snippet import SnippetEngine

                new_snippets, ts = arg
                self.cfg.snippets = new_snippets
                self.cfg.last_sync_time = ts
                self.snippets = SnippetEngine.from_config(self.cfg)
                save_config(self.cfg)

    def set_prediction_enabled(self: Any, enabled: bool) -> None:
        self.cfg.prediction_enabled = enabled
        from ravan.core.config import save_config

        save_config(self.cfg)
        if not enabled:
            self._pending_predict = False
            self.overlay.hide()
            from ravan.platform.hook import set_popup_visible

            set_popup_visible(False)

    def set_autocorrect_enabled(self: Any, enabled: bool) -> None:
        from ravan.core.config import save_config
        from ravan.ui.app_tray import sync_autocorrect_state

        sync_autocorrect_state(self.cfg, getattr(self, "predictor", None), enabled)
        save_config(self.cfg)

    def set_autofix_enabled(self: Any, enabled: bool) -> None:
        self.cfg.autofix_wrong_layout = enabled
        if hasattr(self, "autofix") and self.autofix is not None:
            self.autofix.mode = "safe" if enabled else "off"
        from ravan.core.config import save_config

        save_config(self.cfg)

    def set_auto_zwnj_enabled(self: Any, enabled: bool) -> None:
        self.cfg.auto_zwnj_enabled = enabled
        from ravan.core.config import save_config

        save_config(self.cfg)

    def toggle_pause(self: Any, minutes: int | None = 10) -> None:
        import threading

        from ravan.core.i18n import t

        self.is_paused = not getattr(self, "is_paused", False)
        if self._pause_timer:
            self._pause_timer.cancel()
            self._pause_timer = None
        if self.is_paused:
            self._pending_predict = False
            self.overlay.hide()
            from ravan.platform.hook import set_popup_visible

            set_popup_visible(False)
            if hasattr(self, "_hide_selection_toolbar"):
                self._hide_selection_toolbar()
            if hasattr(self, "_hide_undo_chip"):
                self._hide_undo_chip()
            if minutes is not None and minutes > 0:
                self._pause_timer = threading.Timer(minutes * 60, self._auto_resume)
                self._pause_timer.daemon = True
                self._pause_timer.start()
                tray_min = minutes
                msg = t("tray.paused_msg", "Ravaan paused for {min} minutes.", min=minutes)
            else:
                tray_min = 0
                msg = t(
                    "tray.paused_manual_msg",
                    "Ravaan paused until you resume it.",
                )
        else:
            tray_min = 0
            msg = t("tray.resumed_msg", "Ravaan resumed.")
        if hasattr(self.tray, "set_paused"):
            self.tray.set_paused(self.is_paused, tray_min)
        self.tray.notify(msg, title="Ravaan")

    def _auto_resume(self: Any) -> None:
        if getattr(self, "is_paused", False):
            self._ui_queue.put(("toggle_pause", None))

    def _show_quick_tips(self: Any) -> None:
        from ravan.ui.quick_tips import QuickTipsWindow

        if not hasattr(self, "_quick_tips_window") or self._quick_tips_window is None:
            self._quick_tips_window = QuickTipsWindow(
                parent=getattr(self.overlay, "_root", None),
                cfg=self.cfg,
            )
        self._quick_tips_window.show()
