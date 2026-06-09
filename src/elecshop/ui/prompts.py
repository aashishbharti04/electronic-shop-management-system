"""Validated, re-prompting input helpers.

Wraps Rich prompts with the validators from :mod:`elecshop.validation` so a bad
entry shows a friendly error and re-asks, instead of crashing the program the
way the original ``int(input(...))`` calls did.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TypeVar

from rich.console import Console
from rich.prompt import Prompt

from .. import validation

T = TypeVar("T")


def ask(
    console: Console, label: str, validator: Callable[[str], T], *, password: bool = False
) -> T:
    """Prompt until ``validator`` accepts the input, then return its result."""
    while True:
        raw = Prompt.ask(f"[prompt]{label}[/]", console=console, password=password)
        try:
            return validator(raw)
        except validation.ValidationError as exc:
            console.print(f"[danger]✖ {exc}[/]")


def ask_text(console: Console, label: str) -> str:
    return Prompt.ask(f"[prompt]{label}[/]", console=console).strip()


def ask_menu(console: Console, title: str, options: Sequence[str]) -> int:
    """Render a numbered menu and return the 1-based choice."""
    console.print(f"\n[heading]{title}[/]")
    for index, option in enumerate(options, start=1):
        console.print(f"  [accent]{index}.[/] {option}")
    choices = [str(i) for i in range(1, len(options) + 1)]
    raw = Prompt.ask("[prompt]Enter your choice[/]", console=console, choices=choices)
    return int(raw)


def confirm(console: Console, question: str) -> bool:
    answer = Prompt.ask(f"[prompt]{question}[/]", console=console, choices=["y", "n"], default="n")
    return answer.lower() == "y"
