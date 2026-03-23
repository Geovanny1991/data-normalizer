"""
data-normalizer — main application entry point.

Launches a professional tkinter UI with a dark-mode "Preguntar / Agente"
mode selector and the ETL data-normalisation workspace.
"""

import tkinter as tk
from tkinter import ttk

from ui import ModeSelector, AppStyles
from ui.styles import DARK, FONT_TITLE, FONT_LABEL


# ---------------------------------------------------------------------------
# Main application window
# ---------------------------------------------------------------------------

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Data Normalizer")
        self.minsize(720, 480)
        self.geometry("900x580")

        # Apply shared styles / theme
        self._styles = AppStyles(self, theme="dark")
        t = DARK  # design tokens shorthand

        # ── Top bar ──────────────────────────────────────────────────────────
        top_bar = tk.Frame(self, bg=t["bg_surface"],
                           highlightbackground=t["border"],
                           highlightthickness=1)
        top_bar.pack(fill="x", side="top")

        # App title / logo area
        title_frame = tk.Frame(top_bar, bg=t["bg_surface"])
        title_frame.pack(side="left", padx=16, pady=8)

        tk.Label(
            title_frame,
            text="Data Normalizer",
            font=FONT_TITLE,
            fg=t["text_primary"],
            bg=t["bg_surface"],
        ).pack(side="left")

        # Mode selector — positioned in the centre of the top bar
        selector_frame = tk.Frame(top_bar, bg=t["bg_surface"])
        selector_frame.pack(side="left", padx=24, pady=6)

        self._mode_selector = ModeSelector(
            selector_frame,
            on_change=self._on_mode_change,
            initial_mode="ask",
            tokens=DARK,
        )
        self._mode_selector.pack()
        # Make the widget keyboard-focusable
        self._mode_selector.focus_force()

        # ── Status label (feedback area) ──────────────────────────────────────
        self._status_var = tk.StringVar(value="Modo: Preguntar")
        status_bar = tk.Frame(self, bg=t["bg_primary"],
                              highlightbackground=t["border"],
                              highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        tk.Label(
            status_bar,
            textvariable=self._status_var,
            font=FONT_LABEL,
            fg=t["text_secondary"],
            bg=t["bg_primary"],
            anchor="w",
        ).pack(side="left", padx=12, pady=4)

        # ── Main content area ─────────────────────────────────────────────────
        self._content_frame = tk.Frame(self, bg=t["bg_primary"])
        self._content_frame.pack(fill="both", expand=True)

        self._panels: dict[str, tk.Frame] = {
            "ask":   self._build_ask_panel(self._content_frame, t),
            "agent": self._build_agent_panel(self._content_frame, t),
        }
        self._show_panel("ask")

    # ------------------------------------------------------------------
    # Mode switch callback
    # ------------------------------------------------------------------

    def _on_mode_change(self, mode: str) -> None:
        labels = {"ask": "Preguntar", "agent": "Agente"}
        self._status_var.set(f"Modo: {labels.get(mode, mode)}")
        self._show_panel(mode)

    # ------------------------------------------------------------------
    # Panel builders
    # ------------------------------------------------------------------

    def _build_ask_panel(self, parent: tk.Widget, t: dict) -> tk.Frame:
        frame = tk.Frame(parent, bg=t["bg_primary"])

        tk.Label(
            frame,
            text="Modo Preguntar",
            font=FONT_TITLE,
            fg=t["text_primary"],
            bg=t["bg_primary"],
        ).pack(pady=(32, 8))

        tk.Label(
            frame,
            text="Realiza preguntas sobre tus datos normalizados.",
            font=FONT_LABEL,
            fg=t["text_secondary"],
            bg=t["bg_primary"],
        ).pack()

        return frame

    def _build_agent_panel(self, parent: tk.Widget, t: dict) -> tk.Frame:
        frame = tk.Frame(parent, bg=t["bg_primary"])

        tk.Label(
            frame,
            text="Modo Agente",
            font=FONT_TITLE,
            fg=t["text_primary"],
            bg=t["bg_primary"],
        ).pack(pady=(32, 8))

        tk.Label(
            frame,
            text="Ejecuta tareas de normalización de manera autónoma.",
            font=FONT_LABEL,
            fg=t["text_secondary"],
            bg=t["bg_primary"],
        ).pack()

        return frame

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _show_panel(self, active: str) -> None:
        for key, panel in self._panels.items():
            if key == active:
                panel.pack(fill="both", expand=True)
            else:
                panel.pack_forget()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = App()
    app.mainloop()
