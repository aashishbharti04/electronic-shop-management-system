"""Server-rendered web frontend for the Electronic Shop Management System.

This package adds a **FastAPI + Jinja2** web interface *on top of the exact same
service layer* the terminal app uses (``services`` → ``repositories`` →
``security`` → ``validation``). No business logic is duplicated: the web routes
are a thin, secure presentation layer over :class:`~elecshop.services`.

Run it with::

    python -m elecshop.web          # or: python -m elecshop --serve
    elecshop-web                    # console-script shortcut
"""

from __future__ import annotations

from .app import create_app

__all__ = ["create_app"]
