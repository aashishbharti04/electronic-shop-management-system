"""FastAPI application factory and middleware.

Wires together the routers, session handling, static assets and a few security
defaults (CSRF is enforced per-form in the routes; this module adds session
cookies, security headers and friendly error pages).
"""

from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .. import APP_NAME, __version__
from ..config import AppConfig, load_config
from ..services import AuthError, InventoryError, SalesError
from .deps import render
from .routes import auth, shop, stock

_STATIC_DIR = Path(__file__).parent / "static"

# A tight Content-Security-Policy: everything is same-origin, no external CDNs,
# no inline scripts. Inline styles are allowed only for small per-element
# helpers (e.g. progress widths); all real CSS lives in a static file.
_CSP = (
    "default-src 'self'; "
    "img-src 'self' data:; "
    "style-src 'self' 'unsafe-inline'; "
    "script-src 'self'; "
    "form-action 'self'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)
_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": _CSP,
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}


def create_app(config: AppConfig | None = None) -> FastAPI:
    """Build and return the configured FastAPI application."""
    config = config or load_config()

    app = FastAPI(title=APP_NAME, version=__version__, docs_url=None, redoc_url=None)
    app.state.config = config
    app.state.app_name = APP_NAME
    app.state.version = __version__

    secret = config.session_secret or secrets.token_urlsafe(48)
    app.add_middleware(
        SessionMiddleware,
        secret_key=secret,
        same_site="lax",
        https_only=config.session_https_only,
        max_age=60 * 60 * 8,  # 8-hour sessions
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        for header, value in _SECURITY_HEADERS.items():
            response.headers.setdefault(header, value)
        return response

    if _STATIC_DIR.is_dir():
        app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")

    app.include_router(shop.router)
    app.include_router(auth.router)
    app.include_router(stock.router)

    _register_error_handlers(app)
    return app


def _register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(InventoryError)
    async def _inventory_not_found(request: Request, exc: InventoryError):
        # Inventory lookups that fail are almost always "no such product".
        return render(request, "error.html", status_code=404, code=404, message=str(exc))

    @app.exception_handler(AuthError)
    async def _auth_error(request: Request, exc: AuthError):
        return render(request, "error.html", status_code=400, code=400, message=str(exc))

    @app.exception_handler(SalesError)
    async def _sales_error(request: Request, exc: SalesError):
        return render(request, "error.html", status_code=400, code=400, message=str(exc))

    @app.exception_handler(HTTPException)
    async def _http_error(request: Request, exc: HTTPException):
        message = exc.detail if isinstance(exc.detail, str) else "Something went wrong."
        if exc.status_code == 404:
            message = "The page you’re looking for doesn’t exist."
        return render(
            request,
            "error.html",
            status_code=exc.status_code,
            code=exc.status_code,
            message=message,
        )
