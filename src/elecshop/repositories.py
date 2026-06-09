"""Data-access layer.

Repositories translate between domain models and database rows. Every query is
parameterised, eliminating the SQL-injection surface of the original code. Each
repository takes an open connection so the service layer controls transaction
scope.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .db import cursor
from .models import Employee, Product, User

if TYPE_CHECKING:  # pragma: no cover
    from mysql.connector.abstracts import MySQLConnectionAbstract


class UserRepository:
    def __init__(self, conn: MySQLConnectionAbstract) -> None:
        self._conn = conn

    def exists(self, user_code: int) -> bool:
        with cursor(self._conn) as cur:
            cur.execute("SELECT 1 FROM users WHERE user_code = %s", (user_code,))
            return cur.fetchone() is not None

    def get_hash(self, user_code: int) -> str | None:
        with cursor(self._conn) as cur:
            cur.execute("SELECT password_hash FROM users WHERE user_code = %s", (user_code,))
            row = cur.fetchone()
            return row[0] if row else None

    def get(self, user_code: int) -> User | None:
        with cursor(self._conn) as cur:
            cur.execute(
                "SELECT user_code, user_name, city, phone FROM users " "WHERE user_code = %s",
                (user_code,),
            )
            row = cur.fetchone()
            return User(*row) if row else None

    def create(self, user: User, password_hash: str) -> None:
        with cursor(self._conn, commit=True) as cur:
            cur.execute(
                "INSERT INTO users (user_code, user_name, password_hash, city, phone) "
                "VALUES (%s, %s, %s, %s, %s)",
                (user.user_code, user.name, password_hash, user.city, user.phone),
            )

    def delete(self, user_code: int) -> bool:
        with cursor(self._conn, commit=True) as cur:
            cur.execute("DELETE FROM users WHERE user_code = %s", (user_code,))
            return cur.rowcount > 0


class EmployeeRepository:
    def __init__(self, conn: MySQLConnectionAbstract) -> None:
        self._conn = conn

    def exists(self, emp_code: int) -> bool:
        with cursor(self._conn) as cur:
            cur.execute("SELECT 1 FROM employees WHERE emp_code = %s", (emp_code,))
            return cur.fetchone() is not None

    def get_hash(self, emp_code: int) -> str | None:
        with cursor(self._conn) as cur:
            cur.execute("SELECT password_hash FROM employees WHERE emp_code = %s", (emp_code,))
            row = cur.fetchone()
            return row[0] if row else None

    def get(self, emp_code: int) -> Employee | None:
        with cursor(self._conn) as cur:
            cur.execute(
                "SELECT emp_code, emp_name, purchased FROM employees " "WHERE emp_code = %s",
                (emp_code,),
            )
            row = cur.fetchone()
            return Employee(*row) if row else None

    def create(self, employee: Employee, password_hash: str) -> None:
        with cursor(self._conn, commit=True) as cur:
            cur.execute(
                "INSERT INTO employees (emp_code, emp_name, password_hash, purchased) "
                "VALUES (%s, %s, %s, %s)",
                (employee.emp_code, employee.name, password_hash, employee.purchased),
            )

    def delete(self, emp_code: int) -> bool:
        with cursor(self._conn, commit=True) as cur:
            cur.execute("DELETE FROM employees WHERE emp_code = %s", (emp_code,))
            return cur.rowcount > 0

    def add_purchase(self, emp_code: int, amount: int) -> None:
        with cursor(self._conn, commit=True) as cur:
            cur.execute(
                "UPDATE employees SET purchased = purchased + %s WHERE emp_code = %s",
                (amount, emp_code),
            )


class ProductRepository:
    def __init__(self, conn: MySQLConnectionAbstract) -> None:
        self._conn = conn

    def all(self) -> list[Product]:
        with cursor(self._conn) as cur:
            cur.execute("SELECT product_no, name, stock, price FROM products ORDER BY name")
            return [Product(r[0], r[1], int(r[2]), float(r[3])) for r in cur.fetchall()]

    def get(self, product_no: int) -> Product | None:
        with cursor(self._conn) as cur:
            cur.execute(
                "SELECT product_no, name, stock, price FROM products " "WHERE product_no = %s",
                (product_no,),
            )
            row = cur.fetchone()
            if not row:
                return None
            return Product(row[0], row[1], int(row[2]), float(row[3]))

    def exists(self, product_no: int) -> bool:
        return self.get(product_no) is not None

    def create(self, product: Product) -> None:
        with cursor(self._conn, commit=True) as cur:
            cur.execute(
                "INSERT INTO products (product_no, name, stock, price) " "VALUES (%s, %s, %s, %s)",
                (product.product_no, product.name, product.stock, product.price),
            )

    def adjust_stock(self, product_no: int, delta: int) -> int:
        """Apply a relative stock change; returns the new stock level."""
        with cursor(self._conn, commit=True) as cur:
            cur.execute(
                "UPDATE products SET stock = stock + %s "
                "WHERE product_no = %s AND stock + %s >= 0",
                (delta, product_no, delta),
            )
            if cur.rowcount == 0:
                raise ValueError("Insufficient stock or product not found.")
            cur.execute("SELECT stock FROM products WHERE product_no = %s", (product_no,))
            return int(cur.fetchone()[0])
