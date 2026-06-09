"""Application controller and menu flows.

This module ties the services and UI together and reproduces every interaction
the original procedural script offered — sign in, register, delete, view
details, purchase and stock management — as small, testable methods driven by an
iterative menu loop (no more ``import elecshop`` recursion).
"""

from __future__ import annotations

from rich.console import Console

from .config import AppConfig
from .repositories import EmployeeRepository, ProductRepository, UserRepository
from .security import hash_password, verify_password
from .services import (
    AuthError,
    AuthService,
    InventoryError,
    InventoryService,
    SalesError,
    SalesService,
)
from .ui import components as ui
from .ui import prompts
from .validation import (
    validate_code,
    validate_int,
    validate_name,
    validate_password,
    validate_phone,
    validate_price,
)

# Admin secret stored as a hash at runtime so it is never compared in plaintext.
_ADMIN_HASH_CACHE: dict[str, str] = {}


class Application:
    """Top-level interactive controller."""

    def __init__(self, config: AppConfig, console: Console, conn) -> None:
        self.config = config
        self.console = console
        self.auth = AuthService(UserRepository(conn), EmployeeRepository(conn))
        self.inventory = InventoryService(ProductRepository(conn))
        self.sales = SalesService(ProductRepository(conn))
        self.employees = EmployeeRepository(conn)

    # --- main loop ----------------------------------------------------------

    def run(self) -> None:
        ui.banner(self.console, self.config.shop_name)
        while True:
            choice = prompts.ask_menu(
                self.console,
                "Main Menu",
                [
                    "Sign in",
                    "Create account",
                    "Delete account",
                    "View details",
                    "Browse catalogue",
                    "Toggle theme",
                    "Exit",
                ],
            )
            try:
                if choice == 1:
                    self._sign_in()
                elif choice == 2:
                    self._create_account()
                elif choice == 3:
                    self._delete_account()
                elif choice == 4:
                    self._view_details()
                elif choice == 5:
                    self._browse_catalogue()
                elif choice == 6:
                    self._toggle_theme()
                elif choice == 7:
                    self._goodbye()
                    return
            except (AuthError, InventoryError, SalesError) as exc:
                ui.error_state(self.console, str(exc))
            except KeyboardInterrupt:
                self._goodbye()
                return

    # --- sign in ------------------------------------------------------------

    def _sign_in(self) -> None:
        choice = prompts.ask_menu(self.console, "Sign In", ["Employee login", "User login", "Back"])
        if choice == 1:
            code = prompts.ask(
                self.console,
                "Employee code (4 digits)",
                lambda v: validate_code(v, field="Employee code", digits=4),
            )
            password = prompts.ask(self.console, "Password", validate_password, password=True)
            with ui.loading(self.console, "Authenticating"):
                ui.simulate_work()
                employee = self.auth.login_employee(code, password)
            ui.success_state(self.console, f"Welcome, {employee.name}! Have a nice day.")
            self._post_login_menu(employee.emp_code)
        elif choice == 2:
            code = prompts.ask(
                self.console,
                "User code (4 digits)",
                lambda v: validate_code(v, field="User code", digits=4),
            )
            password = prompts.ask(self.console, "Password", validate_password, password=True)
            with ui.loading(self.console, "Authenticating"):
                ui.simulate_work()
                user = self.auth.login_user(code, password)
            ui.success_state(self.console, f"Welcome, {user.name}!")
            self._post_login_menu(None)

    # --- registration -------------------------------------------------------

    def _create_account(self) -> None:
        choice = prompts.ask_menu(
            self.console,
            "Create Account",
            ["User account", "Employee account", "Back"],
        )
        if choice == 1:
            self._register_user()
        elif choice == 2:
            self._register_employee()

    def _register_user(self) -> None:
        code = prompts.ask(
            self.console,
            "Choose a user code (4 digits)",
            lambda v: validate_code(v, field="User code", digits=4),
        )
        name = prompts.ask(self.console, "Your name", validate_name)
        city = prompts.ask(self.console, "Your city", validate_name)
        phone = prompts.ask(self.console, "Phone number", validate_phone)
        password = prompts.ask(
            self.console, "Password (min 8 chars)", validate_password, password=True
        )
        confirm = prompts.ask(self.console, "Re-enter password", validate_password, password=True)
        if password != confirm:
            raise AuthError("Passwords do not match.")
        with ui.loading(self.console, "Creating account"):
            ui.simulate_work()
            self.auth.register_user(code, name, city, phone, password)
        ui.success_state(self.console, "User account created successfully.")

    def _register_employee(self) -> None:
        if not self._verify_admin():
            raise AuthError("Admin secret is incorrect.")
        code = prompts.ask(
            self.console,
            "Choose an employee code (4 digits)",
            lambda v: validate_code(v, field="Employee code", digits=4),
        )
        name = prompts.ask(self.console, "Employee name", validate_name)
        password = prompts.ask(
            self.console, "Password (min 8 chars)", validate_password, password=True
        )
        confirm = prompts.ask(self.console, "Re-enter password", validate_password, password=True)
        if password != confirm:
            raise AuthError("Passwords do not match.")
        with ui.loading(self.console, "Creating account"):
            ui.simulate_work()
            self.auth.register_employee(code, name, password)
        ui.success_state(self.console, "Employee account created successfully.")

    # --- deletion -----------------------------------------------------------

    def _delete_account(self) -> None:
        choice = prompts.ask_menu(
            self.console,
            "Delete Account",
            ["User account", "Employee account", "Back"],
        )
        if choice == 1:
            code = prompts.ask(
                self.console,
                "User code to delete",
                lambda v: validate_code(v, field="User code", digits=4),
            )
            user = self.auth.get_user(code)
            ui.key_value(
                self.console,
                "User Details",
                [
                    ("User code", user.user_code),
                    ("Name", user.name),
                    ("City", user.city),
                    ("Phone", user.phone),
                ],
            )
            if prompts.confirm(self.console, "Permanently delete this account?"):
                self.auth.delete_user(code)
                ui.success_state(self.console, "User account deleted. Thank you!")
        elif choice == 2:
            if not self._verify_admin():
                raise AuthError("Admin secret is incorrect.")
            code = prompts.ask(
                self.console,
                "Employee code to delete",
                lambda v: validate_code(v, field="Employee code", digits=4),
            )
            employee = self.auth.get_employee(code)
            ui.key_value(
                self.console,
                "Employee Details",
                [
                    ("Employee code", employee.emp_code),
                    ("Name", employee.name),
                ],
            )
            if prompts.confirm(self.console, "Permanently delete this account?"):
                self.auth.delete_employee(code)
                ui.success_state(self.console, "Employee account deleted.")

    # --- view details -------------------------------------------------------

    def _view_details(self) -> None:
        choice = prompts.ask_menu(
            self.console,
            "View Details",
            ["User details", "Employee details", "Back"],
        )
        if choice == 1:
            code = prompts.ask(
                self.console, "User code", lambda v: validate_code(v, field="User code", digits=4)
            )
            user = self.auth.get_user(code)
            ui.key_value(
                self.console,
                "User Account Details",
                [
                    ("User code", user.user_code),
                    ("Name", user.name),
                    ("City", user.city),
                    ("Phone", user.phone),
                ],
            )
        elif choice == 2:
            code = prompts.ask(
                self.console,
                "Employee code",
                lambda v: validate_code(v, field="Employee code", digits=4),
            )
            employee = self.auth.get_employee(code)
            ui.key_value(
                self.console,
                "Employee Account Details",
                [
                    ("Employee code", employee.emp_code),
                    ("Name", employee.name),
                    ("Units purchased", employee.purchased),
                ],
            )

    # --- post-login: purchase & stock --------------------------------------

    def _post_login_menu(self, emp_code: int | None) -> None:
        while True:
            choice = prompts.ask_menu(
                self.console,
                "Shop Menu",
                ["Purchase items", "Manage stock", "Browse catalogue", "Log out"],
            )
            try:
                if choice == 1:
                    self._purchase(emp_code)
                elif choice == 2:
                    self._manage_stock()
                elif choice == 3:
                    self._browse_catalogue()
                elif choice == 4:
                    return
            except (InventoryError, SalesError) as exc:
                ui.error_state(self.console, str(exc))

    def _purchase(self, emp_code: int | None) -> None:
        self._browse_catalogue()
        product_no = prompts.ask(
            self.console,
            "Product number",
            lambda v: validate_code(v, field="Product number", digits=6),
        )
        product = self.inventory.get_product(product_no)
        ui.key_value(
            self.console,
            "Stock Details",
            [
                ("Product", product.name),
                ("In stock", product.stock),
                (f"Price ({self.config.currency})", f"{product.price:,.2f}"),
            ],
        )
        if not product.in_stock:
            ui.warn_state(self.console, "This item is out of stock.")
            return
        if not prompts.confirm(self.console, "Buy this item?"):
            return
        quantity = prompts.ask(
            self.console, "Quantity needed", lambda v: validate_int(v, field="Quantity", minimum=1)
        )
        total = self.sales.quote(product_no, quantity)
        ui.key_value(
            self.console,
            "Order Summary",
            [
                ("Item", product.name),
                ("Quantity", quantity),
                (f"Total ({self.config.currency})", f"{total:,.2f}"),
            ],
        )
        if not prompts.confirm(self.console, "Confirm purchase?"):
            return
        with ui.loading(self.console, "Processing purchase"):
            ui.simulate_work()
            receipt = self.sales.purchase(product_no, quantity)
            if emp_code is not None:
                self.employees.add_purchase(emp_code, quantity)
        ui.success_state(
            self.console,
            f"Purchased {receipt.quantity} x {receipt.product.name} "
            f"for {self.config.currency} {receipt.total:,.2f}. "
            f"Remaining stock: {receipt.remaining_stock}.",
        )

    def _manage_stock(self) -> None:
        choice = prompts.ask_menu(
            self.console,
            "Manage Stock",
            ["Add stock", "View stock", "Add new product", "Back"],
        )
        if choice == 1:
            if not self._verify_admin():
                raise InventoryError("Admin secret is incorrect.")
            product_no = prompts.ask(
                self.console,
                "Product number",
                lambda v: validate_code(v, field="Product number", digits=6),
            )
            quantity = prompts.ask(
                self.console,
                "Quantity to add",
                lambda v: validate_int(v, field="Quantity", minimum=1),
            )
            new_stock = self.inventory.add_stock(product_no, quantity)
            ui.success_state(self.console, f"Stock updated. New stock: {new_stock}.")
        elif choice == 2:
            product_no = prompts.ask(
                self.console,
                "Product number",
                lambda v: validate_code(v, field="Product number", digits=6),
            )
            product = self.inventory.get_product(product_no)
            ui.key_value(
                self.console,
                "Stock Details",
                [
                    ("Product", product.name),
                    ("Number", product.product_no),
                    ("Stock", product.stock),
                    (f"Price ({self.config.currency})", f"{product.price:,.2f}"),
                ],
            )
        elif choice == 3:
            if not self._verify_admin():
                raise InventoryError("Admin secret is incorrect.")
            product_no = prompts.ask(
                self.console,
                "New product number (6 digits)",
                lambda v: validate_code(v, field="Product number", digits=6),
            )
            name = prompts.ask(self.console, "Product name", validate_name)
            stock = prompts.ask(
                self.console, "Initial stock", lambda v: validate_int(v, field="Stock", minimum=0)
            )
            price = prompts.ask(self.console, "Price per unit", validate_price)
            self.inventory.add_product(product_no, name, stock, price)
            ui.success_state(self.console, "Product added successfully.")

    # --- catalogue ----------------------------------------------------------

    def _browse_catalogue(self) -> None:
        with ui.loading(self.console, "Loading catalogue"):
            ui.simulate_work()
            products = self.inventory.list_products()
        if not products:
            ui.empty_state(self.console, "No products yet. Add some from Manage Stock.")
            return
        self.console.print(ui.products_table(products, self.config.currency))

    # --- helpers ------------------------------------------------------------

    def _verify_admin(self) -> bool:
        secret = self.config.admin_secret
        if secret not in _ADMIN_HASH_CACHE:
            _ADMIN_HASH_CACHE[secret] = hash_password(secret)
        entered = prompts.ask(self.console, "Admin secret", lambda v: v, password=True)
        return verify_password(entered, _ADMIN_HASH_CACHE[secret])

    def _toggle_theme(self) -> None:
        from .ui.console import build_console, get_theme

        new_name = "light" if self.config.theme == "dark" else "dark"
        object.__setattr__(self.config, "theme", new_name)
        self.console = build_console(get_theme(new_name))
        ui.success_state(self.console, f"Switched to {new_name} theme.")
        ui.banner(self.console, self.config.shop_name)

    def _goodbye(self) -> None:
        ui.warn_state(
            self.console,
            f"Thank you for visiting {self.config.shop_name}! "
            "For bulk or small orders, get in touch any time.",
        )
        ui.footer(self.console)
