"""Reusable input validators.

Each validator raises :class:`ValidationError` with a human-friendly message on
bad input. The UI layer catches these to re-prompt instead of crashing — the
original code crashed with a raw ``ValueError`` on any non-numeric entry.
"""

from __future__ import annotations

import re

PASSWORD_MIN_LENGTH = 8
PHONE_RE = re.compile(r"^\d{7,15}$")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,49}$")


class ValidationError(ValueError):
    """Raised when user input fails a validation rule."""


def validate_int(
    value: str, *, field: str, minimum: int | None = None, maximum: int | None = None
) -> int:
    value = value.strip()
    if not value.lstrip("-").isdigit():
        raise ValidationError(f"{field} must be a whole number.")
    number = int(value)
    if minimum is not None and number < minimum:
        raise ValidationError(f"{field} must be at least {minimum}.")
    if maximum is not None and number > maximum:
        raise ValidationError(f"{field} must be at most {maximum}.")
    return number


def validate_code(value: str, *, field: str, digits: int) -> int:
    """Validate a fixed-width numeric code (employee/user/product codes)."""
    value = value.strip()
    if not value.isdigit() or len(value) != digits:
        raise ValidationError(f"{field} must be exactly {digits} digits.")
    return int(value)


def validate_name(value: str, *, field: str = "Name") -> str:
    value = value.strip()
    if not NAME_RE.match(value):
        raise ValidationError(f"{field} must be 2-50 letters (spaces, ', -, . allowed).")
    return value


def validate_password(value: str) -> str:
    if len(value) < PASSWORD_MIN_LENGTH:
        raise ValidationError(f"Password must be at least {PASSWORD_MIN_LENGTH} characters.")
    return value


def validate_phone(value: str) -> int:
    value = value.strip()
    if not PHONE_RE.match(value):
        raise ValidationError("Phone number must be 7-15 digits.")
    return int(value)


def validate_price(value: str) -> float:
    value = value.strip()
    try:
        price = float(value)
    except ValueError as exc:
        raise ValidationError("Price must be a number.") from exc
    if price < 0:
        raise ValidationError("Price cannot be negative.")
    return price
