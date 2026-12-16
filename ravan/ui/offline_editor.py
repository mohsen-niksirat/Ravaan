"""Local text tools with a separate result pane and explicit copying."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from ravan.core.editor import edit_text
from ravan.core.i18n import is_rtl, t
from ravan.ui.theme import get_ui_font

TOOLS = {
    "layout": ("اصلاح زبان اشتباه", "Repair keyboard layout"),
    "finglish": ("فینگلیش در متن دوزبانه", "Mixed Finglish"),
    "polish": ("ویرایش نگارشی", "Persian grammar"),
    "review": ("بررسی تکرار و نشانه‌ها", "Check repetitions and brackets"),
    "repeat": ("حذف تکرار واژه", "Remove repeated words"),
    "formal": ("تبدیل عبارت‌های محاوره‌ای", "Formal Persian phrases"),
    "lexicon": ("مترادف و اعراب", "Synonyms and diacritics"),
}


def open_editor(parent: tk.Misc) -> tk.Toplevel:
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

    def preview():
        text = source.get("1.0", "end-1c")
        output = edit_text(text, tools[choice.get()])
        result.delete("1.0", "end")
        result.insert("1.0", output)
        status.set(f"{len(text.split())} words · {len(text)} characters" if output else
                   ("نتیجه‌ای پیدا نشد" if rtl else "No matches"))

    def copy():
        output = result.get("1.0", "end-1c")
        if output:
            window.clipboard_clear()
            window.clipboard_append(output)
            status.set("کپی شد" if rtl else "Copied")

    ttk.Button(bar, text="پیش‌نمایش" if rtl else "Preview", command=preview).pack(side="left", padx=6)
    ttk.Button(bar, text="کپی نتیجه" if rtl else "Copy result", command=copy).pack(side="left")
    window.bind("<Control-Return>", lambda _: preview())
    source.focus_set()
    return window
