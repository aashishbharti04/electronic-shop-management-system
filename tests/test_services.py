"""Service-layer tests using in-memory fake repositories."""

from __future__ import annotations

import pytest

from conftest import (
    FakeEmployeeRepository,
    FakeProductRepository,
    FakeUserRepository,
)
from elecshop.services import (
    AuthError,
    AuthService,
    InventoryError,
    InventoryService,
    SalesError,
    SalesService,
)

# --- Sales ------------------------------------------------------------------


def test_purchase_decrements_stock(sample_products):
    repo = FakeProductRepository(sample_products)
    sales = SalesService(repo)
    receipt = sales.purchase(123456, 10)
    assert receipt.total == 500.0
    assert receipt.remaining_stock == 71
    assert repo.get(123456).stock == 71


def test_purchase_more_than_stock_fails(sample_products):
    sales = SalesService(FakeProductRepository(sample_products))
    with pytest.raises(SalesError):
        sales.purchase(456789, 5)  # only 2 in stock


def test_purchase_unknown_product(sample_products):
    sales = SalesService(FakeProductRepository(sample_products))
    with pytest.raises(SalesError):
        sales.purchase(999999, 1)


def test_quote_does_not_mutate(sample_products):
    repo = FakeProductRepository(sample_products)
    SalesService(repo).quote(123456, 3)
    assert repo.get(123456).stock == 81


# --- Inventory --------------------------------------------------------------


def test_add_stock(sample_products):
    inv = InventoryService(FakeProductRepository(sample_products))
    assert inv.add_stock(123456, 19) == 100


def test_add_duplicate_product(sample_products):
    inv = InventoryService(FakeProductRepository(sample_products))
    with pytest.raises(InventoryError):
        inv.add_product(123456, "Dup", 1, 1.0)


# --- Auth -------------------------------------------------------------------


def _auth():
    return AuthService(FakeUserRepository(), FakeEmployeeRepository())


def test_register_and_login_user():
    auth = _auth()
    auth.register_user(1234, "Vijay", "Chennai", 9876543210, "password1")
    user = auth.login_user(1234, "password1")
    assert user.name == "Vijay"


def test_login_wrong_password():
    auth = _auth()
    auth.register_user(1234, "Vijay", "Chennai", 9876543210, "password1")
    with pytest.raises(AuthError):
        auth.login_user(1234, "wrongpass")


def test_duplicate_user_code():
    auth = _auth()
    auth.register_user(1234, "Vijay", "Chennai", 9876543210, "password1")
    with pytest.raises(AuthError):
        auth.register_user(1234, "Other", "Delhi", 9000000000, "password2")


def test_employee_register_login_and_purchase_count():
    users, emps = FakeUserRepository(), FakeEmployeeRepository()
    auth = AuthService(users, emps)
    auth.register_employee(4321, "Asur", "password1")
    assert auth.login_employee(4321, "password1").name == "Asur"
    emps.add_purchase(4321, 5)
    assert auth.get_employee(4321).purchased == 5
