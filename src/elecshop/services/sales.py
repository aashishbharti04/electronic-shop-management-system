"""Sales service: purchasing items and decrementing stock atomically."""

from __future__ import annotations

from dataclasses import dataclass

from ..models import Product
from ..repositories import ProductRepository


class SalesError(Exception):
    """Raised when a purchase cannot be completed."""


@dataclass(frozen=True, slots=True)
class Receipt:
    product: Product
    quantity: int
    unit_price: float
    remaining_stock: int

    @property
    def total(self) -> float:
        return self.unit_price * self.quantity


class SalesService:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def quote(self, product_no: int, quantity: int) -> float:
        """Return the price for ``quantity`` units without mutating stock."""
        product = self._require_product(product_no)
        self._check_quantity(product, quantity)
        return product.price * quantity

    def purchase(self, product_no: int, quantity: int) -> Receipt:
        product = self._require_product(product_no)
        self._check_quantity(product, quantity)
        # ``adjust_stock`` is guarded by a ``stock + delta >= 0`` condition, so
        # concurrent buyers can never drive stock negative.
        remaining = self._products.adjust_stock(product_no, -quantity)
        return Receipt(
            product=product,
            quantity=quantity,
            unit_price=product.price,
            remaining_stock=remaining,
        )

    # --- helpers ------------------------------------------------------------

    def _require_product(self, product_no: int) -> Product:
        product = self._products.get(product_no)
        if product is None:
            raise SalesError(f"No product found with number {product_no}.")
        return product

    @staticmethod
    def _check_quantity(product: Product, quantity: int) -> None:
        if quantity <= 0:
            raise SalesError("Quantity must be a positive number.")
        if quantity > product.stock:
            raise SalesError(f"Only {product.stock} unit(s) of {product.name} in stock.")
