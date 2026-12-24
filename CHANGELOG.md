# Changelog

All notable changes to Ravaan (روان) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [4.4.2] - 2026-12-24

### Fixed
- **Clean Win32 Canvas Scrolling & Scroll UX Upgrade (`ravan/ui/theme_dwm.py`, `ravan/ui/settings_builder.py`, `ravan/ui/settings.py`)**:
  - Removed `WS_CLIPCHILDREN` from Settings scroll containers to eliminate vertical Win32 `BitBlt` ghosting/smearing during scrolling.
  - Fixed `_ScrollableTab` wheel handler scoping and upgraded scrolling with global smart MouseWheel routing, precision trackpad delta scaling (`yscrollincrement=18`), auto-hiding scrollbars, clamped `scrollregion` refresh, combobox/spinbox wheel hijack protection, `PageUp`/`PageDown`/`Home`/`End` keyboard navigation, and scroll-to-top on re-clicking the active sidebar section.

## [4.4.1] - 2026-12-24

### Fixed
- **Static Flicker-Free Settings Navigation & In-Place Live Preview (`ravan/ui/settings.py`, `ravan/ui/settings_builder.py`, `ravan/ui/prediction_sample.py`, `ravan/ui/settings_preview.py`, `ravan/ui/theme_dwm.py`)**:
  - Statically pre-built all 10 Settings tabs at target viewport width while withdrawn so switching sections never constructs widgets on the fly.
  - Replaced widget destruction in `Live preview` with persistent `PredictionSampleView` in-place updates, cached sidebar icons, no-op button redraw guards, `WS_CLIPCHILDREN`, and atomic Win32 `WM_SETREDRAW` batching.
- **Windows-Focused Release Pipeline (`.github/workflows/release.yml`)**:
  - Streamlined automated GitHub Releases exclusively for Windows artifacts (`Ravaan-Setup-*.exe`, `Ravaan-Portable-*.zip`, `SHA256SUMS.txt`) so Windows releases never block on non-Windows runner queues.

## [4.4.0] - 2026-12-24

### Added
- **Emerald-Slate Fluent Studio Settings & Chrome (`ravan/ui/settings.py`, `ravan/ui/settings_chrome.py`, `ravan/ui/theme_palettes.py`)**:
  - Redesigned `SettingsWindow` with grouped sidebar navigation (`Preferences`, `Workflow`, `More`), active-section mint indicator bar, `Ctrl+F` search pill, flat dark scrollbar, and pinned keycap shortcut footer (`Ctrl+Enter`, `Esc`, `Ctrl+Tab`).
  - Upgraded `FluentToggleSwitch` (`ravan/ui/widgets/controls.py`) with explicit `On`/`Off` text labels alongside thumb position and color, and aligned form controls across sections.
- **Responsive 2-Column Prediction Live Preview & `Neon HUD` (`ravan/ui/settings_prediction.py`, `ravan/ui/settings_preview.py`, `ravan/ui/prediction_sample.py`, `ravan/ui/theme_prediction_styles.py`)**:
  - Added responsive 2-column split placing `Prediction appearance` beside `Live preview` on wide viewports and stacking automatically on narrow viewports.
  - Mounted actual `CandidateRow` and `HintBar` popup widgets inside `Live preview` with instant updates on style, layout, font size, opacity, candidate count, and confirm-key changes.
  - Refined `Neon HUD` (`neon`) plum-violet palette and keycap badges while keeping all 12 styles and `"macos"` default untouched.
- **Structured Popup Keycap `HintBar` & Visual README Demos (`ravan/ui/overlay.py`, `ravan/ui/overlay_widgets.py`, `docs/assets/demos/*.gif`)**:
  - Added structured bottom key-hint bar (`1–5 Quick select`, `Tab`/`Enter Confirm`, `Esc Close`) and bordered left keycap badges on vertical candidate rows.
  - Added polished animated GIF demos to `README.md`, `README.fa.md`, and `docs/DEMO.md`.

### Fixed
- **Non-Blocking Settings & Modal Z-Order (`ravan/ui/settings.py`, `ravan/ui/wizard.py`, `ravan/ui/hub_preview_modal.py`, `ravan/ui/package_dialog.py`, `ravan/ui/package_export_dialog.py`, `ravan/ui/macro_dialog.py`, `ravan/ui/update_dialog.py`)**:
  - Replaced permanent `-topmost` locks on regular settings and dialog windows with a one-shot `_bring_to_front()` raise so other Windows applications freely come above Settings when clicked.

## [4.3.0] - 2026-12-23

### Added
- **Offline Contract & Mid-Request Stream Abort (`ravan/core/network.py`, `docs/OFFLINE_CONTRACT.md`)**:
  - Wrapped HTTP responses in `_GuardedResponse` so enabling strict offline mid-request immediately closes the stream and raises `URLError`.
- **Standalone Offline Editor & Output Kinds (`ravan/__main__.py`, `ravan/core/editor.py`, `ravan/ui/offline_editor.py`)**:
  - Added `--editor` standalone flag decoupled from `RavanApp` and global Win32 hooks.
  - Separated editor output kinds (`transform`, `report`, `lexicon`) so review/lexicon reports never overwrite source text via "Use result as input".
- **Persian Grammar & Offline Suite (`ravan/core/grammar_fa.py`, `ravan/core/domains.py`, `ravan/core/voice_post.py`, `ravan/core/multicaret.py`)**:
  - Expanded Persian preposition/formal rules with exact `(start, end)` spans, overlap resolution, and `include_style` filtering.
  - Added offline domain dictionaries, voice transcript post-processing & Whisper model recommender, and multi-caret `$N`/`$0` tabstop parser.
- **Local WAV Diagnostics, Hub Alignment & Packaging Clarity**:
  - Added `transcribe_local_file_detailed()` strictly offline in `ravan/core/voice_file.py`.
  - Aligned `hub/index.json` with `BUILTIN_HUB_PACKS` (`builtin://` URLs).
  - Relabeled POSIX release tarballs as `Ravaan-CLI-Dev-*` with SHA-256 sums and added `docs/OFFLINE_PACKAGING.md` and `docs/PLATFORM_CAPABILITIES.md`.

### Fixed
- **POSIX Clipboard Hardening (`ravan/platform/clipboard_posix.py`)**:
  - Selected Linux backend by active display session (`WAYLAND_DISPLAY` / `XDG_SESSION_TYPE` / `DISPLAY`), added subprocess timeouts, preserved raw UTF-8/ZWNJ/multiline text, and reported clear errors on headless/timeout/decode failures.

## [4.2.0] - 2026-12-23

### Added
- **Cross-Platform Foundation (`ravan/platform/posix.py`, `ravan/platform/__init__.py`, `tests/test_platform_posix.py`)**:
  - Added POSIX fallback adapter matching the Windows `ravan.platform` public surface for macOS (`darwin`) and Linux.
  - Added `build-posix` matrix job (`ubuntu-latest`, `macos-latest`) in `.github/workflows/release.yml` to test parity and attach `Ravaan-<os>-<ver>.tar.gz` artifacts to GitHub Releases.

## [4.1.0] - 2026-12-19

### Added
- **AI Model Discovery & Background Online Suggestions (`ravan/core/ai_models.py`, `ravan/ui/online_requests.py`, `ravan/ui/app_polling.py`, `ravan/ui/settings_ai_voice.py`)**:
  - Added automatic AI model discovery and integrated it into the `AI & Voice` settings panel.
  - Moved online suggestions to background execution (`online_requests.py`) to keep typing responsive.

## [4.0.0] - 2026-12-16

### Added
- **Centralized Networking & Strict Offline Mode (`ravan/core/network.py`, `ravan/core/voice_file.py`, `ravan/ui/settings_general.py`)**:
  - Routed AI, Hub, model downloads, online predictor, sync, updater, voice, and WebDAV requests through a centralized network layer.
  - Added a strict offline mode toggle in Settings (with save/reset support) and CLI enforcement.

## [3.9.0] - 2026-12-16

### Added
- **Local `whisper.cpp` Dictation & WAV Transcription (`ravan/core/voice.py`, `ravan/ui/offline_editor.py`, `ravan/ui/settings_voice_panel.py`)**:
  - Connected local `whisper.cpp` weights to voice dictation and offline WAV file transcription.

## [3.8.0] - 2026-12-16

### Added
- **Searchable Radial Commands & Chained Editor Actions**:
  - Added searchable radial command palette and support for chained editor actions.

## [3.7.0] - 2026-12-16

### Added
- **Clipboard Transformations & Background Windows OCR**:
  - Added clipboard transformation workflows and background Windows OCR processing.

## [3.6.0] - 2026-12-16

### Added
- **Mixed-Language Name Protection & Paragraph Conversion Preview**:
  - Protected mixed-language names during conversion and added previews for paragraph conversions.

## [3.5.0] - 2026-12-16

### Added
- **Local Persian Editing & Review from Tray (`ravan/core/editor.py`, `ravan/ui/offline_editor.py`)**:
  - Added local offline Persian editing and review accessible directly from the system tray.

## [3.4.0] - 2026-12-16

### Added
- **Per-App Session Context & Persian Verb Completions (`ravan/core/learning.py`, `ravan/core/predictor.py`)**:
  - Added per-app session context tracking and Persian verb completions.

## [3.3.0] - 2026-12-16

### Changed
- **Performance (`ravan/core/dict.py`, `ravan/core/learning.py`, `ravan/core/predictor.py`)**:
  - Reused context scores and rotated cached completions to reduce prediction overhead.

## [3.2.3] - 2026-12-16

### Fixed
- **Prediction Anchoring (`ravan/ui/overlay.py`)**:
  - Anchored Persian predictions on the right and English predictions on the left.

## [3.2.2] - 2026-12-16

### Fixed
- **Settings Tests**:
  - Updated settings tests to open AI and Voice through the sidebar before verifying save and reset.

## [3.2.1] - 2026-12-16

### Fixed
- **UI Stability**:
  - Kept predictions anchored and loaded settings sections on demand.

## [3.2.0] - 2026-12-16

### Added
- **Settings Redesign & New Prediction Styles**:
  - Redesigned Settings, isolated live prediction samples from settings preview, and added `Lagoon` and `Folio` prediction styles.

## [3.1.0] - 2026-11-23

### Added
- **Advanced Offline Suite (
avan/core/unit_converter.py, 
avan/core/emoji_search.py, 
avan/core/thesaurus.py, 
avan/core/advanced_paste.py, 
avan/platform/ocr.py)**:
  - Live bilingual unit, temperature, Rial/Toman/words, and 20+ city timezone conversions in calc.py.
  - Context-aware snippet macros: time-of-day greetings ({{greeting_fa}}, {{greeting_en}}), relative Jalali/Gregorian date arithmetic ({{jalali:+3d}}, {{date:-1w}}), and app-conditional expansions ({{if_app:telegram:...|...}}).
  - Bilingual emoji and typography symbol quick-search (:تیک, :rocket, :قلب:) integrated into live predictor and colon auto-expansion.
  - Offline Persian thesaurus (lookup_synonyms), context-aware homophone guard, and harakat helper.
  - Advanced Paste clipboard transformer (	sv_to_markdown, 	sv_to_json, clean_fa, url_to_markdown, strip_harakat, extract_links/emails/
umbers).
  - Zero-dependency Windows Native WinRT OCR (Windows.Media.Ocr) with automatic Persian ZWNJ and homophone normalization.
