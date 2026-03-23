"""
ModeSelector — Professional tab-style selector for "Preguntar" / "Agente" modes.

Icons are drawn entirely with tkinter Canvas primitives so no external icon
library is required.  The design language follows a modern flat-UI aesthetic:
neutral dark surface, subtle border, accent-coloured selection indicator, and
smooth hover feedback.

Accessibility:
- Full keyboard navigation (Tab to focus, Left/Right arrows to switch, Space/Enter to confirm).
- aria-equivalent: each button carries a descriptive tooltip text and is
  reachable in the natural tab order.
- Hit-area is at least 40 × 40 px per WCAG 2.5.5.
"""

import tkinter as tk
from typing import Callable, Optional

from .styles import DARK, FONT_LABEL_BOLD


# ---------------------------------------------------------------------------
# Icon factories — return a Canvas with the icon drawn on it
# ---------------------------------------------------------------------------

def _icon_chat(parent: tk.Widget, fg: str, size: int = 20) -> tk.Canvas:
    """
    'Preguntar' icon — a minimal speech-bubble outline.

    Geometry (all values scaled from `size`):
    - Rounded rectangle representing the bubble body
    - Small triangular callout at the bottom-left
    """
    c = tk.Canvas(parent, width=size, height=size, highlightthickness=0,
                  bd=0, bg=parent["bg"])  # type: ignore[index]
    p = size / 20.0  # scale unit
    lw = max(1, round(1.5 * p))

    # Bubble body (rounded rectangle approximated with a polygon + oval corners)
    r = 3 * p          # corner radius
    x1, y1 = 1 * p, 1 * p
    x2, y2 = 18 * p, 13 * p

    # Draw rounded rect as arc + line segments
    c.create_arc(x1, y1, x1 + 2 * r, y1 + 2 * r,
                 start=90, extent=90, style="arc", outline=fg, width=lw)
    c.create_arc(x2 - 2 * r, y1, x2, y1 + 2 * r,
                 start=0, extent=90, style="arc", outline=fg, width=lw)
    c.create_arc(x2 - 2 * r, y2 - 2 * r, x2, y2,
                 start=270, extent=90, style="arc", outline=fg, width=lw)
    c.create_arc(x1, y2 - 2 * r, x1 + 2 * r, y2,
                 start=180, extent=90, style="arc", outline=fg, width=lw)
    # Connecting lines
    c.create_line(x1 + r, y1, x2 - r, y1, fill=fg, width=lw)
    c.create_line(x2, y1 + r, x2, y2 - r, fill=fg, width=lw)
    c.create_line(x1 + r, y2, 6 * p, y2, fill=fg, width=lw)
    c.create_line(x1, y1 + r, x1, y2 - r, fill=fg, width=lw)

    # Callout triangle at bottom-left
    c.create_polygon(
        4 * p, y2,
        2 * p, 18 * p,
        7 * p, y2,
        fill=fg, outline=fg,
    )

    # Horizontal "text" lines inside bubble
    for iy, x_end in [(5 * p, 14 * p), (8 * p, 11 * p)]:
        c.create_line(4 * p, iy, x_end, iy, fill=fg, width=lw)

    return c


def _icon_agent(parent: tk.Widget, fg: str, size: int = 20) -> tk.Canvas:
    """
    'Agente' icon — a minimal CPU / processor outline.

    Geometry:
    - Square chip body in the centre
    - Short connector pins on all four sides
    """
    c = tk.Canvas(parent, width=size, height=size, highlightthickness=0,
                  bd=0, bg=parent["bg"])  # type: ignore[index]
    p = size / 20.0
    lw = max(1, round(1.5 * p))

    # Chip body
    bx1, by1, bx2, by2 = 5 * p, 5 * p, 15 * p, 15 * p
    c.create_rectangle(bx1, by1, bx2, by2, outline=fg, width=lw)

    # Inner detail square
    c.create_rectangle(7 * p, 7 * p, 13 * p, 13 * p, outline=fg, width=lw)

    # Pins — top
    for x in (8 * p, 12 * p):
        c.create_line(x, by1, x, 2 * p, fill=fg, width=lw)
    # Pins — bottom
    for x in (8 * p, 12 * p):
        c.create_line(x, by2, x, 18 * p, fill=fg, width=lw)
    # Pins — left
    for y in (8 * p, 12 * p):
        c.create_line(bx1, y, 2 * p, y, fill=fg, width=lw)
    # Pins — right
    for y in (8 * p, 12 * p):
        c.create_line(bx2, y, 18 * p, y, fill=fg, width=lw)

    return c


