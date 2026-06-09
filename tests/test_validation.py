"""Tests for the input validators."""

from __future__ import annotations

import pytest

from elecshop import validation as v


@pytest.mark.parametrize("value", ["1234", "0001"])
def test_valid_code(value):
    assert v.validate_code(value, field="Code", digits=4) == int(value)


@pytest.mark.parametrize("value", ["12", "123456", "abcd", ""])
def test_invalid_code(value):
    with pytest.raises(v.ValidationError):
        v.validate_code(value, field="Code", digits=4)


def test_int_bounds():
    assert v.validate_int("5", field="Q", minimum=1, maximum=10) == 5
    with pytest.raises(v.ValidationError):
        v.validate_int("0", field="Q", minimum=1)
    with pytest.raises(v.ValidationError):
        v.validate_int("xyz", field="Q")


@pytest.mark.parametrize("name", ["Vijay", "Anna Marie", "O'Brien"])
def test_valid_names(name):
    assert v.validate_name(name) == name


@pytest.mark.parametrize("name", ["", "X", "123", "!!"])
def test_invalid_names(name):
    with pytest.raises(v.ValidationError):
        v.validate_name(name)


def test_password_length():
    assert v.validate_password("longenough")
    with pytest.raises(v.ValidationError):
        v.validate_password("short")


def test_phone():
    assert v.validate_phone("9876543210") == 9876543210
    with pytest.raises(v.ValidationError):
        v.validate_phone("12")


def test_price():
    assert v.validate_price("99.50") == 99.5
    with pytest.raises(v.ValidationError):
        v.validate_price("-1")
    with pytest.raises(v.ValidationError):
        v.validate_price("free")
