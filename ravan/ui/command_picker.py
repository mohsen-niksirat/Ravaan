"""Keyboard and pointer selection for offline editor commands."""

from __future__ import annotations

import math
import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from ravan.ui.theme import get_ui_font


def open_picker(parent: tk.Misc, commands: list[str], run: Callable[[str], None], rtl: bool):
    popup = tk.Toplevel(parent)
    popup.transient(parent)
    popup.title("فرمان‌ها" if rtl else "Commands")
    popup.resizable(False, False)
    popup.configure(bg="#102C35")
    query = tk.StringVar(master=popup)
    search = ttk.Entry(popup, textvariable=query, justify="right" if rtl else "left")
    search.pack(fill="x", padx=14, pady=10)
    canvas = tk.Canvas(popup, width=500, height=370, bg="#102C35", highlightthickness=0)
    canvas.pack()
    page = 0
    matches = commands

    def choose(index):
        pos = page * 8 + index
        if pos < len(matches):
            popup.destroy()
            run(matches[pos])

    def draw(delta=0):
        nonlocal page
        pages = max(1, math.ceil(len(matches) / 8))
        page = (page + delta) % pages
        canvas.delete("all")
        canvas.create_oval(129, 63, 371, 305, outline="#39616A", width=2)
        canvas.create_text(250, 170, text=f"{page + 1} / {pages}" if matches else "—",
                           font=get_ui_font(16, bold=True), fill="#9BE8D3")
        canvas.create_text(250, 203, text="Tab   ·   Esc", fill="#D8EAE9")
        for index, label in enumerate(matches[page * 8:page * 8 + 8]):
            angle = math.tau * index / 8
            x, y = 250 + 167 * math.sin(angle), 184 - 143 * math.cos(angle)
            tag = f"command{index}"
            rect = canvas.create_rectangle(x-76, y-31, x+76, y+31, fill="#204650", outline="#47717B", tags=tag)
            canvas.create_text(x, y-18, text=str(index + 1), fill="#9BE8D3", tags=tag)
            canvas.create_text(x, y+7, text=label, width=145, justify="center", fill="white",
                               font=get_ui_font(9, rtl=rtl), tags=tag)
            canvas.tag_bind(tag, "<Button-1>", lambda _, i=index: choose(i))
            canvas.tag_bind(tag, "<Enter>", lambda _, r=rect: canvas.itemconfigure(r, fill="#256A67"))
            canvas.tag_bind(tag, "<Leave>", lambda _, r=rect: canvas.itemconfigure(r, fill="#204650"))

    def filter_commands(*_):
        nonlocal matches, page
        matches = [label for label in commands if query.get().casefold() in label.casefold()]
        page = 0
        draw()

    query.trace_add("write", filter_commands)
    for index in range(8):
        search.bind(str(index + 1), lambda _, i=index: choose(i) or "break")
    search.bind("<Tab>", lambda _: draw(1) or "break")
    popup.bind("<MouseWheel>", lambda event: draw(-1 if event.delta > 0 else 1))
    popup.bind("<Escape>", lambda _: popup.destroy())
    popup.bind("<Return>", lambda _: choose(0))
    draw()
    search.focus_set()
    return popup
