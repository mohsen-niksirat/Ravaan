"""Save action handler for SettingsWindow."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Any

from ravan.core.config import Snippet, hotkey_to_text, save_config, text_to_hotkey
from ravan.core.i18n import t
from ravan.platform.startup import is_startup_enabled, set_startup


def _safe_int(var: tk.IntVar, default: int, min_val: int, max_val: int) -> int:
    try:
        val = int(var.get())
        return max(min_val, min(max_val, val))
    except (tk.TclError, ValueError, TypeError):
        return default


def save_settings_window(win: Any) -> None:
    """Validate and persist all configuration choices made in SettingsWindow."""
    hk_items = [
        (win._convert_var.get(), "convert"),
        (win._lang_var.get(), "language"),
        (win._clip_var.get(), "clipboard"),
        (win._norm_var.get(), "normalize"),
        (win._case_var.get(), "case"),
        (win._undo_var.get(), "undo"),
        (win._stats_var.get() if hasattr(win, "_stats_var") else "", "stats"),
        (win._pause_var.get() if hasattr(win, "_pause_var") else "", "pause"),
        (win._translit_hotkey_var.get() if hasattr(win, "_translit_hotkey_var") else "", "translit"),
    ]
    parsed = []
    for raw, name in hk_items:
        val = text_to_hotkey(raw)
        if raw.strip() and val is None:
            messagebox.showwarning("Ravan", f"Invalid {name} hotkey", parent=win._root)
            if hasattr(win, "_nb"):
                try:
                    win._nb.select(3)
                except Exception:
                    pass
            return
        parsed.append(val)
    convert, lang, clip, norm, case, undo, stats, pause, translit_hk = parsed

    # Validate no duplicate hotkeys
    seen: dict[str, str] = {}
    conflict_detail = None
    for (_raw, name), val in zip(hk_items, parsed, strict=True):
        if not val:
            continue
        txt = hotkey_to_text(val)
        if txt in seen:
            conflict_detail = (txt, seen[txt], name)
            break
        seen[txt] = name

    if conflict_detail:
        dup_key, first_name, second_name = conflict_detail
        name_labels = {
            "convert": t("settings.hotkey_convert", "Convert last word"),
            "language": t("settings.hotkey_lang", "Show language chip"),
            "clipboard": t("settings.hotkey_clip", "Clipboard history"),
            "normalize": t("settings.hotkey_norm", "Normalize text"),
            "case": t("settings.hotkey_case", "Cycle text case"),
            "undo": t("settings.hotkey_undo", "Undo last autocorrect"),
            "stats": t("settings.hotkey_stats", "Quick text stats"),
            "pause": t("settings.hotkey_pause", "Pause / Resume"),
            "translit": t("settings.hotkey_translit", "Phonetic Finglish"),
        }
        lbl1 = name_labels.get(first_name, first_name).rstrip(":")
        lbl2 = name_labels.get(second_name, second_name).rstrip(":")
        messagebox.showwarning(
            "Ravan",
            f"Duplicate hotkeys detected: '{dup_key}'!\n\n"
            f"It is assigned to both:\n• {lbl1}\n• {lbl2}\n\n"
            f"Each hotkey shortcut must be unique.",
            parent=win._root,
        )
        if hasattr(win, "_nb"):
            try:
                win._nb.select(3)
            except Exception:
                pass
        return

    cfg = win.cfg
    if hasattr(win, "_convert_scope_var"):
        cfg.convert_scope = win._convert_scope_var.get()
    if convert:
        cfg.convert_hotkey = convert
    if lang:
        cfg.lang_indicator_hotkey = lang
    if clip:
        cfg.clipboard_history_hotkey = clip
    if norm:
        cfg.normalize_hotkey = norm
    if case:
        cfg.case_hotkey = case
    if undo:
        cfg.undo_autocorrect_hotkey = undo
    if stats:
        cfg.quick_stats_hotkey = stats
    if pause:
        cfg.pause_hotkey = pause
    if translit_hk:
        cfg.translit_hotkey = translit_hk

    if hasattr(win, "_global_undo_var") and win._global_undo_var.get().strip():
        val = text_to_hotkey(win._global_undo_var.get())
        if val is None:
            messagebox.showwarning("Ravan", "Invalid global undo hotkey", parent=win._root)
            return
        cfg.global_undo_hotkey = val

    # Validate & persist AI and Voice hotkeys + settings
    for hk_attr, cfg_attr, lbl in (
        ("_ai_hotkey_var", "ai_assistant_hotkey", "AI assistant"),
        ("_ai_magic_hotkey_var", "ai_magic_hotkey", "AI magic"),
        ("_voice_hotkey_var", "voice_dictation_hotkey", "Voice dictation"),
    ):
        if hasattr(win, hk_attr):
            raw_hk = str(getattr(win, hk_attr).get()).strip()
            if raw_hk:
                parsed_hk = text_to_hotkey(raw_hk)
                if parsed_hk is None:
                    messagebox.showwarning("Ravan", f"Invalid {lbl} hotkey", parent=win._root)
                    return
                setattr(cfg, cfg_attr, parsed_hk)

    if hasattr(win, "_ai_enabled_var"):
        cfg.ai_assistant_enabled = bool(win._ai_enabled_var.get())
    if hasattr(win, "_ai_provider_var"):
        cfg.ai_provider = str(win._ai_provider_var.get()).strip().lower() or "ollama"
    if hasattr(win, "_ai_endpoint_var"):
        cfg.ai_endpoint_url = str(win._ai_endpoint_var.get()).strip()
    if hasattr(win, "_ai_model_var"):
        cfg.ai_model = str(win._ai_model_var.get()).strip()
    if hasattr(win, "_ai_api_key_var"):
        cfg.ai_api_key = str(win._ai_api_key_var.get()).strip()
    if hasattr(win, "_ai_magic_action_var"):
        cfg.ai_magic_action = str(win._ai_magic_action_var.get()).strip() or "formal_fa"
    if hasattr(win, "_ai_inline_completion_var"):
        cfg.ai_inline_completion_enabled = bool(win._ai_inline_completion_var.get())
    if hasattr(win, "_google_input_enabled_var"):
        cfg.google_input_enabled = bool(win._google_input_enabled_var.get())
    if hasattr(win, "_voice_enabled_var"):
        cfg.voice_dictation_enabled = bool(win._voice_enabled_var.get())
    if hasattr(win, "_voice_mode_var"):
        vm = str(win._voice_mode_var.get()).strip().lower()
        cfg.voice_mode = vm if vm in ("offline", "cloud", "hybrid") else "offline"
    if hasattr(win, "_voice_lang_var"):
        vl = str(win._voice_lang_var.get()).strip().lower()
        cfg.voice_language = vl if vl in ("fa", "en", "auto") else "fa"
    if hasattr(win, "_voice_device_id_var"):
        cfg.voice_device_id = _safe_int(win._voice_device_id_var, -1, -1, 64)
    if hasattr(win, "_voice_model_id_var"):
        cfg.voice_model_id = str(win._voice_model_id_var.get()).strip() or "whisper-base"
    if hasattr(win, "_voice_cloud_endpoint_var"):
        cfg.voice_cloud_endpoint = str(win._voice_cloud_endpoint_var.get()).strip() or "https://api.openai.com/v1"
    if hasattr(win, "_voice_cloud_model_var"):
        cfg.voice_cloud_model = str(win._voice_cloud_model_var.get()).strip() or "whisper-1"
    if hasattr(win, "_voice_api_key_var"):
        cfg.voice_api_key = str(win._voice_api_key_var.get()).strip()
    if hasattr(win, "_voice_streaming_preview_var"):
        cfg.voice_streaming_preview = bool(win._voice_streaming_preview_var.get())
    if hasattr(win, "_voice_auto_stop_eou_var"):
        cfg.voice_auto_stop_eou = bool(win._voice_auto_stop_eou_var.get())

    if hasattr(win, "_autofix_master_var") and not win._autofix_master_var.get():
        cfg.autofix_mode = "off"
    elif hasattr(win, "_autofix_mode_var"):
        cfg.autofix_mode = win._autofix_mode_var.get()
    if hasattr(win, "_auto_layout_switch_var"):
        cfg.auto_layout_switch = win._auto_layout_switch_var.get()
    if hasattr(win, "_auto_layout_mode_var"):
        cfg.auto_layout_mode = win._auto_layout_mode_var.get()
    if hasattr(win, "_managed_blacklist"):
        cfg.autofix_blacklist = list(win._managed_blacklist)

    cfg.prediction_enabled = win._prediction_var.get()
    if hasattr(win, "_prediction_auto_space_var"):
        cfg.prediction_auto_space = win._prediction_auto_space_var.get()
    if hasattr(win, "_suggestion_accept_enter_var"):
        cfg.suggestion_accept_enter = win._suggestion_accept_enter_var.get()
    if hasattr(win, "_show_lang_on_click_var"):
        cfg.show_lang_on_click = win._show_lang_on_click_var.get()
    if hasattr(win, "_lang_placement_var"):
        mapping = getattr(win, "_lang_placement_map", {})
        cfg.lang_indicator_placement = mapping.get(
            win._lang_placement_var.get(), "bottom_right"
        )
    if hasattr(win, "_overlay_custom_pos_var"):
        cfg.overlay_custom_pos = win._overlay_custom_pos_var.get()
    if hasattr(win, "_prediction_ui_style_var"):
        cfg.prediction_ui_style = win._prediction_ui_style_var.get()
    if hasattr(win, "_prediction_layout_var"):
        cfg.prediction_layout = win._prediction_layout_var.get()
    if hasattr(win, "_prediction_use_custom_colors_var"):
        cfg.prediction_use_custom_colors = win._prediction_use_custom_colors_var.get()
    if hasattr(win, "_prediction_custom_bg_var"):
        cfg.prediction_custom_bg = win._prediction_custom_bg_var.get()
    if hasattr(win, "_prediction_custom_fg_var"):
        cfg.prediction_custom_fg = win._prediction_custom_fg_var.get()
    if hasattr(win, "_prediction_custom_accent_var"):
        cfg.prediction_custom_accent = win._prediction_custom_accent_var.get()
    if hasattr(win, "_prediction_custom_border_var"):
        cfg.prediction_custom_border = win._prediction_custom_border_var.get()
    if hasattr(win, "_prediction_custom_highlight_var"):
        cfg.prediction_custom_highlight = win._prediction_custom_highlight_var.get()
    if hasattr(win, "_prediction_font_size_var"):
        cfg.prediction_font_size = _safe_int(win._prediction_font_size_var, 12, 9, 24)
    if hasattr(win, "_prediction_opacity_var"):
        cfg.prediction_opacity = _safe_int(win._prediction_opacity_var, 95, 50, 100) / 100.0
    if hasattr(win, "_learning_enabled_var"):
        cfg.learning_enabled = win._learning_enabled_var.get()
    cfg.autocorrect_enabled = win._autocorrect_var.get()
    if hasattr(win, "_autocorrect_mode_var"):
        cur_mode = win._autocorrect_mode_var.get()
        if not cfg.autocorrect_enabled:
            cfg.autocorrect_mode = "off"
        else:
            cfg.autocorrect_mode = "safe" if cur_mode == "off" else cur_mode
    if hasattr(win, "_theme_mode_var"):
        cfg.theme_mode = win._theme_mode_var.get()
    cfg.fix_punctuation_spacing = win._punct_spacing_var.get()
    cfg.auto_zwnj_enabled = win._zwnj_var.get()
    cfg.shift_space_zwnj = win._shift_space_var.get()
    if hasattr(win, "_hints_var"):
        cfg.enable_feature_hints = win._hints_var.get()
    if hasattr(win, "_translit_var"):
        cfg.translit_enabled = win._translit_var.get()
    if hasattr(win, "_orthography_guard_var"):
        cfg.orthography_guard_enabled = win._orthography_guard_var.get()
    if hasattr(win, "_orthography_mode_var"):
        om = str(win._orthography_mode_var.get()).strip().lower()
        cfg.orthography_guard_mode = om if om in ("off", "safe", "strict") else "safe"
    if hasattr(win, "_quick_undo_chip_var"):
        cfg.quick_undo_chip_enabled = win._quick_undo_chip_var.get()
    if hasattr(win, "_selection_toolbar_var"):
        cfg.selection_toolbar_enabled = win._selection_toolbar_var.get()
    if hasattr(win, "_app_profiles_enabled_var"):
        cfg.app_profiles_enabled = win._app_profiles_enabled_var.get()
    if hasattr(win, "_managed_app_profiles"):
        from ravan.core.profiles import sanitize_app_profiles

        cfg.app_profiles = sanitize_app_profiles(win._managed_app_profiles)
    if hasattr(win, "_managed_zwnj_blacklist"):
        cfg.zwnj_orthography_blacklist = [
            str(w).strip() for w in win._managed_zwnj_blacklist if str(w).strip()
        ]
    cfg.clipboard_history_enabled = win._cliphist_var.get()
    cfg.inline_calc_enabled = win._calc_var.get()
    cfg.quickpick_digits = win._digits_var.get()
    cfg.english_dict_enabled = win._en_dict_var.get()
    cfg.persian_dict_enabled = win._fa_dict_var.get()

    cfg.prediction_debounce_ms = _safe_int(win._debounce_var, 50, 0, 5000)
    cfg.prediction_max_candidates = _safe_int(win._maxcand_var, 5, 1, 9)
    cfg.min_prefix_len = _safe_int(win._minlen_var, 1, 1, 6)

    excl = [
        ln.strip().lower()
        for ln in win._excl_text.get("1.0", "end").splitlines()
        if ln.strip()
    ]
    cfg.excluded_apps = excl

    cur_snip_text = win._snip_text.get("1.0", "end").strip()
    if cur_snip_text == win._last_snip_text.strip():
        cfg.snippets = list(win._managed_snippets)
    else:
        snippets: list[Snippet] = []
        for ln in cur_snip_text.splitlines():
            if "=>" not in ln:
                continue
            trigger, _, repl = ln.partition("=>")
            trigger = trigger.strip()
            repl = repl.strip().replace("\\n", "\n")
            if trigger and repl:
                snippets.append(Snippet(trigger=trigger, replacement=repl))
        cfg.snippets = snippets

    if win._startup_var.get() != is_startup_enabled():
        if not set_startup(win._startup_var.get()):
            messagebox.showwarning(
                "Ravan", "Could not update startup entry", parent=win._root
            )
    cfg.launch_at_startup = win._startup_var.get()

    if hasattr(win, "_protocol_var"):
        from ravan.platform.protocol import (
            is_protocol_registered,
            register_protocol,
            unregister_protocol,
        )

        want_protocol = win._protocol_var.get()
        if want_protocol != is_protocol_registered():
            if want_protocol:
                register_protocol()
            else:
                unregister_protocol()

    from ravan.core.user_dict import save_user_words

    user_words = [
        ln.strip()
        for ln in win._user_words_text.get("1.0", "end").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    save_user_words(user_words)

    if hasattr(win, "_ui_language_var"):
        val = win._ui_language_var.get()
        cfg.ui_language = "fa" if "فارسی" in val else ("en" if "English" in val else "auto")

    # Cloud Sync fields
    if hasattr(win, "_sync_backend_var"):
        cfg.sync_backend = (
            "webdav" if "webdav" in win._sync_backend_var.get().lower() else "gist"
        )
    if hasattr(win, "_gist_token_var"):
        cfg.gist_token = win._gist_token_var.get().strip()
    if hasattr(win, "_gist_id_var"):
        cfg.gist_id = win._gist_id_var.get().strip()
    if hasattr(win, "_webdav_url_var"):
        cfg.webdav_url = win._webdav_url_var.get().strip()
    if hasattr(win, "_webdav_username_var"):
        cfg.webdav_username = win._webdav_username_var.get().strip()
    if hasattr(win, "_webdav_password_var"):
        cfg.webdav_password = win._webdav_password_var.get().strip()
    if hasattr(win, "_cloud_sync_var"):
        cfg.cloud_sync_enabled = win._cloud_sync_var.get()
    if hasattr(win, "_sync_learning_var"):
        cfg.sync_learning_profile = win._sync_learning_var.get()
    if hasattr(win, "_sync_interval_var"):
        try:
            cfg.sync_interval_min = int(win._sync_interval_var.get())
        except (ValueError, TypeError):
            cfg.sync_interval_min = 0

    if hasattr(win, "_offline_var"):
        cfg.strict_offline = win._offline_var.get()
    if hasattr(win, "_sound_var"):
        cfg.sound_feedback_enabled = win._sound_var.get()
    save_config(cfg)
    if win.on_saved:
        win.on_saved(cfg)
    # v2.6.1: Save no longer closes the window — it applies changes in place
    # (apply-on-change friendly). Closing the window also saves via
    # _save_then_close().
    if hasattr(win, "flash_saved"):
        win.flash_saved()
