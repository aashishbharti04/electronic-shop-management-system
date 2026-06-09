"""Inventory service: stock viewing, adding and new-product registration."""

from __future__ import annotations

from ..models import Product
from ..repositories import ProductRepository


class InventoryError(Exception):
    """Raised for inventory-related failures."""


class InventoryService:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def list_products(self) -> list[Product]:
        return self._products.all()

    def get_product(self, product_no: int) -> Product:
        product = self._products.get(product_no)
        if product is None:
            raise InventoryError(f"No product found with number {product_no}.")
        return product

    def add_stock(self, product_no: int, quantity: int) -> int:
        if quantity <= 0:
            raise InventoryError("Quantity to add must be positive.")
        self.get_product(product_no)  # ensures existence with a clear error
        return self._products.adjust_stock(product_no, quantity)

    def add_product(self, product_no: int, name: str, stock: int, price: float) -> Product:
        if self._products.exists(product_no):
            raise InventoryError(f"Product number {product_no} already exists.")
        product = Product(product_no=product_no, name=name, stock=stock, price=price)
        self._products.create(product)
        return product
