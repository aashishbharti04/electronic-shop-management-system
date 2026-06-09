"""Database connectivity and schema management.

Provides a thin wrapper around ``mysql-connector-python`` that:

* opens connections from :class:`~elecshop.config.DatabaseConfig`,
* exposes context managers so connections/cursors are always closed,
* creates the schema and seeds demo data idempotently.

All application queries elsewhere use parameterised statements (``%s``) — the
original project concatenated user input straight into SQL, which is a classic
injection vulnerability.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING

from .config import DatabaseConfig

if TYPE_CHECKING:  # pragma: no cover - typing only
    from mysql.connector.abstracts import (
        MySQLConnectionAbstract,
        MySQLCursorAbstract,
    )


class DatabaseError(RuntimeError):
    """Raised when the database cannot be reached or a query fails."""


def _connector():
    try:
        import mysql.connector as connector
    except ModuleNotFoundError as exc:  # pragma: no cover
        raise DatabaseError(
            "mysql-connector-python is not installed. Run " "'pip install -r requirements.txt'."
        ) from exc
    return connector


@contextmanager
def connect(
    config: DatabaseConfig, *, with_database: bool = True
) -> Iterator[MySQLConnectionAbstract]:
    """Yield a live connection, guaranteeing it is closed afterwards."""
    connector = _connector()
    params = config.db_params() if with_database else config.server_params()
    try:
        conn = connector.connect(**params)
    except Exception as exc:  # connector raises a family of errors
        raise DatabaseError(f"Could not connect to MySQL: {exc}") from exc
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def cursor(
    conn: MySQLConnectionAbstract, *, commit: bool = False, dictionary: bool = False
) -> Iterator[MySQLCursorAbstract]:
    """Yield a cursor, committing on success when requested."""
    cur = conn.cursor(dictionary=dictionary)
    try:
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


# --- Schema -----------------------------------------------------------------

SCHEMA_STATEMENTS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS employees (
        emp_code      INT          NOT NULL PRIMARY KEY,
        emp_name      VARCHAR(50)  NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        purchased     BIGINT       NOT NULL DEFAULT 0,
        created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS users (
        user_code     INT          NOT NULL PRIMARY KEY,
        user_name     VARCHAR(50)  NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        city          VARCHAR(50)  NOT NULL,
        phone         BIGINT       NOT NULL,
        created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
        product_no INT            NOT NULL PRIMARY KEY,
        name       VARCHAR(80)    NOT NULL,
        stock      INT            NOT NULL DEFAULT 0,
        price      DECIMAL(12, 2) NOT NULL DEFAULT 0,
        created_at TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
)

# Same demo catalogue the original ``products.py`` seeded.
SEED_PRODUCTS: tuple[tuple[str, int, int, int], ...] = (
    ("Switch", 123456, 81, 50),
    ("Mouse", 456789, 45, 650),
    ("Water motor", 623455, 20, 15000),
    ("Hammer", 645124, 198, 250),
    ("Screw", 645224, 4000, 15),
    ("Wire (per m)", 647123, 100, 200),
    ("Switch board", 647124, 200, 150),
    ("Land motor", 698655, 25, 10000),
)


def create_database(config: DatabaseConfig) -> None:
    """Create the application database if it does not already exist."""
    with connect(config, with_database=False) as conn, cursor(conn, commit=True) as cur:
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{config.database}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )


def create_schema(config: DatabaseConfig) -> None:
    """Create all tables idempotently."""
    with connect(config) as conn, cursor(conn, commit=True) as cur:
        for statement in SCHEMA_STATEMENTS:
            cur.execute(statement)


def seed_products(config: DatabaseConfig) -> int:
    """Insert demo products that are not present yet. Returns rows inserted."""
    inserted = 0
    with connect(config) as conn, cursor(conn, commit=True) as cur:
        for name, product_no, stock, price in SEED_PRODUCTS:
            cur.execute(
                "INSERT IGNORE INTO products (product_no, name, stock, price) "
                "VALUES (%s, %s, %s, %s)",
                (product_no, name, stock, price),
            )
            inserted += cur.rowcount
    return inserted


def initialise(config: DatabaseConfig, *, seed: bool = True) -> int:
    """Full one-shot setup: database, schema and (optionally) demo data."""
    create_database(config)
    create_schema(config)
    return seed_products(config) if seed else 0