- **Online & Hybrid AI Suite (
avan/core/online_predictor.py, 
avan/core/ai.py, 
avan/ui/app_ai.py, 
avan/ui/settings_ai_voice.py)**:
  - Opt-in Google Input Tools API hybrid Finglish transliteration and predictor with bounded LRU cache and zero-lag offline fallback.
  - Opt-in AI inline sentence continuation suggestions (complete & quick_reply presets).
  - Direct in-place AI Magic hotkey (Ctrl+Alt+M) for instant selection or last-sentence transformation without opening a dialog, with Quick Undo support.

## [3.0.0] - 2026-11-16

### Added
- **Phase 1 — Fluent 2 UI Widget Kit & Settings Modularization (`ravan/ui/widgets/`, `ravan/ui/theme*.py`, `ravan/ui/settings*.py`)**:
  - Built 2x-DPI supersampled Pillow widget kit (`FluentToggleSwitch`, `FluentPillButton`, `FluentSegmentedControl`, `FluentEntry`, `FluentBadge`, `FluentCard`, `FluentSectionBanner`) with 22 crisp vector icons (`icons.py`) and eliminated legacy emojis/jagged borders across Settings controls.
  - Split oversized Settings and Theme monoliths into single-responsibility modules under 425 lines and refactored `i18n.py` for nested dotted-key lookup with 100% EN/FA locale parity.
