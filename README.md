# Ravaan (روان) — Windows Bilingual Typing Assistant

> **Intelligent, privacy-first, bilingual Persian/English typing assistant for Windows with zero telemetry.**  
> دستیار هوشمند، بومی و کاملاً امن تایپ دوزبانهٔ فارسی و انگلیسی در ویندوز.

[![CI Status](https://github.com/mohsen-niksirat/Ravaan/actions/workflows/ci.yml/badge.svg)](https://github.com/mohsen-niksirat/Ravaan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mohsen-niksirat/Ravaan?include_prereleases&label=release&color=blue)](https://github.com/mohsen-niksirat/Ravaan/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078d4.svg)](https://microsoft.com/windows)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://python.org)
[![Zero Telemetry](https://img.shields.io/badge/Telemetry-0%25%20(Local%20Only)-success.svg)](docs/SECURITY_FAQ.md)
[![Winget](https://img.shields.io/badge/Winget-MohsenNiksirat.Ravaan-blue)](packaging/winget/)
[![Persian Docs](https://img.shields.io/badge/%D8%B1%D8%A7%D9%87%D9%86%D9%85%D8%A7%DB%8C%20%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-README.fa.md-green)](README.fa.md)

---

## Highlights

- ⚡ **Wrong Keyboard Layout Auto-Fix:** Automatically converts mistakenly typed text between Persian and English (e.g. `sghl` ↔ `سلام`) as soon as you press space or punctuation, with `Off`, `Safe`, and `Aggressive` modes.
- 💬 **Smart Bilingual Word Prediction & HUD Overlay:** Instant Persian & English suggestions anchored near your typing caret without stealing focus — featuring `1–5` quick-select badges, `Tab`/`Enter` confirm, `Esc` dismiss, and 12 customizable visual styles (including `macOS`, `Fluent 11`, `Lagoon`, `Minimal`, and `Neon HUD`).
- ✍️ **Persian Typography, ZWNJ (نیم‌فاصله) & Offline Grammar Guard:** Automatic normalization of Arabic characters (`ي`/`ك` → `ی`/`ک`), smart zero-width non-joiner placement (`می‌روم`, `کتاب‌ها`), standalone offline Persian editor (`python -m ravan --editor`), offline grammar diagnostics, and domain vocabulary packs.
- 🔤 **Finglish Phonetic Typing (`Ctrl+Alt+T`):** Converts Latin transliteration into canonical Persian (`salam` → `سلام`, `khosh amadid` → `خوش آمدید`) backed by a 162k+ Persian lexicon trie.
- 🖥️ **Emerald-Slate Fluent Studio UI:** Grouped Settings workspace (`Preferences`, `Workflow`, `More`) with instant `Ctrl+F` search, explicit `On`/`Off` pill switches, responsive 2-column **Live Preview**, and pinned shortcut footer.
- ✨ **AI 2.0 Spotlight Command Palette (`Ctrl+Shift+G`):** Streamed rewrite, formal Persian, grammar guard, Pinglish-to-Persian, translate, summarize & Before/After diff via local Ollama or DPAPI-encrypted OpenAI/Gemini/Groq/OpenRouter endpoints.
- 🎙️ **Voice 2.0 Dictation (`Ctrl+Alt+V`):** RAM-only WinMM 16 kHz microphone capture with live floating waveform capsule, offline Whisper model manager (SHA-256 verified) + Persian voice post-processing, or Cloud Whisper API.
- 📦 **Snippets 3.0 & Ravaan Hub:** Text expansion, dynamic placeholders (`{{shamsi}}`), interactive forms, multi-caret cursors, regex triggers, clipboard images, per-app groups, and an offline-indexed `.ravaanpack` Hub browser with SHA-256 integrity checks.
- 🧮 **Inline Math Calculator:** Evaluate expressions directly in any text box by typing `125*8=` → `1000`.
- 🛡️ **Zero Telemetry & Strict Offline Contract:** Ephemeral RAM buffers (max 32 characters), centralized network guard with mid-stream abort when `Strict Offline` is toggled on, and zero keystroke logging to disk.

[Visual Demos & Walkthroughs](docs/DEMO.md) • [Offline Contract](docs/OFFLINE_CONTRACT.md) • [Security & Privacy FAQ](docs/SECURITY_FAQ.md) • [SmartScreen Guide](docs/SMARTSCREEN.md) • [Contributing](CONTRIBUTING.md)

---

## Ravaan in Action (Visual Demos)

### 1. Live Word Prediction While Typing
Real-time Persian word suggestions updating alongside the active text field without taking keyboard focus away from your editor (captured from the `v4.3.0` development build).

<p align="center">
  <img src="docs/assets/demos/word-prediction.gif" alt="Ravaan suggesting Persian words while typing — recorded from development build" width="860" />
</p>

### 2. Customizing Suggestion Appearance & Live Preview
Switch between 12 built-in popup designs and curated color presets inside the `v4.3.0` **Prediction** studio with instant live preview.

<p align="center">
  <img src="docs/assets/demos/suggestion-appearance.gif" alt="Changing suggestion popup style and color presets in live preview" width="860" />
</p>

### 3. Configuring Wrong-Layout Auto-Fix Modes
Cycle between `Off`, `Safe`, and `Aggressive` automatic layout correction modes in `v4.3.0` Settings (*note: the `sghl` → `سلام` callout shown here illustrates the built-in Settings example text, not a live typing capture*).

<p align="center">
  <img src="docs/assets/demos/keyboard-layout-autofix.gif" alt="Switching Auto-Fix from Off to Safe and Aggressive and viewing the built-in example inside Settings" width="860" />
</p>

---

## Installation

### 1. Windows Package Managers

#### Winget (Windows Package Manager)
```powershell
winget install MohsenNiksirat.Ravaan
```

#### Scoop
```powershell
scoop install https://raw.githubusercontent.com/mohsen-niksirat/Ravaan/main/packaging/scoop/ravaan.json
```

#### Chocolatey
```powershell
choco install ravaan
```

---

### 2. Windows Installer (`Ravaan-Setup-4.4.1.exe`)
Download the latest installer from [GitHub Releases](https://github.com/mohsen-niksirat/Ravaan/releases/latest).
- **Per-User Non-Admin Installation:** Installs cleanly without requiring UAC administrator prompts or internet connectivity during first run.
- **Data Preservation:** Keeps `%APPDATA%\Ravaan` intact across upgrades.
- **Clean Uninstall Option:** Prompts during uninstallation if you wish to permanently wipe personal data or keep it for future installs.
- *Note on SmartScreen:* If Windows Defender SmartScreen shows a warning on new releases, see our [SmartScreen Bypass Guide](docs/SMARTSCREEN.md).

---

### 3. Portable Archive (`Ravaan-Portable-4.4.1.zip`)
- Zero-installation standalone package containing `Ravaan.exe` and documentation.
- Extract anywhere and run immediately (great for USB drives and air-gapped environments).

---

### 4. From Source (Developers & Standalone Offline Editor)
```powershell
git clone https://github.com/mohsen-niksirat/Ravaan.git
cd Ravaan
pip install -e .[dev]

# Launch background tray assistant:
python -m ravan

# Or launch the standalone Offline Persian Editor directly (no hooks/network required):
python -m ravan --editor
```

---

## Quick Keyboard Shortcuts

| Shortcut | Action | Description |
| :--- | :--- | :--- |
| `Space` / `Punctuation` | **Auto-Fix** | Auto-corrects wrong keyboard layout or typos on word boundaries |
| `1–5` / `Tab` / `Esc` | **Prediction Popup** | Quick-select suggestion `1–5`, confirm active suggestion (`Tab` or `Enter`), or close (`Esc`) |
| `Backspace` (< 4.0s) | **Instant Undo** | Immediately reverts an auto-fixed or transliterated word |
| `Ctrl+Shift+Z` | **Undo Correction** | Reverts the last autocorrect or layout transformation |
| `Pause` *(customizable)* | **Manual Layout Switch** | Converts selected text or last typed sentence/word (EN ↔ FA) |
| `Shift+Space` | **Manual ZWNJ** | Inserts standard Persian Zero-Width Non-Joiner (نیم‌فاصله) |
| `Alt+V` | **Clipboard Ring** | Opens local clipboard history overlay near the caret |
| `Alt+L` | **Language Indicator** | Displays active keyboard layout chip (`FA` / `EN`) |
| `Ctrl+Alt+S` | **Quick Text Stats** | Displays word count, reading time, and language breakdown |
| `Ctrl+F12` | **Persian Normalizer** | Cleans Arabic `ي`/`ك` and standardizes Persian punctuation |
| `Shift+F12` | **Cycle Case** | Cycles Latin text between `lowercase`, `UPPERCASE`, and `Title Case` |
| `Ctrl+Alt+N` | **Toggle Digits** | Converts digits in selection/word between Persian (`۱۲۳`) and English (`123`) |
| `Ctrl+Alt+T` | **Toggle Finglish** | Enables / disables phonetic Finglish-to-Persian typing |
| `Ctrl+Shift+G` | **AI Command Palette** | Streams rewrite, formal FA, Pinglish, grammar fix & Before/After diff |
| `Ctrl+Alt+V` | **Voice Dictation** | Push-to-talk RAM mic capture with floating waveform pill |

---

## Security, Privacy & Verifiability

Ravaan is engineered with privacy as a foundational principle:
- **No Keystroke Logging:** Buffered characters exist only in volatile RAM (up to 32 characters) to analyze the immediate word and are flushed on word delimiters or window switches.
- **Zero Telemetry & Enforced Offline Guard:** No analytics, tracking pixels, or hidden background requests. Enabling **Strict Offline** blocks all outbound sockets (including localhost AI endpoints) and aborts active streams immediately.
- **Local-Only Storage:** User dictionaries, learned frequencies, and snippets reside strictly in `%APPDATA%\Ravaan`.
- **Credential Protection:** Optional sync/API tokens are encrypted via Windows Data Protection API (DPAPI) and Windows Credential Manager.
- **Independent Auditing:** Read our [Offline Contract](docs/OFFLINE_CONTRACT.md) and [Security & Privacy FAQ](docs/SECURITY_FAQ.md) for step-by-step auditing instructions using Process Monitor, ETW, and Windows Firewall logs.

---

## Architecture Overview

```text
ravan/
  ├── core/       # Prediction trie, layout converter, translit, ZWNJ & Persian grammar, domains, network guard
  ├── data/       # Persian lexicon (162k words), domain packs, Hub index, i18n (en.json, fa.json), bundled Vazirmatn
  ├── platform/   # Win32 LL hooks (SetWindowsHookExW), SendInput injection, UIA caret tracking, DPAPI, POSIX fallback
  └── ui/         # Fluent Studio Settings with live preview, HUD overlays, standalone offline editor, tray, wizard
```

---

## Contributing

We welcome contributions from the community!
- See [CONTRIBUTING.md](CONTRIBUTING.md) for local development setup, coding standards, and running the 780+ automated test suite.
- Report issues or request features using our [GitHub Issue Templates](https://github.com/mohsen-niksirat/Ravaan/issues/new/choose).
- Please adhere to our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## License

Ravaan is licensed under the [MIT License](LICENSE).  
Copyright (c) 2026 Mohsen Niksirat and Ravaan Contributors.
