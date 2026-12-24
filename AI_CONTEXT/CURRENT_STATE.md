# وضعیت جاری — Ravaan

*(به‌روزرسانی نهایی: نسخه v4.4.2 — 2026-12-24)*

## Git
- شاخه: `main`
- مخزن: https://github.com/mohsen-niksirat/Ravaan
- آخرین ریلیز تگ‌شده: `v4.4.2` (تمرکز کامل انتشار بر بسته‌های ویندوز در GitHub Actions)

## خلاصه تغییرات نسخه‌های 3.1.0 تا 4.4.2
- **v4.4.2:** حذف `WS_CLIPCHILDREN` برای رفع کامل کشیده‌شدن تصویر هنگام اسکرول، مسیریابی مرکزی اسکرول با پشتیبانی تاچ‌پد دقیق، مخفی‌سازی خودکار نوار اسکرول، جلوگیری از تغییر ناخواستهٔ `Combobox`/`Spinbox`، ناوبری `PageUp`/`PageDown`/`Home`/`End` و بازگشت به بالا با کلیک دوباره روی تب فعال.
- **v4.4.1:** ساخت کاملاً استاتیک هر ۱۰ صفحهٔ تنظیمات قبل از نمایش، بروزرسانی درجا بدون تخریب ویجت‌ها در `PredictionSampleView`، فعال‌سازی `WS_CLIPCHILDREN` و `WM_SETREDRAW` برای حذف چشمک‌زدن صفحات، و اختصاصی کردن پایپ‌لاین `release.yml` برای خروجی بدون توقف ویندوز.
- **v4.4.0:** بازطراحی استودیویی پنجرهٔ تنظیمات (`settings_chrome.py`) با دسته‌بندی منوی کناری، سوییچ‌های صریح `On/Off`، پیش‌نمایش زندهٔ دوستونه با استفاده از ویجت‌های واقعی `CandidateRow` و `HintBar`، طرح جدید `Neon HUD`، رفع قفل `-topmost` پنجرهٔ تنظیمات (`_bring_to_front`) و افزودن گیف‌های دمو به `README.md` و `README.fa.md`.
- **v4.3.0:** قرارداد سخت‌گیرانهٔ آفلاین با قطع استریم در لحظه (`_GuardedResponse`)، پرچم `--editor` برای ویرایشگر مستقل آفلاین، تفکیک نوع خروجی ویرایشگر، بررسی دستور زبان فارسی (`grammar_fa.py`)، بسته‌های واژگان دامنه (`domains.py`)، پس‌پردازش صوت (`voice_post.py`) و نشانگر چندگانه (`multicaret.py`).
- **v4.2.0:** افزودن آداپتور پایه کراس‌پلتفرم `ravan/platform/posix.py` برای macOS و Linux، تست‌های parity (`tests/test_platform_posix.py`) و جاب ماتریسی `build-posix` در `.github/workflows/release.yml` با آپلود آرتیفکت‌های `Ravaan-<os>-<ver>.tar.gz`.
- **v4.1.0:** کشف خودکار مدل‌های هوش مصنوعی (`ravan/core/ai_models.py`) و اجرای پیشنهادهای آنلاین در پس‌زمینه (`ravan/ui/online_requests.py`).
- **v4.0.0:** متمرکزسازی درخواست‌های شبکه (`ravan/core/network.py`) و افزودن حالت Strict Offline در تنظیمات و CLI.
- **v3.9.0:** اتصال وزن‌های محلی `whisper.cpp` به دیکته صوتی و تبدیل فایل WAV.
- **v3.8.0:** دستورات دایره‌ای قابل جستجو (`radial commands`) و زنجیره اکشن‌های ویرایشگر.
- **v3.7.0:** تبدیل‌های کلیپ‌بورد و Windows OCR در پس‌زمینه.
- **v3.6.0:** محافظت از نام‌های دو‌زبانه و پیش‌نمایش تبدیل پاراگراف.
- **v3.5.0:** ویرایش و بازبینی محلی فارسی از طریق tray.
- **v3.4.0:** زمینه نشست به‌تفکیک برنامه و تکمیل افعال فارسی.
- **v3.3.0:** بهینه‌سازی امتیازدهی زمینه و کش پیشنهادها.
- **v3.2.x:** بازطراحی تنظیمات، استایل‌های پیش‌بینی `Lagoon` و `Folio` و اصلاح ترازبندی فارسی/انگلیسی.
- **v3.1.0:** مجموعه آفلاین پیشرفته، پیش‌بینی هیبرید Google Input Tools و هات‌کی مستقیم AI Magic.

## خلاصه تغییرات نسخه 3.0.0 (فازهای ۱ تا ۵)
- **فاز ۱ (Fluent 2 UI & Modularization):** پیاده‌سازی کیت ویجت‌های برداری 2x-AA (`ravan/ui/widgets/` شامل `FluentToggleSwitch`, `FluentPillButton`, `FluentSegmentedControl`, `FluentEntry`, `FluentBadge`, `FluentCard`, `FluentSectionBanner` و ۲۲ آیکون برداری)، ماژولارسازی کامل `theme*.py` و `settings*.py` و lookup نقطه‌ای `i18n.py`.
- **فاز ۲ (Voice 2.0):** ضبط صوت 16kHz WinMM تماماً در رم (`ravan/platform/audio.py`)، مدیریت مدل Whisper آفلاین با SHA-256 (`ravan/core/model_manager.py`)، موتور هیبرید (`ravan/core/voice.py`) و کپسول موج صوتی زنده غیرفعال‌نکننده (`ravan/ui/waveform_pill.py`).
- **فاز ۳ (AI 2.0):** استریم واقعی NDJSON/SSE در `ravan/core/ai.py`، ۷ پیش‌تنظیم دوزبانه، پالت فرمان Spotlight با مقایسه قبل/بعد (`ravan/ui/ai_popup.py`, `ravan/ui/ai_diff.py`)، ارتقای `SelectionToolbarWindow` و تب جدید «هوش مصنوعی و صدا» در تنظیمات (`ravan/ui/settings_ai_voice.py`, `ravan/ui/settings_voice_panel.py`).
- **فاز ۴ (Ravaan Hub):** مخزن آنلاین بسته‌های `.ravaanpack` با کش محلی، ۴ دسته‌بندی آماده، تاییدیه SHA-256، مرورگر کارتی جستجوپذیر و مودال پیش‌نمایش (`ravan/core/hub.py`, `ravan/ui/hub_browser.py`, `ravan/ui/hub_preview_modal.py`).
- **فاز ۵ (Hardening & v3.0.0 Release):** تست چندسکویی و قید ۳ لایه AST (`tests/test_v3_core_parity.py`) در CI ابونتو و ویندوز، به‌روزرسانی بسته‌بندها (`Winget`, `Scoop`, `Chocolatey`, `Inno Setup`, `pyproject.toml`) و مستندات رسمی.

## معماری و محدودیت‌های شناخته‌شده
- رعایت دقیق جداسازی ۳ لایه (`core/` هرگز به `platform/` یا `ui/` وابسته نیست) که با تست AST خودکار بررسی می‌شود.
- برنامه برای اجرا روی ویندوز طراحی شده و تست‌های نیازمند Win32 به‌طور خودکار در لینوکس skip می‌شوند (`tests/conftest.py`).
- کلیدهای API همگام‌سازی، AI و صوت با Windows DPAPI / Credential Manager رمزنگاری می‌شوند و هیچ تلمتری یا ثبت کلید در دیسک وجود ندارد.
