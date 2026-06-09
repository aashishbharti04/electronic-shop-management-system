"""Request-scoped dependencies, session, CSRF, flash and rendering helpers.

Everything the routes need that is *not* business logic lives here:

* :func:`get_services` — builds the service layer over a **per-request** MySQL
  connection. Tests override this dependency with in-memory fakes, so the whole
  web app is testable without a database (exactly like the CLI test suite).
* session login state, server-side **flash messages** and **CSRF** tokens.
* :func:`render` — a thin wrapper around Jinja2 that injects the common context
  (current user, theme, flashes, CSRF token, branding) into every page.
"""

from __future__ import annotations

import hmac
import secrets
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates

from ..config import AppConfig
from ..db import connect
from ..repositories import EmployeeRepository, ProductRepository, UserRepository
from ..services import AuthService, InventoryService, SalesService
from ..ui.components import CONTACT_EMAIL, COPYRIGHT_HOLDER, SOCIALS

_TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))


# --- service container ------------------------------------------------------


@dataclass(slots=True)
class Services:
    """Everything a request needs from the domain layer."""

    auth: AuthService
    inventory: InventoryService
    sales: SalesService
    employees: EmployeeRepository


def build_services(conn) -> Services:
    """Wire the service layer over an open connection (real or fake)."""
    return Services(
        auth=AuthService(UserRepository(conn), EmployeeRepository(conn)),
        inventory=InventoryService(ProductRepository(conn)),
        sales=SalesService(ProductRepository(conn)),
        employees=EmployeeRepository(conn),
    )


def get_services(request: Request) -> Iterator[Services]:
    """FastAPI dependency yielding services over a fresh, auto-closed connection.

    Tests override this with a fake-backed container, so no MySQL is required.
    """
    config: AppConfig = request.app.state.config
    with connect(config.database) as conn:
        yield build_services(conn)


# --- session / identity -----------------------------------------------------


@dataclass(frozen=True, slots=True)
class Identity:
    role: str  # "user" | "employee"
    code: int
    name: str

    @property
    def is_employee(self) -> bool:
        return self.role == "employee"


def login_session(request: Request, identity: Identity) -> None:
    request.session["uid"] = {"role": identity.role, "code": identity.code, "name": identity.name}


def logout_session(request: Request) -> None:
    request.session.pop("uid", None)


def current_identity(request: Request) -> Identity | None:
    data = request.session.get("uid")
    if not data:
        return None
    return Identity(role=data["role"], code=int(data["code"]), name=data["name"])


# --- flash messages ---------------------------------------------------------


def flash(request: Request, message: str, category: str = "success") -> None:
    """Queue a one-shot message shown on the next rendered page."""
    request.session.setdefault("_flashes", []).append({"category": category, "message": message})


def pop_flashes(request: Request) -> list[dict[str, str]]:
    return request.session.pop("_flashes", [])


# --- CSRF -------------------------------------------------------------------


def csrf_token(request: Request) -> str:
    """Return the session CSRF token, generating one on first use."""
    token = request.session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["_csrf"] = token
    return token


def verify_csrf(request: Request, submitted: str | None) -> bool:
    expected = request.session.get("_csrf")
    return bool(expected) and bool(submitted) and hmac.compare_digest(expected, submitted)


def verify_admin_secret(request: Request, submitted: str) -> bool:
    """Constant-time check of an admin secret against the configured value."""
    config: AppConfig = request.app.state.config
    return hmac.compare_digest(submitted, config.admin_secret)


# --- rendering --------------------------------------------------------------


def render(request: Request, template: str, *, status_code: int = 200, **context):
    """Render ``template`` with the shared context injected.

    Common values (branding, theme, current user, flashes, CSRF token) are added
    automatically so individual routes stay focused on page-specific data.
    """
    config: AppConfig = request.app.state.config
    theme = request.cookies.get("theme") or config.theme
    base = {
        "request": request,
        "user": current_identity(request),
        "theme": "light" if theme == "light" else "dark",
        "flashes": pop_flashes(request),
        "csrf_token": csrf_token(request),
        "shop_name": config.shop_name,
        "currency": config.currency,
        "app_name": request.app.state.app_name,
        "version": request.app.state.version,
        "contact_email": CONTACT_EMAIL,
        "socials": SOCIALS,
        "copyright_holder": COPYRIGHT_HOLDER,
    }
    base.update(context)
    # Current Starlette signature: (request, name, context, ...).
    return templates.TemplateResponse(request, template, base, status_code=status_code)
