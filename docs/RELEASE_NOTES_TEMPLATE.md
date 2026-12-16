# Ravaan (روان) v{{VERSION}}

---

## English

### Highlights

- Press Ctrl+K in the offline editor to search the radial command menu. Tab or scroll to change pages, use 1–8 to preview, and chain actions with Use result as input.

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

- در ویراستار با Ctrl+K منوی شعاعی را باز کنید. با Tab یا چرخ ماوس صفحه را عوض کنید و با کلیدهای ۱ تا ۸ فرمان را انتخاب کنید. برای اجرای چند تبدیل از «ادامه با نتیجه» استفاده کنید.

برای نصب از فایل `Ravaan-Setup-{{VERSION}}.exe` و برای اجرای قابل‌حمل از `Ravaan-Portable-{{VERSION}}.zip` استفاده کنید.
