"""SSA Electronic Shop Management System.

A secure, modular, terminal-based inventory and sales manager backed by MySQL.

The original project was a single-file procedural script with SQL-injection
holes and plaintext passwords. This package is a clean, layered rewrite that
preserves every original feature while adding security, validation and a
premium terminal UI.
"""

from __future__ import annotations

__all__ = ["__version__", "APP_NAME"]

__version__ = "2.0.0"
APP_NAME = "SSA Electronic Shop Management System"
