"""Run the web frontend with uvicorn: ``python -m elecshop.web``."""

from __future__ import annotations

from .server import main

if __name__ == "__main__":  # pragma: no cover
    main()
