"""Local text tools with a separate result pane and explicit copying."""

from __future__ import annotations

import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import filedialog, ttk
from tkinter.scrolledtext import ScrolledText

from ravan.core.editor import can_chain_output, edit_text
from ravan.core.i18n import is_rtl, t
from ravan.ui.theme import get_ui_font

TOOLS = {
    "unique": ("حذف سطرهای خالی و تکراری", "Unique nonempty lines"),
    "sort": ("مرتب‌سازی سطرها", "Sort lines"),
    "paste:clean_fa": ("پاک‌سازی متن", "Clean Persian"),
    "paste:strip_harakat": ("حذف اعراب", "Remove diacritics"),
    "paste:tsv_to_markdown": ("جدول به Markdown", "Table to Markdown"),
    "paste:tsv_to_json": ("جدول به JSON", "Table to JSON"),
    "paste:json_pretty": ("مرتب‌سازی JSON", "Format JSON"),
    "paste:json_minify": ("فشرده‌سازی JSON", "Compact JSON"),
    "paste:extract_links": ("استخراج لینک‌ها", "Extract links"),
    "paste:extract_emails": ("استخراج ایمیل‌ها", "Extract email addresses"),
    "paste:extract_numbers": ("استخراج اعداد", "Extract numbers"),
    "paste:numbered_list": ("شماره‌گذاری سطرها", "Number lines"),
    "paste:bullet_list": ("فهرست نشانه‌دار", "Bullet list"),
    "paste:url_to_markdown": ("لینک به Markdown", "Links to Markdown"),
    "layout": ("اصلاح زبان اشتباه", "Repair keyboard layout"),
    "finglish": ("فینگلیش در متن دوزبانه", "Mixed Finglish"),
    "polish": ("ویرایش نگارشی", "Persian grammar"),
    "review": ("بررسی تکرار و نشانه‌ها", "Check repetitions and brackets"),
    "repeat": ("حذف تکرار واژه", "Remove repeated words"),
    "formal": ("تبدیل عبارت‌های محاوره‌ای", "Formal Persian phrases"),
    "grammar_fa": ("اصلاح حروف اضافه و لحن اداری", "Prepositions & formal tone"),
    "grammar_review": ("بازبینی تعاملی گرامر فارسی", "Interactive grammar review"),
    "lexicon": ("مترادف و اعراب", "Synonyms and diacritics"),
}


