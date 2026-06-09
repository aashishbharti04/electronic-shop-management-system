"""Authentication and account management: login, register, logout, account."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from ...services import AuthError
from ...validation import (
    ValidationError,
    validate_code,
    validate_name,
    validate_password,
    validate_phone,
)
from ..deps import (
    Identity,
    Services,
    current_identity,
    flash,
    get_services,
    login_session,
    logout_session,
    render,
    verify_admin_secret,
    verify_csrf,
)

router = APIRouter()


def _safe_next(value: str) -> str:
    """Only allow same-site relative redirects (open-redirect guard)."""
    return value if value.startswith("/") and not value.startswith("//") else "/"


# --- login ------------------------------------------------------------------


@router.get("/login")
def login_form(request: Request, next: str = "/"):
    if current_identity(request):
        return RedirectResponse("/", status_code=303)
    return render(request, "login.html", next=_safe_next(next), role="user")


@router.post("/login")
def login_submit(
    request: Request,
    role: str = Form("user"),
    code: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(...),
    next: str = Form("/"),
    services: Services = Depends(get_services),
):
    target = _safe_next(next)
    if not verify_csrf(request, csrf_token):
        return render(
            request, "login.html", role=role, next=target, error="Session expired — try again."
        )
    field = "Employee code" if role == "employee" else "User code"
    try:
        account_code = validate_code(code, field=field, digits=4)
        validate_password(password)
        if role == "employee":
            account = services.auth.login_employee(account_code, password)
            identity = Identity("employee", account.emp_code, account.name)
        else:
            account = services.auth.login_user(account_code, password)
            identity = Identity("user", account.user_code, account.name)
    except (ValidationError, AuthError) as exc:
        return render(request, "login.html", role=role, next=target, code=code, error=str(exc))

    login_session(request, identity)
    flash(request, f"Welcome back, {identity.name}!", "success")
    return RedirectResponse(target, status_code=303)


# --- register ---------------------------------------------------------------


@router.get("/register")
def register_form(request: Request):
    if current_identity(request):
        return RedirectResponse("/", status_code=303)
    return render(request, "register.html", role="user", values={})


@router.post("/register")
def register_submit(
    request: Request,
    role: str = Form("user"),
    code: str = Form(...),
    name: str = Form(...),
    password: str = Form(...),
    confirm: str = Form(...),
    csrf_token: str = Form(...),
    city: str = Form(""),
    phone: str = Form(""),
    admin_secret: str = Form(""),
    services: Services = Depends(get_services),
):
    values = {"code": code, "name": name, "city": city, "phone": phone}

    def fail(message: str):
        return render(request, "register.html", role=role, values=values, error=message)

    if not verify_csrf(request, csrf_token):
        return fail("Session expired — please try again.")
    if password != confirm:
        return fail("Passwords do not match.")
    try:
        validate_password(password)
        clean_name = validate_name(name)
        if role == "employee":
            if not verify_admin_secret(request, admin_secret):
                return fail("Admin secret is incorrect.")
            emp_code = validate_code(code, field="Employee code", digits=4)
            services.auth.register_employee(emp_code, clean_name, password)
        else:
            user_code = validate_code(code, field="User code", digits=4)
            clean_city = validate_name(city, field="City")
            clean_phone = validate_phone(phone)
            services.auth.register_user(user_code, clean_name, clean_city, clean_phone, password)
    except (ValidationError, AuthError) as exc:
        return fail(str(exc))

    flash(request, "Account created — please sign in.", "success")
    return RedirectResponse("/login", status_code=303)


# --- logout -----------------------------------------------------------------


@router.post("/logout")
def logout(request: Request, csrf_token: str = Form(...)):
    if verify_csrf(request, csrf_token):
        logout_session(request)
        flash(request, "You have been signed out.", "success")
    return RedirectResponse("/", status_code=303)


# --- account ----------------------------------------------------------------


@router.get("/account")
def account(request: Request, services: Services = Depends(get_services)):
    identity = current_identity(request)
    if identity is None:
        return RedirectResponse("/login?next=/account", status_code=303)
    if identity.is_employee:
        record = services.auth.get_employee(identity.code)
        details = [
            ("Employee code", record.emp_code),
            ("Name", record.name),
            ("Units purchased", record.purchased),
        ]
    else:
        record = services.auth.get_user(identity.code)
        details = [
            ("User code", record.user_code),
            ("Name", record.name),
            ("City", record.city),
            ("Phone", record.phone),
        ]
    return render(request, "account.html", details=details, identity=identity)


@router.post("/account/delete")
def delete_account(
    request: Request,
    csrf_token: str = Form(...),
    services: Services = Depends(get_services),
):
    identity = current_identity(request)
    if identity is None:
        return RedirectResponse("/login", status_code=303)
    if not verify_csrf(request, csrf_token):
        flash(request, "Session expired — please try again.", "error")
        return RedirectResponse("/account", status_code=303)
    try:
        if identity.is_employee:
            services.auth.delete_employee(identity.code)
        else:
            services.auth.delete_user(identity.code)
    except AuthError as exc:
        flash(request, str(exc), "error")
        return RedirectResponse("/account", status_code=303)

    logout_session(request)
    flash(request, "Your account has been permanently deleted.", "success")
    return RedirectResponse("/", status_code=303)
