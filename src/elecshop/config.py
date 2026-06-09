"""Application configuration.

All sensitive and environment-specific values are loaded from environment
variables (optionally via a local ``.env`` file). Nothing secret is ever
hard-coded in source — see ``.env.example`` for the full list of settings.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:  # python-dotenv is optional; the app still runs with real env vars.
    from dotenv import load_dotenv

    load_dotenv()
except ModuleNotFoundError:  # pragma: no cover - exercised only without dep
    pass


def _get_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """Connection settings for the MySQL backend."""

    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "3306"))
    user: str = os.getenv("DB_USER", "root")
    password: str = os.getenv("DB_PASSWORD", "")
    database: str = os.getenv("DB_NAME", "electronics")

    def server_params(self) -> dict[str, object]:
        """Connection params WITHOUT a database (used to create the schema)."""
        return {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
        }

    def db_params(self) -> dict[str, object]:
        """Connection params bound to the application database."""
        return {**self.server_params(), "database": self.database}


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Top-level application settings."""

    database: DatabaseConfig
    # Admin secret guarding privileged stock operations. Defaults to a value
    # ONLY so the app boots out-of-the-box for learners — override in .env.
    admin_secret: str = os.getenv("ADMIN_SECRET", "change-me")
    theme: str = os.getenv("ELECSHOP_THEME", "dark").lower()
    shop_name: str = os.getenv("SHOP_NAME", "SSA Electronics")
    currency: str = os.getenv("CURRENCY", "Rs")
    debug: bool = _get_bool("DEBUG", False)
    # Web frontend settings (only used by `elecshop.web`).
    # An empty session_secret means "generate an ephemeral one" — fine for local
    # dev, but ALWAYS set a stable SESSION_SECRET in production (see .env.example).
    session_secret: str = os.getenv("SESSION_SECRET", "")
    session_https_only: bool = _get_bool("SESSION_HTTPS", False)
    web_host: str = os.getenv("WEB_HOST", "127.0.0.1")
    web_port: int = int(os.getenv("WEB_PORT", "8000"))

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]


def load_config() -> AppConfig:
    """Build the application config from the current environment."""
    return AppConfig(database=DatabaseConfig())
