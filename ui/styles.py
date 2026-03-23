"""
Colour tokens and ttk theme configuration shared across the application.
All values follow WCAG AA contrast ratios for both light and dark modes.
"""
import tkinter as tk
from tkinter import ttk


# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------

DARK = {
    "bg_primary": "#0f1117",       # deepest background
    "bg_surface": "#1a1d27",       # card / panel surface
    "bg_elevated": "#252836",      # elevated surface (hover state)
    "bg_selected": "#1e3a5f",      # active / selected tint
    "border": "#2e3347",           # subtle border
    "border_focus": "#4a90d9",     # keyboard-focus ring
    "text_primary": "#e8eaf0",     # primary text (≥4.5:1 on bg_surface)
    "text_secondary": "#8b92a5",   # secondary / muted text
    "accent": "#4a90d9",           # brand accent (blue)
    "accent_hover": "#5ba3f5",     # brighter accent on hover
    "icon_fg": "#a0aec0",          # icon stroke colour
    "icon_fg_active": "#e8eaf0",   # icon stroke when active
}

LIGHT = {
    "bg_primary": "#f5f6f8",
    "bg_surface": "#ffffff",
    "bg_elevated": "#eef0f5",
    "bg_selected": "#dbeafe",
    "border": "#d1d5db",
    "border_focus": "#2563eb",
    "text_primary": "#111827",
    "text_secondary": "#6b7280",
    "accent": "#2563eb",
    "accent_hover": "#1d4ed8",
    "icon_fg": "#6b7280",
    "icon_fg_active": "#111827",
}

# Default to dark theme
TOKENS = DARK

FONT_FAMILY = "Segoe UI" if tk.TclVersion >= 8.6 else "Helvetica"
FONT_LABEL = (FONT_FAMILY, 9)
FONT_LABEL_BOLD = (FONT_FAMILY, 9, "bold")
FONT_TITLE = (FONT_FAMILY, 12, "bold")


class AppStyles:
    """Configure ttk styles for the application."""

    def __init__(self, root: tk.Tk, theme: str = "dark"):
        self.root = root
        self.tokens = DARK if theme == "dark" else LIGHT
        self._configure_root()
        self._configure_ttk()

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def token(self, name: str) -> str:
        return self.tokens[name]

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _configure_root(self) -> None:
        t = self.tokens
        self.root.configure(bg=t["bg_primary"])
        try:
            # Windows / macOS — disable tear-off menus
            self.root.option_add("*tearOff", False)
        except tk.TclError:
            pass

    def _configure_ttk(self) -> None:
        t = self.tokens
        style = ttk.Style(self.root)
        style.theme_use("default")

        # Generic frame
        style.configure(
            "App.TFrame",
            background=t["bg_surface"],
            relief="flat",
        )

        # Card frame (slightly elevated)
        style.configure(
            "Card.TFrame",
            background=t["bg_elevated"],
            relief="flat",
        )

        # Generic label
        style.configure(
            "App.TLabel",
            background=t["bg_surface"],
            foreground=t["text_primary"],
            font=FONT_LABEL,
        )

        # Muted / secondary label
        style.configure(
            "Muted.TLabel",
            background=t["bg_surface"],
            foreground=t["text_secondary"],
            font=FONT_LABEL,
        )
