"""Public catalogue, product detail and the purchase flow."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from ...services import SalesError
from ...validation import ValidationError, validate_int
from ..deps import Services, current_identity, flash, get_services, render, verify_csrf

router = APIRouter()


@router.get("/")
def catalogue(request: Request, q: str = "", services: Services = Depends(get_services)):
    products = services.inventory.list_products()
    query = q.strip().lower()
    if query:
        products = [p for p in products if query in p.name.lower() or query in str(p.product_no)]
    return render(
        request,
        "catalogue.html",
        products=products,
        query=q.strip(),
        total_count=len(services.inventory.list_products()),
    )


@router.get("/product/{product_no}")
def product_detail(request: Request, product_no: int, services: Services = Depends(get_services)):
    product = services.inventory.get_product(product_no)  # raises -> 404 handler
    return render(request, "product.html", product=product)


@router.post("/purchase/{product_no}")
def purchase(
    request: Request,
    product_no: int,
    quantity: str = Form(...),
    csrf_token: str = Form(...),
    services: Services = Depends(get_services),
):
    identity = current_identity(request)
    if identity is None:
        flash(request, "Please sign in to purchase items.", "error")
        return RedirectResponse(f"/login?next=/product/{product_no}", status_code=303)
    if not verify_csrf(request, csrf_token):
        flash(request, "Your session expired. Please try again.", "error")
        return RedirectResponse(f"/product/{product_no}", status_code=303)

    product = services.inventory.get_product(product_no)
    try:
        qty = validate_int(quantity, field="Quantity", minimum=1)
        receipt = services.sales.purchase(product_no, qty)
        if identity.is_employee:
            services.employees.add_purchase(identity.code, qty)
    except (ValidationError, SalesError) as exc:
        flash(request, str(exc), "error")
        return RedirectResponse(f"/product/{product_no}", status_code=303)

    flash(
        request,
        f"Purchased {receipt.quantity} × {product.name} for "
        f"{request.app.state.config.currency} {receipt.total:,.2f}. "
        f"Remaining stock: {receipt.remaining_stock}.",
        "success",
    )
    return RedirectResponse(f"/product/{product_no}", status_code=303)


@router.post("/theme")
def set_theme(request: Request, theme: str = Form("dark"), next: str = Form("/")):
    chosen = "light" if theme == "light" else "dark"
    target = next if next.startswith("/") else "/"  # open-redirect guard
    response = RedirectResponse(target, status_code=303)
    response.set_cookie("theme", chosen, max_age=60 * 60 * 24 * 365, httponly=False, samesite="lax")
    return response
