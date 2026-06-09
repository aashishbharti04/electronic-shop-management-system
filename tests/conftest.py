"""Shared in-memory fakes so service tests run without a live MySQL server."""

from __future__ import annotations

import pytest

from elecshop.models import Employee, Product, User


class FakeProductRepository:
    def __init__(self, products=None):
        self._products = {p.product_no: p for p in (products or [])}

    def all(self):
        return list(self._products.values())

    def get(self, product_no):
        return self._products.get(product_no)

    def exists(self, product_no):
        return product_no in self._products

    def create(self, product):
        self._products[product.product_no] = product

    def adjust_stock(self, product_no, delta):
        product = self._products[product_no]
        new_stock = product.stock + delta
        if new_stock < 0:
            raise ValueError("Insufficient stock or product not found.")
        self._products[product_no] = Product(
            product.product_no, product.name, new_stock, product.price
        )
        return new_stock


class FakeUserRepository:
    def __init__(self):
        self._rows: dict[int, tuple[User, str]] = {}

    def exists(self, code):
        return code in self._rows

    def get_hash(self, code):
        row = self._rows.get(code)
        return row[1] if row else None

    def get(self, code):
        row = self._rows.get(code)
        return row[0] if row else None

    def create(self, user, password_hash):
        self._rows[user.user_code] = (user, password_hash)

    def delete(self, code):
        return self._rows.pop(code, None) is not None


class FakeEmployeeRepository:
    def __init__(self):
        self._rows: dict[int, tuple[Employee, str]] = {}

    def exists(self, code):
        return code in self._rows

    def get_hash(self, code):
        row = self._rows.get(code)
        return row[1] if row else None

    def get(self, code):
        row = self._rows.get(code)
        return row[0] if row else None

    def create(self, employee, password_hash):
        self._rows[employee.emp_code] = (employee, password_hash)

    def delete(self, code):
        return self._rows.pop(code, None) is not None

    def add_purchase(self, code, amount):
        employee, h = self._rows[code]
        self._rows[code] = (
            Employee(employee.emp_code, employee.name, employee.purchased + amount),
            h,
        )


@pytest.fixture
def sample_products():
    return [
        Product(123456, "Switch", 81, 50.0),
        Product(456789, "Mouse", 2, 650.0),
    ]
