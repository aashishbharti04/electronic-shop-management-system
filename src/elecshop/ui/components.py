"""Reusable UI components: banner, footer, tables and status states.

These mirror modern web-UI affordances in a terminal context:

* ``loading``        -> animated spinner (a "skeleton"/busy state)
* ``empty_state``    -> friendly panel when there is nothing to show
* ``error_state``    -> consistent, non-crashing error panel
* ``success_state``  -> confirmation panel
* ``footer``         -> persistent contact / social / copyright bar
"""

from __future__ import annotations

import time
from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime

from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .. import APP_NAME, __version__

# --- Contact / social details (single source of truth) ----------------------

CONTACT_EMAIL = "aashish@marketdoctorsonline.com"
SOCIALS: dict[str, str] = {
    "LinkedIn": "https://in.linkedin.com/in/aashana1012",
    "GitHub": "https://github.com/aashishbharti04",
    "YouTube": "https://www.youtube.com/@CodeWithAsur",
    "Instagram": "https://www.instagram.com/asurwave1012",
}
COPYRIGHT_HOLDER = "CodeWithAsur"


def banner(console: Console, shop_name: str) -> None:
    """Render the application header."""
    title = Text(APP_NAME, style="heading", justify="center")
    subtitle = Text(
        f"{shop_name}  •  v{__version__}  •  {datetime.now():%d %b %Y  %H:%M}",
        style="muted",
        justify="center",
    )
    console.print(
        Panel(
            Align.center(Text.assemble(title, "\n", subtitle)),
            border_style="primary",
            padding=(1, 2),
        )
    )


def footer(console: Console) -> None:
    """Render the persistent professional footer."""
    socials = "   ".join(f"[accent]{name}[/]: {url}" for name, url in SOCIALS.items())
    body = Text.from_markup(
        f"[footer]Contact:[/] {CONTACT_EMAIL}\n"
        f"{socials}\n"
        f"[footer]© {datetime.now():%Y} {COPYRIGHT_HOLDER} — All rights reserved.[/]\n"
        f"[muted]Open source • Free for educational, learning & community use.[/]"
    )
    console.print(Panel(body, border_style="muted", padding=(0, 2), title="[muted]Connect[/]"))


def section(console: Console, title: str) -> None:
    console.print(Panel(Text(title, style="heading"), border_style="secondary"))


@contextmanager
def loading(console: Console, message: str = "Working...") -> Iterator[None]:
    """Show a spinner while a slow operation runs (a busy/skeleton state)."""
    with console.status(f"[accent]{message}[/]", spinner="dots"):
        yield


def products_table(products: Sequence, currency: str) -> Table:
    table = Table(
        title="Product Catalogue",
        header_style="heading",
        border_style="muted",
        expand=True,
    )
    table.add_column("Product No.", style="accent", no_wrap=True)
    table.add_column("Name", style="primary")
    table.add_column("Stock", justify="right")
    table.add_column(f"Price ({currency})", justify="right", style="success")
    for product in products:
        stock_style = (
            "success" if product.stock > 10 else ("warning" if product.stock > 0 else "danger")
        )
        table.add_row(
            str(product.product_no),
            product.name,
            f"[{stock_style}]{product.stock}[/]",
            f"{product.price:,.2f}",
        )
    return table


def key_value(console: Console, title: str, rows: Iterable[tuple[str, object]]) -> None:
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column(style="muted", justify="right")
    table.add_column(style="primary")
    for label, value in rows:
        table.add_row(f"{label}:", str(value))
    console.print(Panel(table, title=f"[heading]{title}[/]", border_style="secondary"))


def empty_state(console: Console, message: str) -> None:
    console.print(
        Panel(
            Align.center(Text(f"📭  {message}", style="muted")),
            border_style="muted",
            padding=(1, 2),
        )
    )


def error_state(console: Console, message: str) -> None:
    console.print(
        Panel(
            Text(f"✖  {message}", style="danger"),
            border_style="danger",
            title="[danger]Error[/]",
            padding=(0, 2),
        )
    )


def success_state(console: Console, message: str) -> None:
    console.print(
        Panel(
            Text(f"✔  {message}", style="success"),
            border_style="success",
            title="[success]Success[/]",
            padding=(0, 2),
        )
    )


def warn_state(console: Console, message: str) -> None:
    console.print(
        Panel(
            Text(f"⚠  {message}", style="warning"),
            border_style="warning",
            title="[warning]Notice[/]",
            padding=(0, 2),
        )
    )


def simulate_work(seconds: float = 0.4) -> None:
    """Tiny delay so spinners are perceptible for fast local operations."""
    time.sleep(seconds)
