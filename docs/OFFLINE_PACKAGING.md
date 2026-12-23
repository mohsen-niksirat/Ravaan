# بسته‌بندی و توزیع آفلاین روان (Offline Packaging)

## وضعیت بسته‌ها

| بسته | نام فایل | محتوا | نصب کاملاً آفلاین |
|---|---|---|---|
| ویندوز پرتابل | `Ravaan-Portable-<ver>.zip` | `Ravaan.exe` (PyInstaller) + `ravan/data` (واژه‌نامه‌ها، فونت، ترجمه‌ها، آیکون) | بله — نیاز به نصب پایتون نیست |
| نصاب ویندوز | `Ravaan-Setup-<ver>.exe` | Inno Setup غیرمدیر (per-user) همراه با داده‌های داخلی | بله — نیاز به نصب پایتون نیست |
| لینوکس CLI/توسعه | `Ravaan-CLI-Dev-linux-<ver>.tar.gz` | فقط wheel و sdist پایتون (`ravan`) | **خیر** — وابستگی‌هایی مثل `Pillow` در آرشیو نیستند |
| macOS CLI/توسعه | `Ravaan-CLI-Dev-macos-<ver>.tar.gz` | فقط wheel و sdist پایتون (`ravan`) | **خیر** — وابستگی‌هایی مثل `Pillow` در آرشیو نیستند |

> آرشیوهای Linux و macOS عمداً `Ravaan-CLI-Dev-*` نام‌گذاری شده‌اند چون هنوز بستهٔ مستقل همراه با وابستگی‌ها (wheelhouse / binary) نیستند و برنامهٔ دسکتاپ هوک‌دار ویندوز روی POSIX اجرا نمی‌شود.

## چک‌سام در برابر امضای ناشر

- فایل `SHA256SUMS.txt` برای همهٔ فایل‌های توزیع (از جمله `.tar.gz`های POSIX) تولید می‌شود.
- **هش SHA-256 فقط صحت بایت‌ها در برابر خرابی یا تغییر ناخواسته را نشان می‌دهد** و به معنی امضای دیجیتال ناشر (Code Signing / Authenticode / SignPath) نیست.

## پیش‌نیازهای سیستم برای CLI/توسعه در POSIX

- Python `>=3.10`
- بستهٔ `Pillow>=10.0.0` (برای نصب آفلاین باید از wheelhouse محلی تأمین شود)
- ابزار کلیپ‌بورد سیستم: `wl-copy`/`wl-paste` (Wayland)، `xclip` (X11)، یا `pbcopy`/`pbpaste` (macOS)

## دستور نصب محلی (با ایندکس یا wheelhouse)

```bash
tar -xzf Ravaan-CLI-Dev-linux-<ver>.tar.gz -C /tmp/ravaan-pkg
pip install --no-index --find-links=/path/to/wheelhouse --find-links=/tmp/ravaan-pkg ravan
```

## موارد تأییدنشده

- ساخت واقعی و تست نصب `--no-index` در یک VM تمیز Linux/macOS با wheelhouse کامل هنوز انجام نشده است.
