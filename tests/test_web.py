"""Web frontend tests.

These exercise the FastAPI routes through Starlette's TestClient with the
database dependency replaced by the same in-memory fakes used for the service
tests — so the whole web layer is verified **without a running MySQL server**,
covering rendering, auth/session, CSRF and admin-secret gating.
"""

from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from conftest import FakeEmployeeRepository, FakeProductRepository, FakeUserRepository
from elecshop.config import AppConfig, DatabaseConfig
from elecshop.models import Product, User
from elecshop.security import hash_password
from elecshop.services import AuthService, InventoryService, SalesService
from elecshop.web.app import create_app
from elecshop.web.deps import Services, get_services

_CSRF_RE = re.compile(r'name="csrf_token" value="([^"]+)"')
ADMIN_SECRET = "admin-xyz"


def make_client(products=None, seed_user=False):
    products_repo = FakeProductRepository(products or [])
    users_repo = FakeUserRepository()
    emps_repo = FakeEmployeeRepository()
    if seed_user:
        users_repo.create(User(1234, "Asha", "Pune", 9876543210), hash_password("password123"))

    config = AppConfig(
        database=DatabaseConfig(),
        admin_secret=ADMIN_SECRET,
        session_secret="test-session-secret",
    )
    app = create_app(config)

    def _override():
        yield Services(
            auth=AuthService(users_repo, emps_repo),
            inventory=InventoryService(products_repo),
            sales=SalesService(products_repo),
            employees=emps_repo,
        )

    app.dependency_overrides[get_services] = _override
    return TestClient(app), products_repo, users_repo, emps_repo


def csrf_from(client: TestClient, path: str) -> str:
    """Visit a page to obtain a session cookie + its embedded CSRF token."""
    match = _CSRF_RE.search(client.get(path).text)
    assert match, f"no CSRF token rendered on {path}"
    return match.group(1)


@pytest.fixture
def sample():
    return [Product(123456, "Switch", 81, 50.0), Product(456789, "Mouse", 2, 650.0)]


# --- rendering --------------------------------------------------------------


def test_catalogue_lists_products(sample):
    client, *_ = make_client(sample)
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Switch" in resp.text and "Mouse" in resp.text


def test_catalogue_empty_state():
    client, *_ = make_client([])
    resp = client.get("/")
    assert "catalogue is empty" in resp.text.lower()


def test_search_filters_products(sample):
    client, *_ = make_client(sample)
    resp = client.get("/", params={"q": "mouse"})
    # Assert on product links, not raw text ("Switch" also appears in the
    # theme-toggle button label).
    assert "/product/456789" in resp.text
    assert "/product/123456" not in resp.text


def test_unknown_product_returns_404(sample):
    client, *_ = make_client(sample)
    resp = client.get("/product/999999")
    assert resp.status_code == 404
    assert "not found" in resp.text.lower()


def test_security_headers_present(sample):
    client, *_ = make_client(sample)
    headers = client.get("/").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert "content-security-policy" in headers


# --- auth / session ---------------------------------------------------------


def test_purchase_requires_login(sample):
    client, *_ = make_client(sample)
    token = csrf_from(client, "/product/123456")
    resp = client.post(
        "/purchase/123456",
        data={"quantity": "1", "csrf_token": token},
        follow_redirects=False,
    )
    assert resp.status_code == 303
    assert "/login" in resp.headers["location"]


def test_login_rejects_bad_csrf():
    client, *_ = make_client(seed_user=True)
    client.get("/login")  # establish a session
    resp = client.post(
        "/login",
        data={"role": "user", "code": "1234", "password": "password123", "csrf_token": "bogus"},
    )
    assert "expired" in resp.text.lower()  # rejected, re-rendered with error


def test_login_success_and_account_access():
    client, *_ = make_client(seed_user=True)
    token = csrf_from(client, "/login")
    resp = client.post(
        "/login",
        data={"role": "user", "code": "1234", "password": "password123", "csrf_token": token},
        follow_redirects=False,
    )
    assert resp.status_code == 303
    account = client.get("/account")
    assert account.status_code == 200
    assert "Asha" in account.text


def test_login_wrong_password_shows_error():
    client, *_ = make_client(seed_user=True)
    token = csrf_from(client, "/login")
    resp = client.post(
        "/login",
        data={"role": "user", "code": "1234", "password": "wrongpass1", "csrf_token": token},
    )
    assert "invalid" in resp.text.lower()


def test_register_then_login_flow():
    client, _p, users_repo, _e = make_client([])
    token = csrf_from(client, "/register")
    resp = client.post(
        "/register",
        data={
            "role": "user",
            "code": "4321",
            "name": "Ravi",
            "city": "Delhi",
            "phone": "9998887776",
            "password": "secretpw1",
            "confirm": "secretpw1",
            "csrf_token": token,
        },
        follow_redirects=False,
    )
    assert resp.status_code == 303
    assert users_repo.exists(4321)


# --- purchase + stock -------------------------------------------------------


def _login(client):
    token = csrf_from(client, "/login")
    client.post(
        "/login",
        data={"role": "user", "code": "1234", "password": "password123", "csrf_token": token},
    )


def test_purchase_decrements_stock(sample):
    client, products_repo, *_ = make_client(sample, seed_user=True)
    _login(client)
    token = csrf_from(client, "/product/456789")
    client.post("/purchase/456789", data={"quantity": "2", "csrf_token": token})
    assert products_repo.get(456789).stock == 0


def test_add_product_requires_admin_secret(sample):
    client, products_repo, *_ = make_client(sample, seed_user=True)
    _login(client)
    token = csrf_from(client, "/stock")

    client.post(
        "/stock/new",
        data={
            "product_no": "111222",
            "name": "Cable",
            "stock": "10",
            "price": "5.00",
            "admin_secret": "wrong",
            "csrf_token": token,
        },
    )
    assert not products_repo.exists(111222)

    client.post(
        "/stock/new",
        data={
            "product_no": "111222",
            "name": "Cable",
            "stock": "10",
            "price": "5.00",
            "admin_secret": ADMIN_SECRET,
            "csrf_token": token,
        },
    )
    assert products_repo.exists(111222)


def test_theme_toggle_sets_cookie():
    client, *_ = make_client([])
    token = csrf_from(client, "/")
    resp = client.post(
        "/theme",
        data={"theme": "light", "next": "/", "csrf_token": token},
        follow_redirects=False,
    )
    assert resp.status_code == 303
    assert "theme=light" in resp.headers.get("set-cookie", "")
