#!/usr/bin/env python
"""Convenience wrapper to initialise the database.

Equivalent to ``python -m elecshop --init-db``. Kept as a standalone script for
users who prefer running a file directly (mirrors the old workflow of running
``database creation.py`` / ``table.py`` / ``products.py``, but in one step).
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from elecshop.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(["--init-db"]))
