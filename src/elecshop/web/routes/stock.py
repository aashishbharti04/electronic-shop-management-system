"""Inventory management — privileged operations guarded by the admin secret.

Mirrors the CLI's "Manage stock" menu: add stock to a product and register a
new product. Both require a correct admin secret on every submission, exactly
like the terminal app.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from ...services import InventoryError
from ...validation import (
    ValidationError,
    validate_code,
    validate_int,
    validate_name,
    validate_price,
)
from ..deps import (
    Services,
    current_identity,
    flash,
    get_services,
    render,
    verify_admin_secret,
    verify_csrf,
)

router = APIRouter()


@router.get("/stock")
def stock_dashboard(request: Request, services: Services = Depends(get_services)):
    if current_identity(request) is None:
        return RedirectResponse("/login?next=/stock", status_code=303)
    products = services.inventory.list_products()
    return render(request, "stock.html", products=products)


@router.post("/stock/add")
def add_stock(
    request: Request,
    product_no: str = Form(...),
    quantity: str = Form(...),
    admin_secret: str = Form(...),
    csrf_token: str = Form(...),
    services: Services = Depends(get_services),
):
    if current_identity(request) is None:
        return RedirectResponse("/login?next=/stock", status_code=303)
    if not verify_csrf(request, csrf_token):
        flash(request, "Session expired — please try again.", "error")
        return RedirectResponse("/stock", status_code=303)
    if not verify_admin_secret(request, admin_secret):
        flash(request, "Admin secret is incorrect.", "error")
        return RedirectResponse("/stock", status_code=303)
    try:
        no = validate_code(product_no, field="Product number", digits=6)
        qty = validate_int(quantity, field="Quantity", minimum=1)
        new_stock = services.inventory.add_stock(no, qty)
    except (ValidationError, InventoryError) as exc:
        flash(request, str(exc), "error")
        return RedirectResponse("/stock", status_code=303)
    flash(request, f"Stock updated — product {no} now has {new_stock} unit(s).", "success")
    return RedirectResponse("/stock", status_code=303)


@router.post("/stock/new")
def add_product(
    request: Request,
    product_no: str = Form(...),
    name: str = Form(...),
    stock: str = Form(...),
    price: str = Form(...),
    admin_secret: str = Form(...),
    csrf_token: str = Form(...),
    services: Services = Depends(get_services),
):
    if current_identity(request) is None:
        return RedirectResponse("/login?next=/stock", status_code=303)
    if not verify_csrf(request, csrf_token):
        flash(request, "Session expired — please try again.", "error")
        return RedirectResponse("/stock", status_code=303)
    if not verify_admin_secret(request, admin_secret):
        flash(request, "Admin secret is incorrect.", "error")
        return RedirectResponse("/stock", status_code=303)
    try:
        no = validate_code(product_no, field="Product number", digits=6)
        clean_name = validate_name(name, field="Product name")
        qty = validate_int(stock, field="Initial stock", minimum=0)
        unit_price = validate_price(price)
        services.inventory.add_product(no, clean_name, qty, unit_price)
    except (ValidationError, InventoryError) as exc:
        flash(request, str(exc), "error")
        return RedirectResponse("/stock", status_code=303)
    flash(request, f"Product '{clean_name}' ({no}) added successfully.", "success")
    return RedirectResponse("/stock", status_code=303)