- **Phase 2 — Voice 2.0 Offline & Hybrid Dictation (`ravan/platform/audio.py`, `ravan/core/model_manager.py`, `ravan/core/voice.py`, `ravan/ui/waveform_pill.py`)**:
  - Added zero-dependency WinMM (`winmm.dll`) 16kHz mono 16-bit microphone PCM capture streaming strictly in RAM (zero disk temp `.wav` writes).
  - Added `ModelManager` for atomic Whisper downloads with SHA-256 checksum verification (`%APPDATA%\Ravaan\models\`), Cloud Whisper/Groq API support with DPAPI keys, Persian grammar/ZWNJ post-processing, and a non-activating floating `WaveformPillWindow` equalizer capsule with `Esc` cancel.
- **Phase 3 — AI 2.0 Streaming Command Palette & Settings Studio (`ravan/core/ai.py`, `ravan/ui/ai_popup.py`, `ravan/ui/ai_diff.py`, `ravan/ui/selection_toolbar.py`, `ravan/ui/settings_ai_voice.py`, `ravan/ui/settings_voice_panel.py`)**:
  - Added real NDJSON/SSE streaming (`generate_stream`), Ollama model probing, provider presets (`Ollama`, `OpenAI`, `Gemini`, `Groq`, `OpenRouter`, `Custom`), and 7 bilingual presets (`rewrite`, `formal_fa`, `pro_en`, `fix_grammar`, `pinglish_to_fa`, `translate`, `summarize`).
  - Redesigned `AIAssistantPopup` into a Spotlight-grade draggable command palette with Before/After word diff toggle, upgraded `SelectionToolbarWindow` to Fluent vector pills, and added the `AI & Voice` Settings tab with connection test & live mic RMS level meter.
- **Phase 4 — Ravaan Hub `.ravaanpack` Browser (`ravan/core/hub.py`, `ravan/ui/hub_browser.py`, `ravan/ui/hub_preview_modal.py`)**:
  - Added cached community pack index fetching with curated 4-category offline packs (`Official Letters`, `Coding Prompts`, `Medical & Legal`, `Proverbs & Symbols`), HTTPS & SHA-256 verification via `package.py`, searchable card grid UI, preview modal, and 1-click install/update/uninstall.
- **Phase 5 — v3.0.0 Hardening & Packaging**:
  - Added cross-platform AST 3-layer dependency enforcement and core parity tests (`tests/test_v3_core_parity.py`), enabled them on Ubuntu CI, and bumped all installers and manifests (`Winget`, `Scoop`, `Chocolatey`, `Inno Setup`, `pyproject.toml`) to `3.0.0`.

## [2.7.4] - 2026-11-13

### Fixed
- **Tray Pause Controls & Quick Toggles (`ravan/ui/tray.py`, `ravan/ui/app_tray.py`, `ravan/ui/app_dialogs.py`, `ravan/ui/app_actions.py`, `ravan/ui/app_autofix.py`)**:
  - Separated the top Tray menu toggle into a manual indefinite pause that stays paused until clicked again, distinct from `Pause for 10 min`.
  - Fixed `Power Mode (Focus Typing)` in Quick Toggles so tray clicks execute overlay hiding, popup suppression hooks, duration timers, and notifications, while keeping tray checkmarks synchronized with hotkeys.
  - Fixed `Autocorrect` Quick Toggle remaining off when `autocorrect_mode` had previously been set to `"off"` in Settings.
  - Localized Tray status labels and Finglish mode toggle notifications (`en.json` / `fa.json`) and fixed `Open logs folder` callback signature for `pystray`.
- **Smart Context-Aware Prediction Triggers (`ravan/ui/key_handler.py`, `ravan/ui/app.py`, `ravan/ui/app_polling.py`, `ravan/platform/hook.py`, `ravan/core/normalizer.py`, `ravan/core/learning.py`, `ravan/core/predictor.py`)**:
  - Automatically schedule next-word prediction when selecting a suggestion via quick-pick digits, arrows, Tab, Enter, or mouse click with auto-space enabled.
  - Prevented unsolicited predictions after clipboard paste (`Ctrl+V`, `Win+V`, `Shift+Insert`, `Alt+V`, right-click Paste) and eliminated fast modifier-release races via hook modifier snapshotting.
  - Prevented numeric tokens, formatted numbers, and sentence-ending punctuation from triggering suggestions or polluting learning models.

## [2.7.3] - 2026-11-12

### Added
- **Modern Fluent 2 / Studio Settings Redesign (`ravan/ui/settings.py`, `ravan/ui/settings_builder.py`)**:
  - Replaced flat tabs with a bilateral RTL/LTR Sidebar Navigation panel, top hero banner with version badge and search pill, and pinned bottom action footer.
  - Rebuilt all Settings sections (`General`, `Auto-Fix`, `Prediction`, `Hotkeys`, `Exclusions`, `Snippets`, `Cloud Sync`, `About`) using grouped elevated cards (`TLabelframe`) and section title banners.
  - Added an interactive 10-style visual gallery selector grid in the Prediction Studio alongside the live preview.
  - Styled all raw `tk.Text` editors (custom words, excluded apps, snippets) with dark/light theme tokens and crisp contrast.

### Fixed
- **1:1 Visual Parity Between Live Suggestion Box and Settings Preview (`ravan/ui/overlay.py`, `ravan/ui/theme.py`, `ravan/ui/preview_graphics.py`)**:
  - Fixed Persian RTL `CandidateRow` packing where badges (`❶`) and Persian text both packed to the right without `anchor="e"`, causing centered text and reversed badge columns; badges now anchor on the left column and Persian words right-align cleanly on the right column, matching the Settings preview.
  - Added horizontal pill inset padding (`padx=6`) and synchronized `material` and `minimal` style tokens (`show_grip`, `show_separators`, `border_width`, `keycap` badges) with the preview renderer.
  - Wired custom color palettes (`prediction_use_custom_colors`), horizontal ribbon preview rendering, `popup_offset_x/y`, horizontal clipboard navigation (`Left`/`Right`), and `continuation_suggestions_enabled` end-to-end.

## [2.7.2] - 2026-11-09

### Added
- **Smart Last-Sentence Layout Toggle (`convert_hotkey`)**:
  - Enhanced layout conversion hotkey (default: `Pause`) to convert the entire last typed sentence/phrase in the active line when no text is selected, automatically detecting sentence terminators (`.`, `!`, `?`, `؟`, `\n`).
  - Added rapid 2.0s toggle-back (instant undo/redo) on repeated hotkey press.
  - Added automatic keyboard layout switching to the target language (`switch_to_language`) after converting selection or sentence.
  - Added `convert_scope` setting in Hotkeys tab to choose between "Last sentence / phrase" and "Last word only".
- **CandidateRow Architecture for Prediction Overlay**:
  - Isolated multi-widget layout for candidate rows in `overlay.py` to permanently eliminate Uniscribe BiDi glyph reversals and unmapped boxes (`█`).

### Fixed
- **Prediction Suppression on Copy/Paste and Application Shortcuts**:
  - Suppressed prediction popup and cancelled pending predictions on `Ctrl+V`, `Shift+Insert` (Paste), `Ctrl+C` (Copy), and `Ctrl+X` (Cut).
  - Cleared keystroke journal on paste and cut to prevent stale prediction suggestions over external text.
  - Repositioning caret via mouse click now resets the keystroke journal.
- **Settings Preview Cleanup**:
  - Replaced glitchy backdrop canvas with a clean simulated editor canvas and live typing caret.
  - Optimized vertical spacing to eliminate unnecessary scrollbars.


## [2.7.1] - 2026-11-06 - Distinct Style Preview & Stale Acrylic Fix

### Fixed
- **Suggestion-Box Styles Looked Identical (ravan/ui/settings.py)**:
  - The live preview rendered near-identical materials for every style — the macOS and Fluent dark palettes are almost the same, and glass translucency was invisible on the opaque Settings window. The preview now draws the mock popup over a simulated desktop and blends each style material with it (macos 0.82 acrylic tint, glass 0.55 see-through, classic fully opaque), with a per-style description caption — every style is now visibly distinct.
- **Stale Acrylic After Style Switch (ravan/ui/theme.py)**:
  - Switching away from the macOS style did not disable the previously-applied acrylic accent (`SetWindowCompositionAttribute`); the blur lingered behind other styles. The accent is now explicitly disabled whenever a non-acrylic style is active.

### Added
- **Regression Test**: `test_settings_preview_is_distinct_per_style` locks in distinct preview materials for macos / glass / classic.

## [2.7.0] - 2026-11-05 - Configurable Language Chip, Sticky Predictions, Typing Lag Fixes & macOS-Style Suggestion Box

### Added
- **Configurable Language Chip Placement**: new «جای نمایش نشانگر زبان» setting — bottom-right just above the tray icons (new default), any other screen corner, or the classic at-caret behavior; applied to both the mouse-click chip and the layout-change chip.
- **macOS-Style Suggestion Box (`prediction_ui_style = "macos"`, new default)**: acrylic blur-behind material with color-key transparency, hairline DWM border, rounded corners, macOS accent palette and refined typography/spacing; automatic fallback to translucent alpha where the OS refuses the acrylic accent. Selectable alongside modern / compact / glass / classic.
- **Live Style Preview in Settings**: a mini suggestion box inside the Prediction tab renders the selected design instantly and refreshes on every change.
- **Apply-on-Change**: suggestion-box design and language-chip placement apply live on selection (no Save needed, no disk write until Save/close).
- **Save Keeps the Window Open**: the Save button now applies + persists in place with a transient bilingual confirmation; closing the window saves pending changes first (close-with-change). Cancel / Escape remain explicit discard paths.
- **Deferred Persistence**: learning model and clipboard history are no longer written on every event — lazy saves with periodic flush (15 s) and flush-on-exit.
- **Regression Suite (tests/test_v2_7_features.py)**: corner anchoring, sticky popup, deferred persistence, settings apply-on-change / close-with-change.

### Fixed
- **Typing Lag (root cause)**: the learning model was serialized + DPAPI-encrypted + written to disk on EVERY completed word, stalling the UI thread as the model grew; typing now stays fast regardless of model size.
- **Keystroke Echo Latency**: the overlay pumped a full Tk `update()` on every ~8 ms loop tick, starving the keyboard-hook thread of the GIL; full event processing is now throttled to ~40 Hz while idle-tasks still run every tick.
- **Prediction Popup Flicker**: a mid-word candidate gap no longer hides the box — it stays until the next keystroke refreshes it, a word completes, Esc, or the timeout fires. Default timeout raised 4 s → 8 s (existing configs migrated automatically).
- **Prediction Popup Drag/Click Broken in macOS Style**: colorkeyed pixels are click-through on Windows; candidate rows, the drag grip and the hint bar now use a non-keyed material color so dragging and mouse acceptance work while the acrylic shows at the frame edges.
- **Stale Colors After Theme Change**: changing theme/style while the popup was visible kept old row colors on screen; the popup now re-renders immediately.

## [2.6.1] - 2026-11-05 - Delivered-Key Accounting Fixes, Config Hardening & Privacy Filters

### Fixed
- **Delivered-Key Accounting Across Trigger Sites (ravan/ui/key_handler.py)**:
  - Physical trigger keys (`=`, punctuation, space, brackets) reach the target application through the keyboard hook while Ravaan processes them; seven trigger sites miscounted that delivered character and corrupted typed text (e.g. `1+2=` produced `13`, `کتاب .` deleted the dot instead of the stray space, `?` produced `?؟`, `کتاب(` produced `کتاب( `).
  - Inline calculator (`=`), rounding/currency follow-up macros, Smart Persian punctuation, punctuation-spacing fix, space-before-bracket, and Shift+Space ZWNJ now all follow the same "+1 delivered character" convention as the core word-replacement path, keeping the journal and the target buffer in sync.
- **Inline Calculator Match Span & Non-Finite Results (ravan/core/calc.py)**:
  - Queries with a space before the trigger (`12000 =t`, `12+3 =2`) reported a truncated match length, leaving stray leading digits behind (`112,000 تومان`).
  - `inf`/`nan` results from huge literals (`1e999`) or float overflow are now rejected instead of leaking into typed text.
- **Smart Quote Pairing Across Segments (ravan/core/normalizer.py)**:
  - Mixed Latin/Persian quotes on one line (`"hello" و "سلام"`) no longer pair across neighbouring quoted segments, which corrupted both quotations.
- **Dot/Colon Spacing vs Filenames & Acronyms (ravan/core/normalizer.py)**:
  - The space-after-dot/colon rule no longer breaks `test.py`, `U.S.A`, or other Latin tokens; Persian sentence dots keep the automatic spacing (`سلام.دوست` → `سلام. دوست`).
- **Language Indicator Chip Visibility (ravan/ui/app_actions.py, ravan/ui/app_polling.py)**:
  - The click/hotkey language chip was hidden by the popup timeout on the very next loop tick (~8 ms); showing it now resets the popup timer so the overlay fade-out works as designed.
- **Quick Accent Enter Leak (ravan/ui/app_accent.py)**:
  - While the accent bar is visible, Enter is now swallowed so accepting a letter variant can no longer submit forms or insert newlines in the target app.
- **Deep Link Parameter Flood (ravan/platform/protocol.py)**:
  - `ravan://` URLs with more than 20 parameters are cleanly rejected instead of crashing the launcher (`parse_qs` ValueError).
- **Config Save Race (ravan/core/config.py)**:
  - A concurrent reader of `config.json` on Windows could make `os.replace` fail with `PermissionError` and drop that save; saves now retry briefly.
- **Prediction Opacity Guard (ravan/core/config.py)**:
  - A single non-numeric `prediction_opacity` value no longer resets the entire configuration to defaults (snippets and settings are preserved).

### Security
- **Credential Target Allowlist (ravan/core/config.py)**:
  - `wincred:` references inside `config.json` are now restricted to Ravaan's own three Credential Manager targets; a malicious imported config can no longer read another application's stored credential and send it to an attacker-controlled WebDAV/AI endpoint.
- **Clipboard History Private-Key Filter (ravan/core/cliphistory.py)**:
  - OpenSSH, DSA, and PGP private keys are now caught by the sensitive-content filter (previously only RSA/EC), keeping them out of the plaintext `clipboard_history.json`.

### Added
- **Regression Suite (tests/test_debug_fixes.py)**: 10 tests locking down the fixes above.

## [2.6.0] - 2026-11-01 - Windows 11 Fluent 2 UI Redesign, Bundled Vazirmatn Font, Mouse Click Language Indicator & New Brand Icon

### Added
- **Click-to-Show Keyboard Language Indicator & Resilient Positioning (ravan/ui/app_polling.py, ravan/ui/overlay.py, ravan/ui/app_actions.py)**:
  - Automatically displays current active keyboard layout language indicator («فارسی» / «English») upon mouse click in any text input area, before typing even begins.
  - Formatted language labels with national flags and friendly labels instead of raw acronyms.
  - Resilient caret fallback querying cursor position to prevent top-left screen placement in non-UIA applications.
  - Added toggle `show_lang_on_click` in Settings -> General Options.
- **Modern High-Fidelity App Icon (ravan/data/icon.png, ravan/data/icon.ico)**:
  - Updated application icon across tray, window titlebars, taskbar, and installer with the newly designed golden/white pen nib "R" badge on rounded teal card.
- **Suggestion Acceptance Restricted to Digits 1–5 (ravan/platform/hook.py, ravan/ui/key_handler.py, ravan/ui/app_polling.py)**:
  - Enter key no longer accepts predictions or swallows key events by default (`suggestion_accept_enter = False`), allowing direct URL navigation in browsers and uninterrupted newlines.
  - Candidates are accepted via digit keys 1–5 or mouse click.
- **Autocorrect Disabled by Default (ravan/core/config.py)**:
  - `autocorrect_enabled` is now disabled (`False`) by default for clean, zero-interference typing experience out of the box.
- **Windows 11 Fluent 2 Design & Persian Typography (ravan/ui/theme.py, ravan/data/fonts/)**:
  - Bundled authentic high-fidelity Vazirmatn fonts (Regular, Medium, Bold) into `ravan/data/fonts/` and integrated runtime in-memory font registration via Windows GDI (`AddFontResourceExW`) without requiring administrator font installation.
  - Comprehensive modern TTK styling engine implementing Fluent 2 design language across the entire application: custom styled TNotebook with accent active tabs, modern TButton with hover/pressed states, Accent.TButton with high-contrast text, styled rounded TEntry, polished Treeview headings and alternating rows, and smooth modern scrollbars.
  - Windows 11 immersive dark mode titlebars (`DWMWA_USE_IMMERSIVE_DARK_MODE` attributes 20/19) and rounded window corners (`DWMWCP_ROUND`).
  - Restyled every dialog and window: Quick Tips & Shortcuts, Setup Wizard, Statistics Popup, Snippet Editor, Update Dialog, Crash Dialog, Diagnostics, Window Picker, Package Dialogs, and Macro Dialog.
- **Auto-Fix Layout Quick Toggle in System Tray (ravan/ui/tray.py, ravan/ui/app_tray.py)**:
  - Added dedicated «اصلاح خودکار چیدمان (sghl←سلام)» / «Auto-Fix Layout» quick toggle directly to the Windows system tray right-click menu, allowing instant switching of wrong-layout keyboard auto-correction.
- **Master Checkbox for Auto-Fix in Settings (ravan/ui/settings_autofix.py)**:
  - Added a synchronized master toggle checkbox in Settings -> Auto-Fix tab for quick enabling/disabling of wrong-layout correction, linked reactively to the Safe / Aggressive radio buttons.
  - Added default reset handling for Auto-Fix settings tab.

### Fixed
- **Prediction Overlay Position Stability (ravan/ui/overlay.py, ravan/ui/app_polling.py)**:
  - Fixed issue where the suggestion box jumped with every single keystroke; coordinates stay anchored and locked.
- **Empty Ghost Box Elimination (ravan/ui/overlay.py, ravan/ui/app_polling.py)**:
  - Fixed issue where an empty prediction frame remained on screen when text was deleted with Backspace.
- **Fast Typing & Backspace Keystroke Synchronization (ravan/ui/key_handler.py)**:
  - Hardware Backspace is never suppressed by synthetic cooldowns, preventing journal desync during rapid typing.
- **Overlay Focus Retention & Zero Typing Interruption (ravan/ui/overlay.py, ravan/ui/app_polling.py)**:
  - Strictly enforced WS_EX_NOACTIVATE and SW_SHOWNOACTIVATE; non-modal popups never pause background keystrokes.
- **System Tray Quick Toggles Desynchronization & Race Condition (ravan/ui/app_tray.py, ravan/ui/tray.py)**:
  - Eliminated the race condition where toggling Autocorrect or other quick toggles in the tray menu required clicking twice and appeared to re-enable itself.
  - Quick toggle callbacks now mutate `app.cfg`, update predictors/engines, and save to disk synchronously before enqueuing events for the UI thread, ensuring pystray's immediate checkmark queries receive the exact updated state on the very first click.
  - Added explicit Win32 menu refresh (`update_menu()`) across all tray toggle actions.
- **Settings Autocorrect & Mode Synchronization (ravan/ui/settings_builder.py, ravan/ui/settings_save.py)**:
  - Connected `win._autocorrect_var` and `_autocorrect_mode_var` via bidirectional reactive traces. Disabling autocorrect automatically disables the mode combobox, and selecting mode "off" unchecks the master box, eliminating mismatched configurations.


## [2.5.0] - 2026-10-29 - Smart Persian Numbers, Currency, Date/Time Expansion, Typography & UI Polish

### Added
- **Smart Persian Numbers to Words & Currency Triggers (
avan/core/num2words.py, 
avan/core/snippet.py)**:
  - Expanded inline number triggers: typing any number followed by # directly expands to full Persian words (e.g. 1500000# -> «یک میلیون و پانصد هزار»).
  - Currency triggers: 1500000ت# and 1500000/ت expand to Toman words («یکصد و پنجاه هزار تومان»).
  - Rial triggers: 1500000ر#, 1500000/ر, and 1500000/ریال expand to Rial words («یک میلیون و پانصد هزار ریال»).
  - Thousands separator macro: 2500000/s expands to «۲,۵۰۰,۰۰۰».
- **Expanded Jalali (Shamsi) & Gregorian Date/Time Triggers (
avan/core/snippet.py)**:
  - Natural suffix triggers for Persian typing: امروز/, امروز#, 	oday/, 	oday# expand to current Jalali ISO date (e.g. «۱۴۰۵/۰۸/۰۸»).
  - Textual Persian date triggers: تاریخ/, تاریخ#, 	arikh/ expand to full formatted date («۸ آبان ۱۴۰۵»).
  - Weekday triggers: روز/, /روز, weekday/ expand to Persian weekday name («چهارشنبه»).
  - Time triggers: ساعت/, ساعت#, 	ime/, 	ime# expand to current time in Persian/English digits.
- **Digit Toggle Hotkey (Ctrl+Alt+N) (
avan/ui/app_actions.py, 
avan/core/config.py)**:
  - Added dedicated global hotkey (Ctrl+Alt+N) to toggle digits between Persian (۱۲۳) and English (123) for selected text or the last typed word.
- **Real-Time Smart Persian Punctuation & Typography (
avan/ui/key_handler.py)**:
  - Auto-converts ASCII question mark (?), comma (,), and semicolon (;) to Persian typographic marks («؟»، «،»، «؛») when typing in Persian context.
  - Automatically inserts spacing before opening brackets and guillemets ((, [, «) when typed directly after a word.
  - Automatically trims erroneous spaces preceding closing punctuation marks (., !, ?, ؛, ،, ؟, ), ], »).
- **Smooth Fluent Fade-In Overlay Animation (
avan/ui/overlay.py)**:
  - Integrated 60 FPS smooth alpha transition (fade-in) when the suggestions popup appears, providing a native, fluid Windows 11 feel.


## [2.4.0] - 2026-10-28 - Caret Focus Fix, Frequency Ranking, Fast Typing Pipeline, Tray Status & Modern Icon

### Added
- **Modern Fluent Design Multi-Resolution Icon (
avan/data/icon.ico)**:
  - Replaced legacy icon with a professional, high-resolution application icon featuring a Windows 11 Fluent squircle container, vibrant blue-to-cyan mesh gradient, subtle glass acrylic edge, and stylized Persian calligraphy «ر» with a glowing typing caret accent.
  - Exported in all standard Windows ICO resolutions: 256x256, 128x128, 64x64, 48x48, 32x32, and 16x16.
  - Added dedicated generator script scripts/generate_icon.py.
- **System Tray Live Status Indicator & Pause Refresh (
avan/ui/tray.py)**:
  - Added dedicated status header at top of tray menu showing real-time operational status (🟢 Ravaan: Active / ⏸️ Ravaan: Paused).
  - Added explicit bilingual pause/resume action item (⏸ Pause for 10 min / ▶ Resume Ravaan).
  - Added automatic Win32 menu refresh on state transitions via update_menu() so tray status and labels update instantaneously.

### Fixed
- **Prefix Relevance & Frequency Ranking for Short Prefixes (
avan/core/dict.py)**:
  - Resolved suggestion degradation where 1-2 character prefixes (e.g. typing «س») returned low-frequency alphabetical entries («سؤال», «سئوال») instead of common daily words.
  - Implemented Table 2 (frequency order) scanning and single-character top-frequency caching so typing «س» immediately suggests top words («سال», «سلام», «ساعت», «سیب‌زمینی»).
  - Expanded search scan limits for longer prefixes so alphabetical slicing does not prematurely truncate high-frequency completions.
- **Caret Focus Theft & Input Deactivation (
avan/ui/overlay.py)**:
  - Eliminated focus deactivation and caret blink loss in chat applications (e.g., Telegram Desktop) by transitioning overlay window management to pure native non-activating Win32 calls (ShowWindow with SW_SHOWNOACTIVATE and SW_HIDE) and eliminating Tkinter withdraw() / deiconify() focus cycling.
- **Fast-Typing Keystroke Dropping & Input Queue Lag (
avan/platform/caret.py, 
avan/ui/app_polling.py, 
avan/ui/app.py)**:
  - Eliminated input thread synchronization blocking by skipping redundant get_caret_rect() / AttachThreadInput calls when the overlay is already active or in a custom position.
  - Increased caret position cache from 30ms to 250ms during active typing bursts.
  - Reduced suppression window after text replacement to 30ms to prevent eating subsequent fast-typed keystrokes.
- **Release Workflow Duplicate Portable Zip (.github/workflows/release.yml)**:
  - Cleaned up duplicate portable zip generation (Ravaan--portable.zip and Ravaan-Portable-.zip) so only the single standardized Ravaan-Portable-.zip is built, verified, and uploaded.


## [2.3.0] - 2026-10-27 - Non-Interfering Overlay, Auto-Space, Draggable Position & UI Customization

### Added
- **Focus-Safe Non-Interfering Overlay**:
  - Completely prevented typing focus loss and cursor/caret deactivation by using native Windows SW_SHOWNOACTIVATE and extended window styles WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST.
  - Excluded the floating prediction overlay from _is_foreground_self() so typing events are never discarded when suggestions appear.
  - Ensured the active text field and blinking caret in third-party applications (Notepad, Word, browser, etc.) remain continuously focused and active without mouse interruption.
- **Configurable Auto-Space After Candidate Insertion**:
  - Automatically appends a trailing space after accepting a suggested candidate via number keys (1–5), Enter, or mouse click.
  - Added setting prediction_auto_space: bool = True (persisted in config and toggled in Settings dialog) allowing users to enable or disable automatic space insertion.
- **Draggable Suggestion Box with Persistent Position**:
  - The suggestion popup is now smoothly draggable with the mouse across any monitor and retains the last user-chosen custom position.
  - Added drag grip header (⋮⋮ روان) with move cursor (fleur) and drag support on all overlay components.
  - Added setting overlay_custom_pos: bool and coordinates (overlay_pos_x, overlay_pos_y), along with a one-click reset position button in Settings.
- **Prediction Box UI Customization**:
  - Added selectable visual styles: modern (rounded card), compact (minimal padding/font), glass (semi-transparent translucent HUD), and classic (traditional tooltip border).
  - Added custom controls in Settings for suggestion font size (9–18 pt), opacity/transparency (60–100%), and style mode.
  - Full bilingual i18n support in English and Persian locales for all new settings.

## [2.2.0] - 2026-10-27 - Platform Test Markers & Repo Hygiene

### Changed
- **Platform Test Markers & Conftest (`tests/conftest.py`)**:
  - Added `windows` marker in `pyproject.toml` for tests requiring Windows-specific Win32/ctypes APIs.
  - Implemented automatic platform skip guard in `tests/conftest.py` so tests marked `windows` cleanly skip on non-Windows environments without collection errors.
  - Decorated Windows-dependent test suites (`test_singleinstance.py`, `test_platform_mock.py`, `test_qa_windows.py`, `test_hook_resilience.py`, `test_auto_layout_switch.py`, `test_clipboard.py`, `test_selftest.py`, `test_sound.py`).

### Fixed
- **Cross-Platform Test Collection**:
  - Guarded `ctypes.WinDLL("kernel32")` in `ravan/platform/singleinstance.py` with `hasattr(ctypes, "WinDLL")` to prevent import crashes during non-Windows test collection.
  - Added `pytest.importorskip("yaml")` in documentation and packaging tests to gracefully handle environments without optional dev dependencies.
- **Repository Hygiene**:
  - Updated `.gitignore` to explicitly include `*.pyc` and `*.spec.bak`.
  - Verified and documented presence of source lexicons (`words_fa.txt`, `words_en.txt`) needed by dictionary compiler and test suite.
## [2.1.0] - 2026-10-27 - Persian Grammar & Assistant Refinement

### Added
- **Persian Grammar, Preposition Detachment & Tanween Assistant (`ravan/core/grammar.py`)**:
  - Detaches fused prepositions according to Academy rules (e.g. «به نام» not «بنام», «به سوی», «به عنوان»).
  - Safeguard preserving colloquial verbs such as «بیاد» (third-person subjunctive of آمدن).
  - Adverbial Tanween Fatha restoration («حتماً», «واقعاً», «مثلاً») while preserving non-adverbial plurals like «عرفا».
  - Compound word cohesion and ZWNJ standardization («گفت‌وگو»، «روبه‌رو»، «راه‌حل‌ها»، «دست‌دوم»).
  - Silent Heh ezafe correction («خانه ی من» -> «خانه‌ی من») with lookahead supporting digits and Latin words.
  - Integration with `normalize_persian(..., fix_grammar=True)` and `clean_pasted_text(..., fix_grammar=True)`.
  - CLI subcommand: `ravan-cli grammar <text> [--fix]` for terminal diagnostics and direct correction.
  - Comprehensive unit test suite in `tests/test_grammar.py`.

### Fixed
- **Snippets 3.0 Image Snippets**: Implemented missing `send_ctrl_v()` injection helper in `ravan/platform/inject.py` to prevent runtime error on image snippet expansion.
- **Onboarding Wizard Presets**: Added bidirectional compatibility properties (`word_prediction_enabled`, `autofix_wrong_layout`, `fix_punctuation`, `language`) on `Config` ensuring wizard presets actively persist to runtime configuration.
- **Autofix Engine Type Safety**: Corrected invalid `UserDictionary` import in `ravan/core/autofix.py` to `Dictionary | None`.
- **CLI & Settings Dialogs**: Resolved CLI subcommand variable reuse and hardened SettingsWindow against uninitialized widget access during early/headless calls.

## [2.0.0] - 2026-10-21 - Major Milestone (Snippets 3.0, .ravaanpack Hub-lite & Feature Parity)

### Overview / خلاصه‌ی تغییرات
Ravaan v2.0.0 is a milestone release delivering complete parity with international tools (Punto Switcher, Espanso, Beeftext, PowerToys) and introducing native Persian typing superpowers:
- **English**: Adds Snippets 3.0 with ReDoS-safe regex triggers, interactive modal forms (`{{field:choice}}`, `{{field:multiline}}`), native clipboard image snippets, per-app application groups, and verified `.ravaanpack` portable packages with SHA-256 tamper refusal. Fully integrates auto-fix layout correction, Finglish transliteration, Quick Accent Persian character variants, AI Assistant, and offline Voice Dictation.
- **فارسی**: نگارش ۲.۰.۰ روان جهشی بزرگ در امکانات و امنیت است؛ مجهز به اسنیپت‌های نسخه ۳.۰ (عبارات باقاعده ایمن، فرم‌های تعاملی، درج مستقیم تصویر و فیلتر برنامه‌ها)، پکیج‌های اشتراک‌گذاری آفلاین `.ravaanpack` با راستی‌آزمایی هش SHA-256، اصلاح خودکار چیدمان اشتباه کیبورد، تایپ فینگلیش به فارسی، نوار انتخابگر تنوع حروف و دستیار هوش مصنوعی و صوتی.

### Added - Round 5 Phase 4: Snippets 3.0 .ravaanpack Packages (Offline Hub-lite)
- **Portable Package Format (`.ravaanpack`)**:
  - ZIP-based bundle format with `manifest.json` containing metadata, snippet definitions, application groups, and word lists.
  - Full support for text, dynamic templates, forms, regex (`re:...`), and binary image snippets.
- **SHA-256 Cryptographic Verification & Tamper Protection**:
  - SHA-256 digests computed for every snippet replacement and image asset upon export.
  - Packages with mismatched hashes, modified replacements, or tampered image binaries are strictly refused with `PackageIntegrityError`.
  - Directory traversal and ZipSlip guard protecting local directories.
- **Package Preview & Import Dialog (`ravan/ui/package_dialog.py`)**:
  - Graphical preview displaying package name, author, version, description (bilingual FA/EN), and items.
  - Automatic trigger collision detection with existing snippets (flagged and safely skipped by default).
  - "Replace existing snippets on collision" toggle for explicit overwrites.
- **Package Export Dialog (`ravan/ui/package_export_dialog.py`)**:
  - Selectable checklist of snippets and app groups, author metadata, and description fields.
- **CLI Pack Subcommand**:
  - `python -m ravan.cli pack export <path> [--title <title>] [--author <author>]`
  - `python -m ravan.cli pack import <path> [--replace]`
- **Official Example Bundle & Documentation**:
  - Added `examples/persian-dates.ravaanpack` featuring Jalali calendar and date shortcuts.
  - Comprehensive specification and user guide in `docs/PACKAGES.md` (EN + فارسی).

### Added - Round 5 Phase 3: Snippets 3.0 Image Snippets & Per-App Groups
- **Image Snippets (\image:C:\\path\\to\\image.png\ or \is_image=True\)**:
  - Automatically loads PNG, JPEG, BMP, GIF, or WebP images and places them on the Windows clipboard (\CF_DIB\).
  - Automatically triggers target application paste (\Ctrl+V\).
  - Save-time file existence and Pillow image format verification (\
alidate_image_path\).
  - Expand-time missing image guard: shows friendly tray notification without text corruption or silent crashes.
- **Per-App Snippet Groups (avan/core/snippet_groups.py\)**:
  - Group model with name, enabled toggle, and list of executable/window-class matchers (\is_app_excluded\ matcher reuse).
  - Snippets can be assigned to 0..N groups; snippets with groups only expand when active application matches an enabled group.
  - Global snippets (0 assigned groups) remain active across all allowed applications.
  - Supports executable names (\chrome.exe\), extension-less names (\chrome\), and window classes (\class:ConsoleWindowClass\, \class:Notepad\).
- **Snippet Groups Manager (avan/ui/snippet_groups_ui.py\)**:
  - Embedded list editor in Settings -> Snippets tab with Add, Edit Matchers, Toggle Active, and Delete Group capabilities.
- **Snippet Editor Upgrades**:
  - Snippet Type selector: Text vs Image.
  - Image file picker dialog (\pick_image_file\) with auto-completion.
  - Per-app group assignment checkboxes with dynamic status hints.
  - Visual badges in snippet list (\[Img]\, \[Regex]\, and assigned group tags).


### Added - Round 5 Phase 2: Snippets 3.0 Interactive Forms
- **Snippet Forms Engine (`ravan/core/snippet_forms.py`)**:
  - Full support for interactive snippet placeholders (`{{field}}`, `{{field=default}}`, `{{field:choice:A|B}}`, `{{field:date}}`).
  - Multi-line textarea support with `{{field:multiline}}`.
  - Opt-in per-field value memory (`{{field:remember}}`), caching the last entered value per snippet across sessions.
  - Nested dynamic macro defaults (`{{url={{clipboard}}}}`, `{{date={{shamsi}}}}`).
  - Balanced brace parser supporting nested template expressions.
  - Headless `FormController` enabling 100% testable, decoupled form validation and rendering.
- **Themed Popup UI (`ravan/ui/form_dialog.py`)**:
  - RTL-correct Persian rendering and theme palette integration.
  - Tab / Shift+Tab field navigation; Enter confirms single-line inputs; Ctrl+Enter confirms multi-line textareas; Esc cancels without text deletion or insertion.
  - Automatic foreground window tracking and focus restoration (`SetForegroundWindow`), ensuring the active application never permanently loses focus.
  - Required field validation with red outline visual highlighting.

### Added - Round 5 Phase 1: Snippets 3.0 Regex Triggers
- **Regex Triggers (`re:`)**:
  - Full support for regular expression triggers with capture group expansions `$1`..`$9` (and `\1`..`\9`, `${1}`).
  - Double-dollar `$$` escaping to output literal `$` symbols in replacement templates.
  - Dedicated module `ravan/core/snippet_regex.py` for pattern extraction, compilation, and evaluation.
- **Safety & Catastrophic Backtracking Guard**:
  - Implemented `validate_regex_trigger()` with rejection of patterns that match empty strings (preventing unwanted triggers on empty typing states).
  - Built-in ReDoS / catastrophic backtracking test battery rejecting patterns exceeding a 1.0 ms budget.
  - Safe execution engine with length bounding and timeout protection (`safe_regex_match`).
- **Priority Chain Ordering**:
  - Regex triggers evaluate strictly *after* auto-fix (`sghl` -> `سلام`) and transliteration (`ketab` -> `کتاب`), preventing loose regexes from intercepting wrong-layout keystrokes.
  - Full backward compatibility with exact snippet triggers (`find_matching_snippet(..., include_regex=False)`).
- **Snippet Editor Upgrades**:
  - Added visual `[Regex]` badge for regex triggers in the Snippets table view.
  - Added interactive Live Trigger Test box with real-time feedback (matched replacement preview, syntax errors, or no-match indicator).
  - Validation at save time with user-facing alerts.

## [1.0.0] - 2026-10-21 - Initial Stable Release

### Summary
The initial production release of **Ravaan (????)** ? the intelligent, privacy-first bilingual Persian/English typing assistant for Windows.

### Bug Fixes
- **Shift+Enter Soft Newline Pass-through**:
  - Fixed an issue where pressing `Shift+Enter` while the prediction overlay was visible swallowed the keystroke and replaced the typed word with a candidate instead of passing the line break through to the active application (Word, Telegram, Slack, browsers).
  - Added dedicated unit tests in `tests/test_suggestions_v2.py` verifying `Shift+Enter` passes through cleanly to the OS while dismissing the suggestion popup and appending a newline to the typing journal.

### Phase 10: Final Polish, Release Automation & Version Harmonization
- Release Build Pipeline (`scripts/build_release.py`):
  - Automated workflow bundling `Ravaan.exe` via PyInstaller (`ravan.spec`), creating portable ZIP archives with multilingual documentation, and computing GNU `SHA256SUMS.txt`.
  - Optional automated Inno Setup compilation via `ISCC.exe`.
- Version Harmonization:
  - Standardized version string `1.0.0` across all codebase components: `ravan/__init__.py`, `pyproject.toml`, `installer/setup.iss`, `packaging/winget/`, `packaging/scoop/`, and `packaging/chocolatey/`.
- Release Readiness Test Suite (`tests/test_release_readiness.py`):
  - 8 automated tests ensuring version consistency across all distribution manifests, PyInstaller spec compliance, binary lexicon integrity (162k words), and release packaging.
- Quality Gates:
  - Total test suite expanded to 458 automated tests passing at 100% with 0 linter errors.

## [Unreleased] - Phase 9

### Added
- Interactive Demos & Scenarios Showcase (`docs/DEMO.md`):
  - Created 6 visual ASCII-art typing walkthroughs demonstrating wrong layout auto-fix (sghl -> سلام), Persian typography & ZWNJ (کتاب ها -> کتاب‌ها), text snippets, Finglish candidate popup, inline calculator, and memory-only privacy architecture.
- Modern Bilingual Documentation Overhaul (`README.md`, `README.fa.md`):
  - Modernized `README.md` with CI badges, release links, package manager installation instructions (Winget, Scoop, Chocolatey), keyboard shortcuts matrix, and architecture diagrams.
  - Authored dedicated Persian documentation `README.fa.md` with standard Persian typography, ZWNJ, and comprehensive setup guides.
- Community & Contribution Guidelines (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`):
  - Created contributor guide outlining local setup, test commands, conventional commits, and dictionary contribution workflows.
  - Added Contributor Covenant Code of Conduct v2.1.
- GitHub Issue & Pull Request Templates (`.github/`):
  - Form-based YAML templates for bug reports, feature requests, and Persian dictionary / ZWNJ suggestions.
  - Configured `config.yml` with links to Security FAQ and Discussions.
  - Added structured Pull Request template (`pull_request_template.md`) enforcing zero-telemetry and bilingual parity checklists.
- Documentation & Localization Parity Test Suite (`tests/test_docs_and_community.py`):
  - 14 automated tests verifying 100% key and placeholder parity across all 298 strings in `en.json` and `fa.json`, validating internal relative markdown links, and verifying issue template schemas.

## [Unreleased] - Phase 8

### Added
- Inno Setup Pascal Script & Clean Uninstall Choice (`installer/setup.iss`):
  - Added bilingual prompt during uninstallation asking if the user wishes to delete their `%APPDATA%\Ravaan` personal data, custom snippets, and learned vocabulary.
  - Safe default (`MB_DEFBUTTON2` / No) ensures data is preserved unless explicitly confirmed.
  - Upgrade-in-place safety: upgrades overwrite binary files in `{app}` without touching user data.
- Checksums & Package Pipeline Enhancements (`scripts/generate_hashes.py`, `.github/workflows/release.yml`):
  - Added `--write-sums` generating standard GNU coreutils compatible `SHA256SUMS.txt`.
  - Added conditional SignPath Foundation code signing step in CI workflow.
  - Updated release workflow to include standard checksums and multilingual README files in portable ZIP.
- Windows Package Manager Manifests (`packaging/`):
  - Winget v1.6.0 multi-file manifests: `MohsenNiksirat.Ravaan.yaml`, `MohsenNiksirat.Ravaan.installer.yaml`, `MohsenNiksirat.Ravaan.locale.en-US.yaml`, and `MohsenNiksirat.Ravaan.locale.fa-IR.yaml`. Configured with silent switch `/VERYSILENT /SUPPRESSMSGBOXES /NORESTART` and user-scope installer.
  - Scoop manifest (`packaging/scoop/ravaan.json`) targeting 64-bit portable release with `persist: "data"`, shortcut, and GitHub autoupdate.
  - Chocolatey package (`packaging/chocolatey/ravaan/`) including `ravaan.nuspec` (schema 2015/06), `chocolateyinstall.ps1`, and `chocolateyuninstall.ps1` with `/ALLUSERS=0` user-scope install.
- Automated Packaging Test Suite (`tests/test_installer_and_packaging.py`):
  - 18 automated tests verifying Inno Setup configuration, checksum script outputs (GNU format & Markdown table), Winget YAML schema fields, Scoop JSON persistence and paths, and Chocolatey XML metadata.
- Security & Trust Documentation (`docs/SECURITY_FAQ.md`, `docs/SMARTSCREEN.md`):
  - Created bilingual Security, Privacy & Transparency FAQ explaining why low-level keyboard hooks (`SetWindowsHookExW`) are required, offering ironclad guarantees of zero keystroke logging, zero telemetry, local-only storage, and guidelines for auditing via Process Monitor and Resource Monitor.
  - Created bilingual Windows Defender SmartScreen bypass guide with step-by-step instructions (More info -> Run anyway), SHA-256 hash verification instructions via PowerShell, and SignPath Foundation code-signing roadmap.
- Expanded Automated Packaging Test Suite (`tests/test_installer_and_packaging.py`):
  - 20 automated tests validating installer configurations, package manager manifests, checksum generator, and security documentation completeness.

## [Unreleased] - Phase 7

### Added
- High-Accuracy Transliteration & Phonetic Engine (`ravan/core/translit.py`):
  - Retained fast exact dictionary lookups for ~10,000 common Finglish words.
  - Added morphological affix decomposition for Persian verb prefixes (`mi-`, `nemi-`, `bi-`, `be-`, `ba-`, `na-`) and suffixes (`-ha`, `-haye`, `-am`, `-et`, `-esh`, `-emoon`, `-etoon`, `-eshoon`, `-tar`, `-tarin`, `-an`, `-yan`, `-i`, `-ei`, `-ee`).
  - Added rule-based phonetic transducer (`_phonetic_transduce`) supporting Persian digraphs (`kh`, `sh`, `ch`, `zh`, `gh`, `ck`, `ph`, `th`, `dh`, `aa`, `ee`, `oo`) and position-aware letter mapping.
  - Integrated 162k+ Persian lexicon (`Dictionary.persian()`) to validate and rank candidate outputs by true corpus frequency, prioritizing canonical ZWNJ typography.
  - Implemented token safety screening (`is_safe_finglish_token`): strictly protects URLs, emails, file paths, code identifiers, numbers, hashtags, and @mentions from transliteration.
- Transliteration Benchmark Suite (`tests/test_translit_benchmark.py`):
  - Comprehensive automated benchmark covering conversational expressions, inflected verbs, compound words, comparative adjectives, colloquial slang, and token screening.
  - Achieved **94.95% Top-1** and **100.00% Top-3** accuracy across the benchmark suite (exceeding 90% gate).
  - Maintained 100.00% accuracy on the 212-word corpus in `tests/test_translit.py`.
- Safe Interactive Candidate Selection & Instant Undo (`ravan/ui/app_autofix.py`, `ravan/ui/app_dialogs.py`):
  - Resolved candidate replacement bug: choosing alternative candidates (2..5) from the overlay popup dynamically replaces the previously inserted candidate without text corruption or character offset mismatch.
  - Added instant undo support: pressing Backspace immediately (< 4.0s) or triggering global undo (`Ctrl+Shift+Z`) reverts the transliterated word back to the original Finglish token.
  - Thread-safe UI toast notification: queued toast messages from background threads to `_ui_queue` on the main Tkinter thread, eliminating concurrency warnings.
- Settings & Tray Integration with "Experimental" Labels (`ravan/ui/settings_builder.py`, `ravan/ui/settings_save.py`, `ravan/ui/settings_reset.py`, `ravan/ui/tray.py`):
  - Added clearly labeled `(Experimental) / (آزمایشی)` toggle and hotkey configuration in Settings and System Tray.
  - Maintained safe opt-in default (`translit_enabled = False`) across resets and new installations.
  - Full bilingual parity across `en.json` and `fa.json` for tray labels, tooltips, examples, and undo toasts.
  - Automated tests covering candidate replacement safety, instant undo, and settings persistence in `tests/test_translit_ui.py`.

## [Unreleased] - Phase 6

### Added
- Enhanced 3-step First-Run Onboarding Wizard (`FirstRunWizard` in `ravan/ui/wizard.py`):
  - Presets selection: Simple (minimalist, smart ZWNJ only), Standard (recommended balance of predictions and auto-fix), and Power User (full feature set with next-word, clipboard history, calc, macros).
  - Primary conversion hotkey selector with dropdown choices (`Pause`, `Alt+L`, `Ctrl+Shift+L`, `F12`, `Alt+Shift`).
  - 30-second live interactive typing demo sandbox: real-time simulation of layout conversion (`sghl ` → `سلام `), smart ZWNJ (`می ` → `می‌`), and live suggestion pills.
  - Full keyboard accessibility and bilingual localization in `fa.json` and `en.json`.
  - Comprehensive unit tests in `tests/test_wizard_v2.py`.
- Settings Window Simplification, ToolTips, and Search (`ravan/ui/tooltip.py`, `ravan/ui/settings.py`, `ravan/ui/settings_builder.py`, `ravan/ui/settings_autofix.py`):
  - Reusable lightweight hover tooltip component (`ToolTip`) with graceful fading and bounds checking.
  - One-click clear button (`✕`) for fast search resetting in Settings window.
  - Inline "what does this do?" examples (`↳ Example: ...`) under major feature toggles (calculator, clipboard history, smart ZWNJ, punctuation spacing, auto-fix layout).
  - Bilingual tooltips and examples in `fa.json` and `en.json`.
  - Comprehensive automated tests in `tests/test_settings_search.py`.
- Tray "Quick Tips & Shortcuts" Window (`QuickTipsWindow` in `ravan/ui/quick_tips.py`):
  - In-app searchable cheat sheet and help guide categorized by Essential Shortcuts, Smart Everyday Features, and Privacy & Trust.
  - Interactive search bar with instant clear button to find tips quickly.
  - Full keyboard accessibility with `<Escape>` closing and Tab navigation.
  - Complete bilingual localization and RTL support in `en.json` and `fa.json`.
- Non-Annoying Educational Feature Hints (`HintManager` in `ravan/ui/hint_manager.py`):
  - Strict guarantee: max one hint per feature ever, persisted across restarts in `Config.shown_hints`.
  - Non-intrusive, dismissible forever with a dedicated setting toggle (`enable_feature_hints`).
- Dedicated Pause / Resume Hotkey & Tray Integration (`pause_hotkey` in `ravan/core/config.py`, `ravan/ui/key_handler.py`, `ravan/ui/tray.py`):
  - Configurable global hotkey (`Ctrl+Alt+Pause` by default) to pause/resume Ravaan assistance from anywhere.
  - Works consistently both when active and when paused.
  - One-click pause toggle in the system tray menu.
  - Automated tests in `tests/test_quick_tips_and_hints.py`.
- Accessibility, High-Contrast & Typography Verification (`tests/test_accessibility.py`):
  - Verified WCAG 2.1 AA compliant contrast ratios ($\ge$ 4.5:1 for normal text, $\ge$ 15.0:1 for high-contrast mode) across dark, light, and high-contrast palettes.
  - Full keyboard navigation across all interactive dialogs (`<Escape>` to dismiss, Tab order, Enter to trigger primary actions).
  - RTL font stack prioritization (`Vazirmatn` with fallbacks) and LTR stack (`Segoe UI`).
  - No color-only signals: confidence meters use 4-step Unicode block indicators (` `, `▂`, `▅`, `█`) and status indicators feature distinct text/icons.



## [Unreleased] - Phase 5

### Added
- Resilient low-level keyboard hook (`WH_KEYBOARD_LL`) architecture in `ravan/platform/hook.py`:
  - Thread liveness checking (`is_alive()`) and auto-recovery health checking (`check_health()`).
  - Thread-safe restart and reinstallation (`reinstall()`) with mutex guarding.
  - Non-blocking event emission (`_emit()`): drops oldest event on queue overflow to guarantee the Windows hook thread never blocks or introduces keyboard lag.
- Watchdog background monitoring in `ravan/ui/app_polling.py` (`_poll_hook_health()`):
  - Monotonic clock-jump detection (> 4.0s) to instantly recover state and re-verify hook liveness after system sleep/resume or lock-screen transitions.
  - Periodic 3.0s health checks ensuring automatic hook reinstallation if Windows silently unhooks `WH_KEYBOARD_LL`.
- Unit tests for hook lifecycle, non-blocking queue overflow, and sleep clock-jump recovery in `tests/test_hook_resilience.py`.
- Global Crash Handler & Friendly Bilingual Crash Dialog in `ravan/ui/crash_dialog.py` and `ravan/ui/log_setup.py`:
  - Sanitized technical diagnostic report generation (`build_diagnostic_report`) containing OS platform, architecture, Python version, app version, clean exception stack traces, and recent log entries.
  - Strict privacy guarantee: guarantees that zero keystrokes, typed text, or personal credentials are ever recorded.
  - Standalone modal `CrashDialog` with clear Persian and English explanations, reassuring users that their privacy is protected.
  - "Copy Diagnostic Report" button with one-click clipboard copying and visual feedback.
  - "Open Logs Folder", "Restart Ravaan", and "Close" controls.
  - Localized strings in both `fa.json` and `en.json` with correct RTL layout.
  - Automated tests in `tests/test_crash_handler.py`.
- Automated CI Performance Gate and budget verification in `tests/test_perf_gate.py`:
  - Enforced strict latency and memory budgets across all critical typing paths.
  - Cold dictionary load budget (< 25 ms, actual < 4 ms).
  - Idle RAM budget (< 45 MB RSS, actual ~19.0 MB).
  - Hook callback latency budget (mean < 400 us, p95 < 1000 us).
  - Rapid typing burst throughput (1,000 keystrokes at 150+ WPM without backlog, < 500 us per event).
  - Prediction query latency budget (mean < 5.0 ms, p95 < 15.0 ms).
  - Auto-fix wrong-layout detection budget (mean < 2.5 ms, p95 < 8.0 ms).
- Performance optimizations:
  - Added LRU query completion cache in `Dictionary` (`ravan/core/dict.py`), dropping prediction query latency from 8.27 ms down to 1.10 ms.
  - Optimized `is_safe_autocorrect_token` in `ravan/core/predictor.py` using set disjoint checks and native tuple suffixes, accelerating token screening 4x to > 45,000 tokens/sec.
  - Added standard `__len__` method to `Dictionary`.
- Extended Soak & Multi-Application QA Matrix Harness in `ravan/core/soak.py` and `docs/QA-MATRIX.md`:
  - Multi-app continuous typing simulation across 10 Windows applications: Notepad, Word, Excel, Chrome, Edge, Firefox, VS Code, Telegram Desktop, Discord, and Windows Terminal.
  - Zero memory leaks and stable latency throughout rapid window switching and continuous typing workloads.
  - Comprehensive documentation in `docs/QA-MATRIX.md` covering Windows 10 and 11 behavior, Win32 vs WinUI 3 controls, UIPI elevated barriers, password field suppression, and multi-monitor DPI scaling.
  - Added automated tests in `tests/test_qa_windows.py` for terminal/IDE wrong-layout suppression and multi-monitor negative coordinate handling.

## [Unreleased] - Phase 4

### Added
- Windows Credential Manager integration in `ravan/core/crypto.py` via native `advapi32.dll` (`CredWriteW`, `CredReadW`, `CredDeleteW`, `CredFree`) with zero external dependencies and safe in-memory fallback for non-Windows platforms.
- Credential targets for sensitive tokens: `Ravaan/GitHubGistToken`, `Ravaan/WebDAVPassword`, and `Ravaan/AIApiKey`.
- Automatic migration in `ravan/core/config.py`: plaintext and legacy DPAPI tokens in `config.json` are transparently migrated into Windows Credential Manager and replaced with sentinel markers (`wincred:<target>`), eliminating plaintext secret storage on disk.
- Direct round-trip and auto-migration unit tests in `tests/test_crypto.py`.
- Windows DPAPI encryption at rest for user learning profile (`user_learning.json`) in `ravan/core/learning.py`, preventing unauthorized inspection of learned typing vocabulary on disk, with transparent legacy plaintext migration.
- `clear_learned_data()` method in `UserLearningEngine` to completely reset learned vocabulary, n-grams, and per-app weights to factory defaults.
- Automated tests for DPAPI encryption at rest, legacy import, clear learned data, and learning disabled toggle in `tests/test_learning.py`.
- In-app Privacy & Data Management controls in Settings:
  - "Adaptive typing learning" toggle (`learning_enabled`) to enable/disable user vocabulary tracking on demand.
  - "Export my data (.json)" button to export learned words and style profiles to a user-selected JSON file.
  - "Clear learned data" button with confirmation prompt to reset learned vocabulary and n-grams.
- Prominent privacy guarantee banner in Cloud Sync settings reassuring users in both Persian and English that typed text, keystrokes, and clipboard data never leave their computer.
- Full localization in both `fa.json` and `en.json` with correct Persian ZWNJ typography and RTL layout.
- Auto-update security and integrity enforcement in `ravan/core/updater.py`:
  - Strict HTTPS-only enforcement: insecure `http://` or non-HTTPS download URLs are rejected immediately with `ValueError`.
  - SHA-256 hash calculation and verification during download; mismatched checksums abort installation and automatically purge the downloaded binary.
  - Windows PE executable binary header validation (`b"MZ"` magic signature check) prior to launching detached setup process.
  - Automated SHA256 extraction from release notes or checksum assets via `extract_sha256_for_installer`.
  - Unit tests covering HTTPS rejection, valid/invalid SHA256 checksums, and PE header checks in `tests/test_installer_and_updater.py`.
- Comprehensive update to `DATA.md` and `SECURITY.md`:
  - Updated data manifests, Windows Credential Manager storage, and DPAPI at rest documentation.
  - Corrected legacy path references to canonical `%APPDATA%\Ravaan`.
  - Added plain-language Persian privacy summary (*«خلاصهٔ حریم خصوصی به زبان ساده — چه چیزی ذخیره می‌شود، چه چیزی نمی‌شود»*).
  - Documented third-party dependency vulnerability audit (0 vulnerabilities in `comtypes`, `Pillow`, `pystray`).

## [Unreleased] - Phase 3

### Added
- Data-driven Persian ZWNJ rules file `ravan/data/zwnj_rules.json` specifying verbal prefixes (`می`, `نمی`, `بی`), plural/comparative suffixes (`ها`, `های`, `تر`, `ترین`, etc.), personal/possessive endings (`ام`, `ای`, `ایم`, `اید`, `اند`, `مان`, `تان`, `شان`), compound words (`گفت‌وگو`, `سیستم‌عامل`, `پیش‌فرض`), and exception lists (`مینا`, `بیمار`, `شاهنامه`, `روزنامه`).
- Context-aware Persian punctuation engine (`normalize_persian_punctuation` in `ravan/core/normalizer.py`):
  - Persian punctuation conversion (`?` $\to$ `؟`, `,` $\to$ `،`, `;` $\to$ `؛`) strictly in Persian context while protecting numbers, HTML entities, and English text.
  - Smart quotes conversion: straight and curly quotes (`"..."` / `“...”`) $\to$ Persian guillemets (`«...»`) when containing Persian text.
  - Typographic ellipsis conversion: `...` $\to$ `…` (horizontal ellipsis U+2026).
  - Typographic bracket/quote spacing: space outside, zero space inside (`( متن )` $\to$ `(متن)`, `« سخن »` $\to$ `«سخن»`).
  - Spacing normalization around punctuation: zero space before, exactly one space after, preserving times (`10:30`), decimals (`3.14`), URLs, and emails.
- Contextual digit formatting engine (`normalize_contextual_digits`):
  - Intelligent `"auto"` mode formatting digits inside Persian prose as Persian digits (`۰-۹`) while preserving Latin digits in URLs, emails, file paths, IP addresses, versions, and code tokens.
  - Added `digit_mode` setting to `Config` (`"auto"` | `"fa"` | `"en"` | `"keep"`).
- "Clean Pasted Text" / "پاک‌سازی متن کلیپ‌بورد" feature (`clean_pasted_text`):
  - Normalizes clipboard text with Arabic character unification, ZWNJ, punctuation, smart quotes, and contextual digits.
  - Automatically preserves markdown code blocks (```` ```...``` ````) and inline code (`` `...` ``) completely untouched.
  - Accessible via tray menu and default hotkey `Ctrl+Shift+F12` with toast feedback and localized strings (`fa.json`, `en.json`).
- Golden-file test suite (`tests/data/typography_golden_cases.json` and `tests/test_normalizer.py::test_typography_golden_cases`) enforcing 100% fidelity on complex mixed Persian/English, code, and punctuation fixtures.

## [Unreleased] - Phase 2

### Added
- Conservative, statistical confidence scoring (`score_confidence`) in `AutoFixEngine.detect` utilizing dictionary presence, frequency rank tiers, consonant/vowel clusters, and length heuristics.
- Mid-word wrong-layout conversion (`_maybe_autofix_mid_word` and `mid_word=True` in `AutoFixEngine`) with prefix completion guarding (`active_dict.completions()`) ensuring active typing is never interrupted if valid words can be completed in the active layout.
- Default suppression for code editors and terminals (`DEFAULT_CODE_AND_TERMINAL_APPS` covering VS Code, Cursor, PyCharm, IntelliJ, Sublime Text, Windows Terminal, PowerShell, CMD, Bash, Git Bash, Mintty, ConEmu, WezTerm, Alacritty, Kitty).
- Learning from user undos: auto-fix pairs reverted twice (`count >= 2`) via Backspace or `Ctrl+Shift+Z` are permanently added to the user's blacklist (`autofix_blacklist`) and saved to `%APPDATA%\Ravaan\config.json`.
- Automated Phase 2 benchmark script `scripts/check_layout_autodetect.py` and automated quality gate `tests/test_layout_autodetect.py` enforcing False Positive Rate < 0.1%, Precision >= 98%, and Recall >= 90%.

### Changed
- Refined instant undo from Backspace (`_undo_last_correction_from_backspace`) and global undo hotkey (`_undo_last_correction`) to properly restore original text without leaving dangling delimiters or duplicate deletions.
- Isolated test configurations across autofix unit tests to prevent cross-test state leakage to user AppData.

## [Unreleased] - Phase 1

### Added
- Large, license-checked Persian dictionary (162,937 words with frequency weights) and English dictionary (46,827 words with frequency weights) sourced from Hermit Dave FrequencyWords (MIT License) and merged with Ravaan's curated Persian lexicon.
- High-performance binary dictionary compiler `scripts/compile_dictionary.py` and `compile_dict_binary` generating `RVN2` format with dual-offset index tables (alphabetical and rank-ordered).
- Memory-mapped zero-heap dictionary sequence (`_MmapEntriesSequence`) in `ravan/core/dict.py` achieving < 4 ms load time and reducing idle RAM from 30.4 MB to 18.5 MB.
- Created `THIRD_PARTY_LICENSES.md` and added Section 7 to `DATA.md` documenting lexicon licenses and binary index architecture.
- Autocorrect safe token screening (`is_safe_autocorrect_token`) filtering digits, URLs, emails, @mentions, hashtags, file paths, code identifiers, camelCase, snake_case, and extensive programming keywords (`_CODE_KEYWORDS`).
- Persian ZWNJ morphological decomposition in `Dictionary.contains` and `Dictionary.get` handling verbal prefixes (`می‌`, `نمی‌`), suffixes (`‌ها`, `‌های`, `‌ترین`, `‌ام`, `‌اش`, etc.), and compound words (`دوزبانه`, `متن‌باز`, `سیستم‌عامل`).
- Realistic false-positive test corpus `tests/data/false_positive_corpus.json` covering formal Persian, colloquial Persian, mixed Persian/English, and code syntax.
- Automated false-positive benchmark `scripts/check_false_positives.py` and CI quality gate `tests/test_false_positives.py` strictly enforcing False Positive Rate < 0.1% (achieved 0.000% error rate).
- Automated tests verifying complete password-field and excluded-app suppression across keyboard hook handling, text predictions, autofix, layout switching, and clipboard history (`tests/test_suppression.py`).

### Changed
- Reassigned default layout conversion hotkey to `Pause` (avoiding F12 conflicts with Chrome/Edge DevTools and VS Code). Added `VK_PAUSE` mapping in `ravan/platform/keys.py` and `ravan/platform/winapi.py`.
- Reassigned default quick text statistics hotkey to `Ctrl+Alt+S` (avoiding Alt+S conflicts in office and graphics applications).
- Added duplicate hotkey detection in Settings to prevent configuration conflicts.
- Updated English and Persian localizations (`en.json`, `fa.json`) and onboarding hints to reflect new default hotkeys.
- Enforced safe autocorrect invariants: 3-letter tokens cannot expand via edit distance; autocorrect never strips ZWNJ from user-typed text; ambiguous corrections require confidence margin.
- Enhanced excluded application matching in `Config.is_excluded` to support extension-agnostic process matching (e.g. `keepass` matching `keepass.exe`).

## [Unreleased] - Phase 0

### Added
- Added baseline performance benchmark script `scripts/benchmark_baseline.py` measuring cold start latency, in-process initialization, idle RAM, hook callback latency, and prediction throughput.

### Changed
- Standardized canonical user configuration directory to `%APPDATA%\Ravaan`.
- Added automatic, non-destructive migration engine `migrate_legacy_appdata()` migrating legacy `%APPDATA%\Ravan` artifacts.
- Standardized single instance mutex to `Ravaan` while guarding against conflicts with legacy instances.
- Reconfigured CLI/main stdout to UTF-8 on Windows to eliminate `UnicodeEncodeError` in console output.

## [2.0.0] - 2026-10-19

### Added
- **Automatic Wrong-Layout Correction (Target A)**:
  - Real-time automatic correction of words typed in the wrong keyboard layout (e.g. `slhl` → `سلام`, `سشمئشدی` → `salam`).
  - Dual operation modes: `safe` (dictionary-verified) and `aggressive` (frequency-based).
  - Annoyance Guard: automatically disables auto-fix for 2.0s upon manual editing.
  - Per-app auto-fix override modes and mixed Persian/English benchmark gate exceeding 98% precision.
  - Dedicated Settings tab with mode selectors, recent corrections log, and blacklist manager.

- **Unified Undo & Confidence UX (Target C)**:
  - Instant one-key undo via global hotkey (`Ctrl+Shift+Pause` / `Ctrl+Shift+Z`) restoring original text and keyboard layout.
  - Floating transient toast notification (`ToastPopup`) displaying previous and restored words with theme styling.
  - Automatic permanent blacklisting when any word correction pair is undone 3 consecutive times.

- **Auto Layout Switch on Detection (Target B)**:
  - System-level Windows keyboard layout switching via `WM_INPUTLANGCHANGEREQUEST` and `ActivateKeyboardLayout`.
  - 3 operational modes: `fix_only`, `switch_only`, and `fix_and_switch`.
  - Complete suppression inside password fields, excluded applications, and active IME composition.

- **Transliteration Mode: Finglish -> Persian (Target D)**:
  - Phonetic transliteration engine converting Latin Finglish into proper Persian script (e.g. `chetori` → `چطوری`).
  - Pre-seeded 9,799-word bilingual mapping dictionary with fuzzy phonetic fallback.
  - Personal frequency learning (`record_pick`) remembering user candidate choices across sessions.
  - System tray toggle with checkmark and dynamic `FA-TL` language indicator badge.
  - CLI bulk transliteration tool (`python -m ravan.cli translit`).

- **Live Suggestions Upgrade (Target E)**:
  - Option to accept inline word predictions with Arrow keys (Right Arrow, or Left Arrow in RTL text).
  - Dimmed sentence and bigram continuation rows with direct `Shift+Enter` acceptance.
  - Continuous typing hardening: auto-suppression in password fields, numbers-only controls, and IME composition.
  - Sub-millisecond p95 latency (<0.3ms) and multi-monitor boundary work-area clamping.

- **Snippets 3.0: Forms, Images, Per-App, Regex (Target F)**:
  - Regex snippet triggers (`re:...`) with capture group substitutions (`$1`, `$2`) and 5ms ReDoS timeout guard.
  - Interactive Form Snippets: modal mini-dialog (`QuickFormDialog`) for dynamic variables (`{{name}}`, `{{choice:A|B}}`, `{{date}}`).
  - Direct image snippet pasting (PNG/JPEG) onto target applications via Windows clipboard (CF_DIB).
  - Per-application snippet execution filtering (`app_filter`).
  - Single-file portable `.ravaanpack` bundle export/import CLI and specification.

- **Quick Accent / Persian Letter Picker (Target G)**:
  - Key-hold trigger (300ms configurable) opening a horizontal variant strip above the caret.
  - Full coverage for Persian/Arabic letter variants (ه/ة/ھ, ی/ي/ئ, ک/ك, ا/آ/أ/إ/ء, و/ؤ, ZWNJ on Space, ۰-۹/٠-٩).
  - 1–9 number key selection, arrow key navigation, and automatic suppression in fullscreen games and videos.

- **AI Text Assistant (Target H)**:
  - Global `Ctrl+Shift+G` hotkey opening an elegant floating AI Assistant on selected text.
  - Support for offline local Ollama (`http://localhost:11434`) and custom OpenAI-compatible endpoints.
  - Quick action transformations: Rewrite & Polish, Fix Grammar & ZWNJ, Translate FA↔EN, Summarize, and Freeform Prompt.
  - Windows DPAPI credential protection for API keys with zero user text logging (zero-log privacy policy).

- **Voice Dictation: Push-to-Talk (Target I)**:
  - Local offline speech-to-text dictation via `Ctrl+Alt+V` with ASR feasibility probing (`faster-whisper`, `whisper`, `vosk`).
  - In-memory audio buffer with zero disk leaks: audio bytes are wiped immediately upon transcription.
  - Automated Persian text normalization and ZWNJ formatting applied to recognized speech.

- **Competitive Audit & Release Engineering (Target J)**:
  - Comprehensive competitive parity matrix in `COMPARISON.md` comparing Ravaan v2.0 against Punto Switcher, Caramba, NeuroSwitcher, Espanso, Beeftext, and PowerToys.
  - Full codebase compliance: all Python files strictly under 400 LOC with 100% test pass rate.

## [1.0.0] - 2026-10-19

### Added
- **Release Engineering & Packaging Pipeline**:
  - Multi-artifact CI publishing attaching both portable ZIP (`Ravaan-1.0.0-portable.zip`) and Inno Setup installer (`Ravaan-Setup-1.0.0.exe`).
  - Automated release smoke testing running real Windows binaries (`Ravaan.exe --check-updates --version`) on clean GitHub runners before publishing.
  - Smart pre-release channel filtering in the in-app updater: stable users are never offered `-rc` builds, while pre-release testers receive newer candidates.
  - Bilingual release notes template (`docs/RELEASE_NOTES_TEMPLATE.md`) with automated SHA256 tables, known limitations, and upgrade notes.
  - Combined CLI argument execution support for diagnostic commands (`--check-updates --version`).

- **Security & Privacy Hardening**:
  - Comprehensive `SECURITY.md` threat model documenting local-first processing, zero raw keystroke persistence, and reporting policies.
  - Windows Data Protection API (DPAPI) encryption for Gist tokens and WebDAV passwords in `config.json` via ctypes with automatic plaintext token migration.
  - Clipboard history hardening with password manager exclusion (1Password, Bitwarden, KeePass, etc.), regex token and Shannon entropy filtering, and 7-day auto-expiration.
  - WebDAV unencrypted HTTP security warning on plain `http://` configurations.
  - Sandboxed `ravan://` deep link parser with strict action whitelisting, parameter sanitization, and ReDoS/buffer overflow resilience.
  - Keylogger-risk audit test verifying zero raw keystroke dumps in logs and aggregate-only learning profiles.

- **Real-World Windows QA Matrix (Phase 2)**:
  - Scripted diagnostics selftest (`python -m ravan.cli selftest`): in-app verification of WH_KEYBOARD_LL hook, UIA caret reachability, SendInput injection, clipboard round-trip, audio devices, DPAPI encryption, and dictionaries with a PASS/FAIL summary report.
  - Multi-monitor & mixed-DPI popup clamping: per-monitor work area detection via `MonitorFromPoint` and `GetMonitorInfoW`, eliminating popup placement errors across multi-monitor and RDP sessions.
  - Elevated window degradation: single rate-limited tray alert per elevated session with zero repeated notification spam and complete injection suppression.
  - Custom caret fallback chain: robust handling of terminal canvas containers (VS Code), Excel cells, browser address bars, and Telegram/WhatsApp Desktop with container box filtering and cursor fallback.
  - Pre-seeded exclusion defaults: added 1Password, Bitwarden, KeePass, KeePassXC, Dashlane, LockApp, LogonUI, and CredentialUIBroker to default excluded apps.
  - Memory & latency soak test (`python -m ravan.cli soak`): synthetic typing loop verifying stable RSS (<30 MB peak vs 150 MB ceiling) and zero latency drift across 10,000 keystrokes.

- **UX Final Polish (Phase 3)**:
  - Unified UI theme system (`ravan/ui/theme.py`) providing cohesive design tokens (`Palette`: dark, light, high-contrast), typography stack with Vazirmatn for Persian, and DWM window attributes with rounded corners.
  - Frequency-scaled subtle confidence bar meter per candidate in prediction popup.
  - Refactored text statistics popup (`StatsPopupWindow`) to eliminate style drift and use unified palette and multi-monitor work area clamping.
  - Friendly First-Run Onboarding Wizard (`FirstRunWizard` in `ravan/ui/wizard.py`): single-screen, 20-second modal featuring live UI language switching, 5 essential hotkeys tour card, and full keyboard navigation (Return/Escape).
  - Upgraded system tray: multi-resolution crisp icon set with alpha transparency, Quick Toggles submenu (Prediction, Autocorrect, Auto-ZWNJ, Power Mode) with live checkmarks, and "Pause for 10 min" toggle with auto-resume timer and visual pause badge.
  - Accessibility enhancements: high-contrast theme picker in Settings, complete keyboard navigation (`Ctrl+Tab`, `Ctrl+Shift+Tab`, `Escape`, `Ctrl+Return`), and screen-reader accessible control structures.

- **Data & Migration Completeness (Phase 4)**:
  - Central Data Manifest (`ravan/core/data_manifest.py`) registering all user data files, schemas, privacy classes, and aggregate disk usage summary (`get_storage_summary`).
  - Learning Profile Citable Artifact (`ravan/core/learning.py`) with version 3 schema and statistical metadata headers (`total_words`, `total_bigrams`, `total_trigrams`, `apps_tracked`, `top_words`).
  - Upgraded Config Schema to version 3 with `sync_learning_profile` toggle and backward-compatible migration.
  - Cloud Sync for Learning Profile: optional, opt-in synchronization of aggregated typing profile across machines via both WebDAV and GitHub Gist.
  - Multi-version migration test suite (`tests/test_migration_fixtures.py`) verifying lossless migration from v0.4, v0.5, and v0.7 to v1.0 (schema 3).
  - Data & Privacy Documentation (`DATA.md`) covering file inventory, DPAPI encryption guarantees, zero-telemetry policy, and safe reset procedures.

## [0.7.0] - 2026-10-18

### Added
- **Power-User Features (M22–M24)**:
  - **Inline Math v2**: full percentage arithmetic (`500+10%=` → `550`, `100*20%=` → `20`, `۵۰۰+۱۰٪=` → `۵۵۰`), explicit rounding macros (`10/3=2` → `3.33`), and instant currency formatting (`12000=t` → `12,000 تومان`, `120000=r` → `120,000 ریال`).
  - **Password Input Shield**: Automatic detection and suppression of math evaluation, autocorrect, and word prediction inside password fields across classic Win32 and UI Automation.
  - **Keystroke Macro Recorder (M23)**: Record arbitrary key sequences from System Tray or hotkey, stop with `Esc`, and save with custom snippet trigger (e.g. `//m1`) with optional delay preservation. Includes safety notices for elevated apps.
  - **Power Mode / Focus Typing (M24)**: Instant `Ctrl+Alt+P` toggle that suppresses all floating popups (predictions, language chip, text statistics) with dimmed tray icon and optional duration timer for distraction-free typing.
  - **CLI Backup & Migration**: `python -m ravan.cli export` archives all user configuration, custom vocabulary, and learned models into a single ZIP; `python -m ravan.cli import [--merge]` restores or merges profiles with automatic pre-import safety backups.
- **Installer, Auto-Update & Distribution**:
  - Inno Setup 6 installer (`Ravaan-Setup-0.7.0.exe`) for per-user non-admin installation with Start Menu and startup entries.
  - In-app updater (`ravan/core/updater.py`, `ravan/ui/update_dialog.py`) with changelog summaries, tray balloons, and one-click mutex handoff.
  - Windows deep linking via `ravan://` URL protocol (`ravan://settings`, `ravan://stats`, `ravan://snippet`).
- **Cloud Sync 2.0 & Settings Robustness**:
  - Generic WebDAV backend supporting Nextcloud and ownCloud.
  - Three-way dictionary union and interactive snippet conflict prompt.
  - Background sync polling with 15s burst debounce and offline backoff.
  - Config schema versioning (`schema_version: 2`) and corrupt config auto-recovery.
  - Settings window search box filter and per-tab reset to defaults.
- **Prediction Quality & Learning Engine v2**:
  - Trigram model with backoff smoothing and interpolation (> 80% top-3 accuracy).
  - Next-word multi-word sentence continuations (`[بعدی]`).
  - Learning engine v2 with half-life frequency decay and per-app vocabulary weighting.
  - Multi-word repeated F12 conversion and punctuation protection.
- **Full Bilingual UI Localization (fa / en)**:
  - Native Persian phrasing with correct half-spaces (نیم‌فاصله‌گذاری استاندارد).
  - Mirrored RTL layout for Persian UI with live language switching in Settings.

## [0.5.0] - 2026-10-18

### Added
- **Quick Text Stats (`Alt+S`)**:
  - Floating stats popup when text is selected across any Windows application.
  - Displays word count, character count (with and without whitespace), estimated reading time (~200 wpm), and Persian vs. English character percentage ratio.
  - Clean floating card design with instant `Esc` or click-outside dismissal.
- **Cloud Sync (GitHub Gist)**:
  - Opt-in synchronization for user custom dictionary (`user_words.txt`) and snippets via private GitHub Gists.
  - Automated timestamped local backups (`.bak`) before pulling or pushing remote changes.
  - Dedicated "Sync" tab in Settings UI with manual "Sync Now" button and optional background sync timer.
- **Snippets 2.0 Enhancements**:
  - Support for `|` pipe cursor placeholder in snippet replacement text (in addition to `$0` and `{{cursor}}`).
  - Added `{{clipboard}}` dynamic placeholder to embed system clipboard contents into expanded snippets.
  - Added per-snippet `enabled` toggle switch with JSON import/export preservation.
- **Interactive Window Picker**:
  - Modal dialog with a 3-second visual countdown allowing users to click or switch to any target window.
  - Automatically captures the process executable name or Win32 window class (`class:<name>`) and adds it to the excluded apps list.
- **Elevated Application Detection**:
  - Checks if the active foreground window runs with Administrator privileges while Ravaan runs as standard user.
  - Displays an elevation warning banner in Settings to clarify why keystroke injection may be blocked by Windows UIPI.
- **GitHub Release Update Checker**:
  - Query GitHub Releases API for new version tags.
  - Added `--version` and `--check-updates` flags to CLI.
  - Added "Check for updates…" option to the system tray context menu.
- **Modern Tabbed Settings UI**:
  - Redesigned into structured tabs: General, Hotkeys, Excluded Apps, Sync, and About.
  - Interactive "Record" buttons for customizing global hotkeys.

### Changed
- **Sub-500ms Startup Profiling**:
  - Prediction corpus files and user learning engine are lazy-loaded on the first keystroke rather than blocking UI startup.
  - Added startup phase timing metrics.
- **Low-Level Hook Latency Monitoring**:
  - Keyboard hook measures event dispatch latency and logs warnings if processing exceeds 5 ms.
- **Caret Detection Optimization**:
  - COM UIA instance cached across calls; caret bounding boxes cached with 30ms TTL.
  - Unresponsive or failing process IDs enter a 3-second cooldown to avoid repeated COM lag.
- **Logging Improvements**:
  - Increased log rotation threshold to 5 MB (with 3 backup files).
  - Added crash handler hook with unhandled exception dialog and direct "Open Logs Folder" action.
- **Strict Code Quality & Modular Architecture**:
  - Enforced strict < 400 LOC boundary across all project modules.
  - Separated concerns into companion modules (`settings_builder.py`, `settings_sync.py`, `stats_popup.py`, `window_picker.py`, `log_setup.py`, `focus.py`).

### Fixed
- Fixed Win32 hook mock compatibility in headless test runs.
- Fixed layout switch tracking during rapid consecutive keystrokes.
- Resolved all Ruff linting errors and formatting inconsistencies.
- Maintained 100% green test suite across 172 unit and integration tests.