def open_editor(parent: tk.Misc, cfg=None) -> tk.Toplevel:
    window = tk.Toplevel(parent)
    window.title(t("tray.editor", "Offline editor"))
    window.geometry("720x540")
    rtl = is_rtl()
    body = ttk.Frame(window, padding=16)
    body.pack(fill="both", expand=True)
    bar = ttk.Frame(body)
    bar.pack(fill="x")
    tools = {labels[0 if rtl else 1]: key for key, labels in TOOLS.items()}
    choice = ttk.Combobox(bar, values=list(tools), state="readonly", width=32)
    choice.current(list(tools.values()).index("polish"))
    choice.pack(side="right" if rtl else "left")
    status = tk.StringVar(master=window)
    ttk.Label(body, textvariable=status).pack(side="bottom", fill="x")

    def pane(title):
        ttk.Label(body, text=title).pack(anchor="e" if rtl else "w", pady=(10, 3))
        box = ScrolledText(body, font=get_ui_font(11, rtl=rtl), wrap="word", undo=True, height=7)
        box.pack(fill="both", expand=True)
        return box

    source = pane("متن اصلی" if rtl else "Original")
    result = pane("نتیجه" if rtl else "Result")

    state = {"mode": None, "valid": False}

    def invalidate(_event=None):
        state["mode"] = None
        state["valid"] = False
        chain_btn.configure(state="disabled")

    def preview():
        mode = tools[choice.get()]
        text = source.get("1.0", "end-1c")
        output = edit_text(text, mode)
        result.delete("1.0", "end")
        result.insert("1.0", output)
        state["mode"] = mode
        state["valid"] = bool(output)
        if state["valid"] and can_chain_output(mode):
            chain_btn.configure(state="normal")
        else:
            chain_btn.configure(state="disabled")
        status.set(f"{len(text.split())} words · {len(text)} characters" if output else
                   ("نتیجه‌ای پیدا نشد" if rtl else "No matches"))

    def copy():
        output = result.get("1.0", "end-1c")
        if not output:
            return
        import sys

        if sys.platform != "win32":
            from ravan.platform.clipboard_posix import copy_clipboard_safe

            res = copy_clipboard_safe(output)
            if not res.ok:
                status.set(res.error)
                return
        else:
            window.clipboard_clear()
            window.clipboard_append(output)
        status.set("کپی شد" if rtl else "Copied")

    ttk.Button(bar, text="پیش‌نمایش" if rtl else "Preview", command=preview).pack(side="left", padx=6)
    ttk.Button(bar, text="کپی نتیجه" if rtl else "Copy result", command=copy).pack(side="left")
    inputs = ttk.Frame(body)
    inputs.pack(before=bar, fill="x", pady=(0, 8))

    def paste():
        import sys

        if sys.platform != "win32":
            from ravan.platform.clipboard_posix import paste_clipboard_safe

            res = paste_clipboard_safe()
            if not res.ok:
                status.set(res.error)
                return
            content = res.text
        else:
            try:
                content = window.clipboard_get()
            except tk.TclError:
                status.set("متنی در کلیپ‌بورد نیست" if rtl else "No clipboard text")
                return
        source.insert("insert", content)

    def read_file(audio=False, export_srt=False):
        from ravan.platform.ocr import extract_text_from_image

        formats = [("WAV 16 kHz mono PCM", "*.wav")] if audio else [("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff")]
        path = filedialog.askopenfilename(parent=window, filetypes=formats)
        if not path:
            return
        ocr.configure(state="disabled")
        speech.configure(state="disabled")
        srt_btn.configure(state="disabled")
        status.set("در حال پردازش…" if rtl else "Processing…")
        pool = ThreadPoolExecutor(max_workers=1)
        if audio:
            from ravan.core.voice_file import export_local_audio_srt, transcribe_local_file

            if export_srt:
                task = pool.submit(export_local_audio_srt, path, getattr(cfg, "voice_model_id", "whisper-base"),
                                   getattr(cfg, "voice_language", "fa"))
            else:
                task = pool.submit(transcribe_local_file, path, getattr(cfg, "voice_model_id", "whisper-base"),
                                   getattr(cfg, "voice_language", "fa"))
        else:
            task = pool.submit(extract_text_from_image, path)
        pool.shutdown(wait=False)

        def finish():
            if not task.done():
                window.after(100, finish)
                return
            ocr.configure(state="normal")
            speech.configure(state="normal")
            srt_btn.configure(state="normal")
            exc = task.exception()
            if export_srt:
                res = task.result() if exc is None else None
                if res and res.ok and res.srt:
                    result.delete("1.0", "end")
                    result.insert("1.0", res.srt)
                    invalidate()
                    save_path = filedialog.asksaveasfilename(
                        parent=window,
                        defaultextension=".srt",
                        filetypes=[("SubRip subtitles", "*.srt")],
                        initialfile=path.rsplit(".", 1)[0] + ".srt",
                    )
                    if save_path:
                        from pathlib import Path

                        Path(save_path).write_text(res.srt, encoding="utf-8")
                        status.set("زیرنویس SRT ذخیره شد" if rtl else "SRT subtitle saved")
                    else:
                        status.set("پیش‌نمایش SRT آماده است" if rtl else "SRT preview ready")
                else:
                    msg = res.error if res is not None else str(exc)
                    status.set(msg or ("تولید SRT نیازمند TinyASR است." if rtl else "SRT export requires TinyASR."))
                return
            content = task.result() if exc is None else ""
            if content:
                source.insert("insert", content)
                status.set("")
            else:
                if audio:
                    status.set("مدل آفلاین و قالب WAV تک‌کاناله ۱۶ کیلوهرتز را بررسی کنید." if rtl else
                               "Check the offline model and WAV format (16 kHz mono PCM16, up to 10 minutes).")
                    return
                status.set("متنی پیدا نشد. زبان OCR ویندوز را بررسی کنید." if rtl else
                           "No text found. Check Windows OCR language support.")

        finish()

    ttk.Button(inputs, text="چسباندن" if rtl else "Paste", command=paste).pack(side="left")
    ocr = ttk.Button(inputs, text="متن از تصویر" if rtl else "Image to text", command=read_file)
    ocr.pack(side="left", padx=6)
    speech = ttk.Button(inputs, text="صوت WAV" if rtl else "WAV to text", command=lambda: read_file(True))
    speech.pack(side="left", padx=4)
    srt_btn = ttk.Button(inputs, text="صوت به SRT" if rtl else "Audio to SRT", command=lambda: read_file(True, True))
    srt_btn.pack(side="left", padx=4)
    def commands():
        from ravan.ui.command_picker import open_picker

        def select(label):
            choice.set(label)
            preview()

        return open_picker(window, list(tools), select, rtl)

    def chain():
        if not state["valid"] or not state["mode"] or not can_chain_output(state["mode"]):
            return
        output = result.get("1.0", "end-1c")
        if output:
            source.edit_separator()
            source.replace("1.0", "end-1c", output)
            source.edit_separator()
            result.delete("1.0", "end")
            invalidate()
            status.set("انتخاب مرحلهٔ بعد" if rtl else "Choose the next command")
            commands()

    ttk.Button(inputs, text="فرمان‌ها  Ctrl+K" if rtl else "Commands  Ctrl+K", command=commands).pack(side="left")
    chain_btn = ttk.Button(
        inputs,
        text="ادامه با نتیجه" if rtl else "Use result as input",
        command=chain,
        state="disabled",
    )
    chain_btn.pack(side="left", padx=6)
    choice.bind("<<ComboboxSelected>>", invalidate)
    source.bind("<KeyRelease>", invalidate)
    source.bind("<<Paste>>", invalidate)
    window.bind("<Control-k>", lambda _: commands())
    window.bind("<Control-Return>", lambda _: preview())
    source.focus_set()
    return window
