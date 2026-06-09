"""Authentication and account-management service.

Covers every account feature of the original program — user & employee
sign-in, registration, deletion and detail lookup — but with hashed passwords,
duplicate checks and validated input handled by callers.
"""

from __future__ import annotations

from ..models import Employee, User
from ..repositories import EmployeeRepository, UserRepository
from ..security import hash_password, verify_password


class AuthError(Exception):
    """Raised for any authentication or account-management failure."""


class AuthService:
    def __init__(self, users: UserRepository, employees: EmployeeRepository) -> None:
        self._users = users
        self._employees = employees

    # --- Users --------------------------------------------------------------

    def register_user(
        self, user_code: int, name: str, city: str, phone: int, password: str
    ) -> User:
        if self._users.exists(user_code):
            raise AuthError(f"User code {user_code} already exists.")
        user = User(user_code=user_code, name=name, city=city, phone=phone)
        self._users.create(user, hash_password(password))
        return user

    def login_user(self, user_code: int, password: str) -> User:
        stored = self._users.get_hash(user_code)
        if stored is None or not verify_password(password, stored):
            raise AuthError("Invalid user code or password.")
        user = self._users.get(user_code)
        assert user is not None  # guaranteed by the hash lookup above
        return user

    def delete_user(self, user_code: int) -> None:
        if not self._users.delete(user_code):
            raise AuthError(f"No user found with code {user_code}.")

    def get_user(self, user_code: int) -> User:
        user = self._users.get(user_code)
        if user is None:
            raise AuthError(f"No user found with code {user_code}.")
        return user

    # --- Employees ----------------------------------------------------------

    def register_employee(self, emp_code: int, name: str, password: str) -> Employee:
        if self._employees.exists(emp_code):
            raise AuthError(f"Employee code {emp_code} already exists.")
        employee = Employee(emp_code=emp_code, name=name)
        self._employees.create(employee, hash_password(password))
        return employee

    def login_employee(self, emp_code: int, password: str) -> Employee:
        stored = self._employees.get_hash(emp_code)
        if stored is None or not verify_password(password, stored):
            raise AuthError("Invalid employee code or password.")
        employee = self._employees.get(emp_code)
        assert employee is not None
        return employee

    def delete_employee(self, emp_code: int) -> None:
        if not self._employees.delete(emp_code):
            raise AuthError(f"No employee found with code {emp_code}.")

    def get_employee(self, emp_code: int) -> Employee:
        employee = self._employees.get(emp_code)
        if employee is None:
            raise AuthError(f"No employee found with code {emp_code}.")
        return employee