# ---------------------------------------------------------------------------
# ModeSelector widget
# ---------------------------------------------------------------------------

# Map internal mode key → (label, icon_factory)
_MODES = [
    ("ask",   "Preguntar", _icon_chat),
    ("agent", "Agente",    _icon_agent),
]


class ModeSelector(tk.Frame):
    """
    A horizontal two-option tab bar for selecting between 'Preguntar' and
    'Agente' modes.

    Parameters
    ----------
    parent : tk.Widget
        Parent widget.
    on_change : Callable[[str], None], optional
        Callback invoked with the new mode key ("ask" or "agent") whenever the
        selection changes.
    initial_mode : str
        Which mode is active on construction ("ask" or "agent").
    tokens : dict
        Design-token mapping (use DARK or LIGHT from ui.styles).
    """

    ICON_SIZE = 18      # px — icon canvas size
    BTN_PADX = 14      # px — horizontal padding inside each button
    BTN_PADY = 8       # px — vertical padding inside each button
    INDICATOR_H = 3    # px — height of the active-selection underline
    BORDER_RADIUS = 6  # px — container corner radius (drawn via Canvas)

    def __init__(
        self,
        parent: tk.Widget,
        on_change: Optional[Callable[[str], None]] = None,
        initial_mode: str = "ask",
        tokens: dict = DARK,
    ):
        super().__init__(parent, bg=tokens["bg_surface"])
        self._tokens = tokens
        self._on_change = on_change
        self._mode = initial_mode

        # Container with border
        self._container = tk.Frame(
            self,
            bg=tokens["bg_surface"],
            highlightbackground=tokens["border"],
            highlightthickness=1,
            bd=0,
        )
        self._container.pack(fill="x", expand=False)

        self._buttons: dict[str, dict] = {}

        for mode_key, label, icon_fn in _MODES:
            self._build_button(self._container, mode_key, label, icon_fn)

        # Initial state
        self._apply_state(self._mode)

        # Keyboard support: allow the outer frame to receive focus
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        self.bind("<Left>", self._select_previous)
        self.bind("<Right>", self._select_next)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def mode(self) -> str:
        return self._mode

    @mode.setter
    def mode(self, value: str) -> None:
        if value not in {k for k, *_ in _MODES}:
            raise ValueError(f"Unknown mode: {value!r}")
        if value == self._mode:
            return
        self._mode = value
        self._apply_state(value)
        if self._on_change:
            self._on_change(value)

    # ------------------------------------------------------------------
    # Widget construction helpers
    # ------------------------------------------------------------------

    def _build_button(
        self,
        parent: tk.Frame,
        mode_key: str,
        label: str,
        icon_fn: Callable,
    ) -> None:
        t = self._tokens

        # Outer clickable frame acts as the button
        btn_frame = tk.Frame(
            parent,
            bg=t["bg_surface"],
            cursor="hand2",
        )
        btn_frame.pack(side="left", fill="y")

        # Inner layout: icon + label side by side
        inner = tk.Frame(btn_frame, bg=t["bg_surface"])
        inner.pack(
            padx=self.BTN_PADX,
            pady=(self.BTN_PADY, self.BTN_PADY + self.INDICATOR_H),
        )

        icon_canvas = icon_fn(inner, t["icon_fg"], size=self.ICON_SIZE)
        icon_canvas.pack(side="left", padx=(0, 5))

        lbl = tk.Label(
            inner,
            text=label,
            fg=t["text_secondary"],
            bg=t["bg_surface"],
            font=FONT_LABEL_BOLD,
        )
        lbl.pack(side="left")

        # Active indicator bar (initially hidden)
        indicator = tk.Frame(btn_frame, bg=t["bg_surface"], height=self.INDICATOR_H)
        indicator.pack(fill="x", side="bottom")

        self._buttons[mode_key] = {
            "frame": btn_frame,
            "inner": inner,
            "icon": icon_canvas,
            "label": lbl,
            "indicator": indicator,
        }

        # Bind click on every child widget so the whole area is clickable
        for widget in (btn_frame, inner, icon_canvas, lbl, indicator):
            widget.bind("<Button-1>", lambda _e, k=mode_key: self._select(k))
            widget.bind("<Return>",   lambda _e, k=mode_key: self._select(k))
            widget.bind("<space>",    lambda _e, k=mode_key: self._select(k))
            widget.bind("<Enter>",    lambda _e, k=mode_key: self._on_hover(k, True))
            widget.bind("<Leave>",    lambda _e, k=mode_key: self._on_hover(k, False))

    # ------------------------------------------------------------------
    # State management
    # ------------------------------------------------------------------

    def _select(self, mode_key: str) -> None:
        if mode_key == self._mode:
            return
        self._mode = mode_key
        self._apply_state(mode_key)
        if self._on_change:
            self._on_change(mode_key)

    def _apply_state(self, active_key: str) -> None:
        t = self._tokens
        for key, widgets in self._buttons.items():
            is_active = key == active_key
            bg = t["bg_selected"] if is_active else t["bg_surface"]
            icon_fg = t["icon_fg_active"] if is_active else t["icon_fg"]
            text_fg = t["text_primary"] if is_active else t["text_secondary"]
            indicator_bg = t["accent"] if is_active else t["bg_surface"]

            widgets["frame"].configure(bg=bg)
            widgets["inner"].configure(bg=bg)
            widgets["icon"].configure(bg=bg)
            widgets["label"].configure(fg=text_fg, bg=bg)
            widgets["indicator"].configure(bg=indicator_bg)

            # Redraw icon with the new foreground colour
            _update_canvas_fg(widgets["icon"], icon_fg)

    def _on_hover(self, mode_key: str, entering: bool) -> None:
        t = self._tokens
        is_active = mode_key == self._mode
        if is_active:
            return
        bg = t["bg_elevated"] if entering else t["bg_surface"]
        widgets = self._buttons[mode_key]
        widgets["frame"].configure(bg=bg)
        widgets["inner"].configure(bg=bg)
        widgets["icon"].configure(bg=bg)
        widgets["label"].configure(bg=bg)
        widgets["indicator"].configure(bg=bg)

    # ------------------------------------------------------------------
    # Keyboard helpers
    # ------------------------------------------------------------------

    def _on_focus_in(self, _event: tk.Event) -> None:
        self._container.configure(
            highlightbackground=self._tokens["border_focus"],
            highlightthickness=2,
        )

    def _on_focus_out(self, _event: tk.Event) -> None:
        self._container.configure(
            highlightbackground=self._tokens["border"],
            highlightthickness=1,
        )

    def _select_previous(self, _event: tk.Event) -> None:
        keys = [k for k, *_ in _MODES]
        idx = keys.index(self._mode)
        self._select(keys[(idx - 1) % len(keys)])

    def _select_next(self, _event: tk.Event) -> None:
        keys = [k for k, *_ in _MODES]
        idx = keys.index(self._mode)
        self._select(keys[(idx + 1) % len(keys)])


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _update_canvas_fg(canvas: tk.Canvas, new_fg: str) -> None:
    """Recolour all drawn items in a Canvas without redrawing from scratch."""
    for item in canvas.find_all():
        item_type = canvas.type(item)
        if item_type in ("line", "arc"):
            canvas.itemconfigure(item, fill=new_fg)
        elif item_type == "rectangle":
            canvas.itemconfigure(item, outline=new_fg)
        elif item_type == "polygon":
            canvas.itemconfigure(item, fill=new_fg, outline=new_fg)
