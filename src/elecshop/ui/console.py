"""Console + theme construction.

Provides a light and a dark palette (selectable via the ``ELECSHOP_THEME``
environment variable or the in-app settings menu) and a configured Rich
``Console`` that applies the chosen palette consistently across the app.
"""

from __future__ import annotations

import contextlib
import sys
from dataclasses import dataclass

from rich.console import Console
from rich.theme import Theme as RichTheme


def _ensure_utf8() -> None:
    """Make stdout/stderr UTF-8 so themed glyphs (✔ ✖ •) never crash output.

    Windows consoles default to legacy code pages (e.g. cp1252) that cannot
    encode the UI glyphs. Reconfiguring to UTF-8 with a safe error handler keeps
    the app robust across terminals and when output is redirected/piped.
    """
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            with contextlib.suppress(ValueError, OSError):
                reconfigure(encoding="utf-8", errors="replace")


@dataclass(frozen=True, slots=True)
class Theme:
    """A named colour palette mapped to semantic style names."""

    name: str
    primary: str
    secondary: str
    accent: str
    success: str
    warning: str
    danger: str
    muted: str
    surface: str

    def as_rich_theme(self) -> RichTheme:
        return RichTheme(
            {
                "primary": self.primary,
                "secondary": self.secondary,
                "accent": self.accent,
                "success": self.success,
                "warning": self.warning,
                "danger": self.danger,
                "muted": self.muted,
                "surface": self.surface,
                "heading": f"bold {self.primary}",
                "prompt": f"bold {self.accent}",
                "footer": self.muted,
            }
        )


DARK = Theme(
    name="dark",
    primary="#7aa2f7",
    secondary="#bb9af7",
    accent="#7dcfff",
    success="#9ece6a",
    warning="#e0af68",
    danger="#f7768e",
    muted="#565f89",
    surface="#1a1b26",
)

LIGHT = Theme(
    name="light",
    primary="#2563eb",
    secondary="#7c3aed",
    accent="#0891b2",
    success="#15803d",
    warning="#b45309",
    danger="#dc2626",
    muted="#64748b",
    surface="#f8fafc",
)

THEMES: dict[str, Theme] = {DARK.name: DARK, LIGHT.name: LIGHT}


def get_theme(name: str) -> Theme:
    """Return a theme by name, defaulting to dark for unknown values."""
    return THEMES.get(name.lower(), DARK)


def build_console(theme: Theme) -> Console:
    _ensure_utf8()
    return Console(theme=theme.as_rich_theme(), highlight=False)
