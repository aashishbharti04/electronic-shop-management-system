"""Tests for password hashing and verification."""

from __future__ import annotations

import pytest

from elecshop.security import hash_password, verify_password


def test_hash_is_not_plaintext():
    hashed = hash_password("supersecret")
    assert "supersecret" not in hashed
    assert hashed.startswith("pbkdf2_sha256$")


def test_verify_accepts_correct_password():
    hashed = hash_password("correct horse battery")
    assert verify_password("correct horse battery", hashed)


def test_verify_rejects_wrong_password():
    hashed = hash_password("correct horse battery")
    assert not verify_password("wrong password", hashed)


def test_each_hash_is_uniquely_salted():
    assert hash_password("same") != hash_password("same")


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_malformed_hash_is_safe():
    assert not verify_password("anything", "not-a-valid-hash")
