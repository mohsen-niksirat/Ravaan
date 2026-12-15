# Ravaan (روان) v{{VERSION}}

---

## English

### Highlights

- Navigate the redesigned settings panel with a persistent sidebar and Ctrl+F search.
- Try Lagoon and Folio in Settings → Prediction. Both offer vertical and horizontal layouts with live previews.
- Scroll over the popup to change the selection. Only the two affected rows refresh. Wheel navigation was inspired by [TinyFix](https://github.com/Aryan-mor/tinyfix-hotkey).
- Unit conversions now ignore numeric overflow.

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

- پنل تنظیمات با نوار کناری جدید و جست‌وجو با Ctrl+F بازطراحی شد.
- در بخش پیش‌بینی، سبک‌های Lagoon و Folio را با چیدمان عمودی یا افقی امتحان کنید.
- با چرخ ماوس روی پنجرهٔ پیشنهادها جابه‌جا شوید. فقط دو ردیف تغییر یافته دوباره رسم می‌شوند.
- خطای سرریز عددی مبدل واحد برطرف شد.

برای نصب از فایل `Ravaan-Setup-{{VERSION}}.exe` و برای اجرای قابل‌حمل از `Ravaan-Portable-{{VERSION}}.zip` استفاده کنید.
