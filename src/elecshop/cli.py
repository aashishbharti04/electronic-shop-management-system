"""Command-line entry point.

Usage::

    python -m elecshop            # launch the interactive app
    python -m elecshop --init-db  # create the database, schema and demo data
    python -m elecshop --version

The original project required manually running four separate scripts in order
(``database creation`` -> ``table`` -> ``products`` -> ``elecshop``). This single
entry point replaces all of that.
"""

from __future__ import annotations

import argparse
import sys

from . import APP_NAME, __version__
from .config import load_config
from .db import DatabaseError, connect, initialise
from .ui import components as ui
from .ui.console import build_console, get_theme


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="elecshop", description=APP_NAME)
    parser.add_argument(
        "--init-db",
        action="store_true",
        help="Create the database, schema and demo products, then exit.",
    )
    parser.add_argument(
        "--no-seed", action="store_true", help="With --init-db, skip inserting demo products."
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Launch the web frontend (FastAPI) instead of the terminal app.",
    )
    parser.add_argument(
        "--host", default=None, help="Web host to bind (with --serve). Default: 127.0.0.1."
    )
    parser.add_argument(
        "--port", type=int, default=None, help="Web port (with --serve). Default: 8000."
    )
    parser.add_argument(
        "--reload", action="store_true", help="With --serve, enable auto-reload (development)."
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = load_config()
    console = build_console(get_theme(config.theme))

    if args.init_db:
        try:
            with ui.loading(console, "Initialising database"):
                inserted = initialise(config.database, seed=not args.no_seed)
        except DatabaseError as exc:
            ui.error_state(console, str(exc))
            return 1
        ui.success_state(
            console,
            f"Database ready. {inserted} demo product(s) inserted.",
        )
        return 0

    if args.serve:
        from .web.server import serve  # imported lazily so the CLI needs no web deps

        serve(
            host=args.host or config.web_host,
            port=args.port or config.web_port,
            reload=args.reload,
        )
        return 0

    from .app import Application  # imported lazily so --version needs no DB driver

    try:
        with connect(config.database) as conn:
            Application(config, console, conn).run()
    except DatabaseError as exc:
        ui.error_state(console, str(exc))
        ui.warn_state(console, "Run 'python -m elecshop --init-db' first.")
        return 1
    except KeyboardInterrupt:
        console.print("\n[muted]Interrupted. Goodbye![/]")
        return 130
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
