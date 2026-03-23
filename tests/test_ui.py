"""
Unit tests for the ModeSelector widget and design-token definitions.

These tests run headlessly via Xvfb (or any X-compatible display).  When no
display is available the tests are skipped gracefully so they don't break CI
environments that lack X11.
"""

import os
import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _display_available() -> bool:
    """Return True when an X11 display is reachable (for CI skip logic)."""
    display = os.environ.get("DISPLAY", "")
    if not display:
        return False
    try:
        import tkinter as tk
        root = tk.Tk()
        root.destroy()
        return True
    except Exception:
        return False


NEED_DISPLAY = pytest.mark.skipif(
    not _display_available(),
    reason="X11 display not available",
)


# ---------------------------------------------------------------------------
# Design-token tests (no display needed)
# ---------------------------------------------------------------------------

class TestDesignTokens:
    def test_dark_tokens_present(self):
        from ui.styles import DARK
        required = [
            "bg_primary", "bg_surface", "bg_elevated", "bg_selected",
            "border", "border_focus",
            "text_primary", "text_secondary",
            "accent", "accent_hover",
            "icon_fg", "icon_fg_active",
        ]
        for key in required:
            assert key in DARK, f"DARK token missing: {key!r}"

    def test_light_tokens_present(self):
        from ui.styles import LIGHT
        required = [
            "bg_primary", "bg_surface", "bg_elevated", "bg_selected",
            "border", "border_focus",
            "text_primary", "text_secondary",
            "accent", "accent_hover",
            "icon_fg", "icon_fg_active",
        ]
        for key in required:
            assert key in LIGHT, f"LIGHT token missing: {key!r}"

    def test_token_values_are_hex_colours(self):
        """All token values must be valid CSS hex colour strings."""
        import re
        from ui.styles import DARK, LIGHT
        hex_pattern = re.compile(r"^#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?$")
        for theme_name, tokens in [("DARK", DARK), ("LIGHT", LIGHT)]:
            for key, value in tokens.items():
                assert hex_pattern.match(value), (
                    f"{theme_name}[{key!r}] = {value!r} is not a valid hex colour"
                )


# ---------------------------------------------------------------------------
# ModeSelector widget tests (require display)
# ---------------------------------------------------------------------------

class TestModeSelector:
    @NEED_DISPLAY
    def test_default_mode_is_ask(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, tokens=DARK)
        assert ms.mode == "ask"
        root.destroy()

    @NEED_DISPLAY
    def test_initial_mode_agent(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, initial_mode="agent", tokens=DARK)
        assert ms.mode == "agent"
        root.destroy()

    @NEED_DISPLAY
    def test_mode_setter(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, tokens=DARK)
        ms.mode = "agent"
        assert ms.mode == "agent"
        ms.mode = "ask"
        assert ms.mode == "ask"
        root.destroy()

    @NEED_DISPLAY
    def test_on_change_callback_fires(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        calls: list[str] = []
        ms = ModeSelector(root, on_change=calls.append, tokens=DARK)
        ms.mode = "agent"
        assert calls == ["agent"]
        ms.mode = "ask"
        assert calls == ["agent", "ask"]
        root.destroy()

    @NEED_DISPLAY
    def test_on_change_not_fired_for_same_mode(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        calls: list[str] = []
        ms = ModeSelector(root, on_change=calls.append, tokens=DARK)
        ms.mode = "ask"   # already "ask" — should not fire
        assert calls == []
        root.destroy()

    @NEED_DISPLAY
    def test_invalid_mode_raises(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, tokens=DARK)
        with pytest.raises(ValueError):
            ms.mode = "unknown_mode"
        root.destroy()

    @NEED_DISPLAY
    def test_light_tokens_accepted(self):
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import LIGHT

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, tokens=LIGHT)
        assert ms.mode == "ask"
        root.destroy()

    @NEED_DISPLAY
    def test_keyboard_navigation(self):
        """Left/Right arrow keys switch the active mode."""
        import tkinter as tk
        from ui.mode_selector import ModeSelector
        from ui.styles import DARK

        root = tk.Tk()
        root.withdraw()
        ms = ModeSelector(root, tokens=DARK)
        assert ms.mode == "ask"

        ms._select_next(None)      # ask → agent
        assert ms.mode == "agent"

        ms._select_previous(None)  # agent → ask
        assert ms.mode == "ask"

        ms._select_previous(None)  # ask → agent (wraps)
        assert ms.mode == "agent"

        root.destroy()
