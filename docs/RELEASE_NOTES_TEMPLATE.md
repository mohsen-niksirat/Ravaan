# Ravaan (روان) v{{VERSION}}

---

## English

### Highlights

- Longer Persian predictions expand to the left, keeping the right edge fixed. English predictions expand to the right.
- The popup adjusts its position when it reaches the edge of the screen.

### Verification & Checksums (SHA256)
{{CHECKSUM_TABLE}}

### Known Limitations
- **Elevated Applications**: Windows User Interface Privilege Isolation (UIPI) strictly forbids standard user applications from sending synthesized keystrokes to elevated (Run as Administrator) processes. If you focus an elevated command prompt, PowerShell, or Task Manager, Ravaan will notify you once and safely pause injection rather than crashing.
- **Caret Tracking (Best-Effort)**: Caret coordinates are queried via Windows UI Automation (UIA) Text Pattern and native `GetGUIThreadInfo`. Applications with custom canvas rendering or non-standard caret implementations (e.g. legacy command prompt, specialized game text boxes) will fall back to mouse pointer position or centered monitor overlay.

### Upgrade Notes
- **Config Migration from 0.x**: Existing configurations (`config.json`), custom words (`user_words.txt`), snippets (`snippets.json`), and learned vocabulary are automatically migrated to current schema version losslessly upon first run.
- **Data Preservation**: Uninstalling previous versions leaves your `%APPDATA%\Ravaan` data directory intact.

### Installation Options
- **Recommended (Installer)**: Download `Ravaan-Setup-{{VERSION}}.exe`. Installs per-user without requiring Administrator UAC privileges, with optional desktop shortcut, auto-startup, and `ravan://` URL protocol handler.
- **Portable**: Download and extract `Ravaan-Portable-{{VERSION}}.zip` anywhere and launch `Ravaan.exe` directly.

---

## فارسی (Persian)

### تغییرات این نسخه

- با پیشنهادهای بلندتر فارسی، لبهٔ راست پنجره ثابت می‌ماند و پنجره به چپ گسترش می‌یابد. در انگلیسی، پنجره به سمت راست باز می‌شود.
- نزدیک لبهٔ نمایشگر، موقعیت پنجره متناسب با فضای موجود تنظیم می‌شود.

برای نصب از فایل `Ravaan-Setup-{{VERSION}}.exe` و برای اجرای قابل‌حمل از `Ravaan-Portable-{{VERSION}}.zip` استفاده کنید.
