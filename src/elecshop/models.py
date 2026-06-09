"""Typed domain models.

Lightweight, immutable dataclasses that travel between the repository and
service layers in place of the raw tuples the original code passed around.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Product:
    product_no: int
    name: str
    stock: int
    price: float

    @property
    def in_stock(self) -> bool:
        return self.stock > 0


@dataclass(frozen=True, slots=True)
class User:
    user_code: int
    name: str
    city: str
    phone: int


@dataclass(frozen=True, slots=True)
class Employee:
    emp_code: int
    name: str
    purchased: int = 0
