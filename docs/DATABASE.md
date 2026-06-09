# Database & Data-Access Reference

This project has no HTTP API; its "API" is the **data-access (repository) layer**
over a MySQL database. This document describes both.

## Schema

Created idempotently by `python -m elecshop --init-db` (see `db.py`).

### `users`
| Column | Type | Notes |
| --- | --- | --- |
| `user_code` | `INT` | **PK** |
| `user_name` | `VARCHAR(50)` | not null |
| `password_hash` | `VARCHAR(255)` | PBKDF2 hash, not null |
| `city` | `VARCHAR(50)` | not null |
| `phone` | `BIGINT` | not null |
| `created_at` | `TIMESTAMP` | defaults to now |

### `employees`
| Column | Type | Notes |
| --- | --- | --- |
| `emp_code` | `INT` | **PK** |
| `emp_name` | `VARCHAR(50)` | not null |
| `password_hash` | `VARCHAR(255)` | PBKDF2 hash, not null |
| `purchased` | `BIGINT` | default `0` (units bought) |
| `created_at` | `TIMESTAMP` | defaults to now |

### `products`
| Column | Type | Notes |
| --- | --- | --- |
| `product_no` | `INT` | **PK** |
| `name` | `VARCHAR(80)` | not null |
| `stock` | `INT` | default `0` |
| `price` | `DECIMAL(12,2)` | default `0` |
| `created_at` | `TIMESTAMP` | defaults to now |

> **Migration from v1:** the original schema stored `password` as an 8-digit
> integer and prices as strings. v2 uses hashed passwords and `DECIMAL` prices.
> Because credentials cannot be safely migrated from plaintext, create fresh
> accounts on first run. Original scripts remain under `legacy/`.

## Repository API

All methods use **parameterised queries**. Each repository is constructed with an
open connection.

### `UserRepository`
| Method | Returns | Description |
| --- | --- | --- |
| `exists(user_code)` | `bool` | Whether a user code is taken |
| `get_hash(user_code)` | `str \| None` | Stored password hash |
| `get(user_code)` | `User \| None` | Full user record |
| `create(user, password_hash)` | `None` | Insert a new user |
| `delete(user_code)` | `bool` | Delete; `True` if a row was removed |

### `EmployeeRepository`
| Method | Returns | Description |
| --- | --- | --- |
| `exists / get_hash / get / create / delete` | — | As above, for employees |
| `add_purchase(emp_code, amount)` | `None` | Increment lifetime units purchased |

### `ProductRepository`
| Method | Returns | Description |
| --- | --- | --- |
| `all()` | `list[Product]` | Catalogue, ordered by name |
| `get(product_no)` | `Product \| None` | Single product |
| `exists(product_no)` | `bool` | Existence check |
| `create(product)` | `None` | Insert a new product |
| `adjust_stock(product_no, delta)` | `int` | Atomic relative update; raises if it would go negative; returns new stock |

## Domain models

```python
Product(product_no: int, name: str, stock: int, price: float)
User(user_code: int, name: str, city: str, phone: int)
Employee(emp_code: int, name: str, purchased: int = 0)
Receipt(product: Product, quantity: int, unit_price: float, remaining_stock: int)
```
