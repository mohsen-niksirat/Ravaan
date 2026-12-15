"""Live samples using the same row widgets as the prediction popup."""

from __future__ import annotations

import tkinter as tk

from ravan.ui.theme_prediction_styles import PredictionStyleTokens


def render_prediction_sample(container: tk.Frame, tokens: PredictionStyleTokens, rtl_ui: bool) -> None:
    from ravan.core.events import Candidate, CandidateKind
    from ravan.ui.overlay import CandidateRow

    palette = tokens.palette
    container.configure(bg=palette.bg, highlightthickness=1, highlightbackground=palette.border)
    horizontal = tokens.layout == "horizontal"
    pack_side = ("right" if rtl_ui else "left") if horizontal else "top"
    samples = ("سلام", "سلامت", "سلامتی") if rtl_ui else ("hello", "help", "helpful")
    for index, word in enumerate(samples):
        if index and tokens.show_separators:
            tk.Frame(container, bg=palette.border, width=1, height=1).pack(
                side=pack_side, fill="y" if horizontal else "x"
            )
        row = CandidateRow(container, index, bg=palette.bg,
                           padx=tokens.row_padding_x, pady=tokens.row_padding_y)
        row.set_candidate(Candidate(word, 0.95 - index * 0.35, CandidateKind.COMPLETION),
                          index, index == 0, tokens, 11, horizontal)
        row.pack(side=pack_side, fill="x", expand=True, padx=4, pady=2)
