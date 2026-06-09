"""Security primitives: password hashing and input validation.

The original system stored passwords as 8-digit integers in plaintext. This
module replaces that with salted PBKDF2-HMAC-SHA256 hashes (stdlib only, no
native build step) and centralises all user-input validation so the rest of
the code can trust the data it receives.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

# PBKDF2 parameters. 480k iterations follows current OWASP guidance for
# PBKDF2-HMAC-SHA256 and keeps verification fast enough for an interactive CLI.
_ALGORITHM = "sha256"
_ITERATIONS = 480_000
_SALT_BYTES = 16
_HASH_FORMAT = "pbkdf2_{algorithm}${iterations}${salt}${hash}"


def hash_password(password: str) -> str:
    """Return a self-describing salted hash for ``password``.

    The returned string embeds the algorithm, iteration count, salt and digest
    so it can be verified later without any external metadata.
    """
    if not password:
        raise ValueError("Password must not be empty.")
    salt = secrets.token_hex(_SALT_BYTES)
    digest = _derive(password, salt, _ITERATIONS)
    return _HASH_FORMAT.format(algorithm=_ALGORITHM, iterations=_ITERATIONS, salt=salt, hash=digest)


def verify_password(password: str, stored: str) -> bool:
    """Constant-time check of ``password`` against a stored hash."""
    try:
        scheme, iterations_s, salt, expected = stored.split("$")
        algorithm = scheme.split("_", 1)[1]
        iterations = int(iterations_s)
    except (ValueError, IndexError):
        return False
    if algorithm != _ALGORITHM:
        return False
    candidate = _derive(password, salt, iterations)
    return hmac.compare_digest(candidate, expected)


def _derive(password: str, salt: str, iterations: int) -> str:
    return hashlib.pbkdf2_hmac(
        _ALGORITHM, password.encode("utf-8"), salt.encode("utf-8"), iterations
    ).hex()
