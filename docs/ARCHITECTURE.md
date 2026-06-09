# Architecture

The application follows a **clean, layered architecture**. Each layer depends
only on the layer beneath it, which keeps the code testable, swappable and easy
to reason about.

```
┌─────────────────────────────────────────────────────────────┐
│  cli.py / __main__.py        Entry point & argument parsing  │
├─────────────────────────────────────────────────────────────┤
│  app.py                      Controller — orchestrates flows │
├───────────────────────────────┬─────────────────────────────┤
│  ui/  (presentation)          │  services/  (business logic) │
│  • console.py  (themes)       │  • auth.py                   │
│  • components.py (states)     │  • inventory.py              │
│  • prompts.py  (validation)   │  • sales.py                  │
├───────────────────────────────┴─────────────────────────────┤
│  repositories.py             Data access (parameterised SQL) │
├─────────────────────────────────────────────────────────────┤
│  db.py                       Connections, schema, seeding    │
├─────────────────────────────────────────────────────────────┤
│  config.py · security.py · validation.py · models.py  (core) │
└─────────────────────────────────────────────────────────────┘
                           ▼
                     MySQL database
```

## Layer responsibilities

| Layer | Module(s) | Responsibility | Knows about |
| --- | --- | --- | --- |
| **Entry** | `cli.py`, `__main__.py` | Parse args, build console, open one connection, launch the app. | config, db, app, ui |
| **Controller** | `app.py` | Drive the interactive menu loop; map choices to service calls; render results. | services, ui, validation |
| **Presentation** | `ui/` | Themes (dark/light), prompts with validation, status states, footer. | models, validation, rich |
| **Business logic** | `services/` | Rules: auth, stock, sales. Raise typed domain errors. | repositories, models, security |
| **Data access** | `repositories.py` | CRUD via **parameterised** queries; map rows ↔ models. | db, models |
| **Infrastructure** | `db.py` | Connection/cursor context managers, schema creation, seeding. | config |
| **Core** | `config.py`, `security.py`, `validation.py`, `models.py` | Cross-cutting primitives with no upward dependencies. | stdlib only |

## Key design decisions

- **Dependency injection of the connection.** Repositories receive an open
  connection; the entry point owns its lifetime (one connection per session,
  always closed via a context manager). This makes the data layer trivial to
  fake in tests.
- **Typed domain models** (`User`, `Employee`, `Product`, `Receipt`) replace the
  raw tuples the original code passed around.
- **Errors as control flow, not crashes.** Services raise `AuthError`,
  `InventoryError`, `SalesError`; the controller catches them and shows a
  friendly error state. Validators raise `ValidationError`, which prompts
  re-ask instead of crashing.
- **Security by construction.** Passwords are hashed in `security.py`; SQL is
  always parameterised in `repositories.py`; secrets come from `config.py`
  (environment), never source.
- **Iterative loop, not recursion.** The original `import elecshop` /
  `import purchase` "looping" is replaced by plain `while` loops.

## Two front-ends, one core

The project ships **two interchangeable presentation layers** over the *same*
business logic — nothing in `services/`, `repositories.py`, `security.py` or
`validation.py` is duplicated:

```
        ┌──────────────────────┐        ┌──────────────────────┐
        │  ui/  (terminal)     │        │  web/  (FastAPI)     │
        │  Rich console        │        │  Jinja2 + HTTP       │
        └──────────┬───────────┘        └──────────┬───────────┘
                   └──────────────┬─────────────────┘
                                  ▼
                    services/ · repositories.py
                 security.py · validation.py · models.py
                                  ▼
                            MySQL database
```

| Concern | Terminal (`ui/`, `app.py`) | Web (`web/`) |
| --- | --- | --- |
| Input validation | `validation.py` (shared) | `validation.py` (shared) |
| Auth / passwords | `services.auth` + `security.py` (shared) | same |
| Sessions | n/a (single process) | signed cookie sessions (Starlette) |
| CSRF | n/a | per-session token on every form |
| "Loading" / states | Rich spinners & panels | skeleton/spinner CSS, empty/error states |
| DB connection | one per process | **one per request** (`get_services` dependency) |

The web layer adds only *web-specific* concerns — request/response, sessions,
CSRF, security headers (CSP, `X-Frame-Options`, …) and HTML rendering. Because
the data layer is injected (`get_services`), the entire web app is tested with
the same in-memory fakes as the services, **without a database** (see
`tests/test_web.py`).

## Request flow example — *Purchase an item*

1. `app._purchase()` validates the product number via `ui.prompts.ask`.
2. `InventoryService.get_product()` → `ProductRepository.get()` (parameterised).
3. `SalesService.quote()` computes the total without mutating state.
4. On confirmation, `SalesService.purchase()` calls
   `ProductRepository.adjust_stock(-qty)` — an atomic, never-negative update.
5. A `Receipt` is returned and rendered as a success state.

See also [FOLDER_STRUCTURE.md](FOLDER_STRUCTURE.md) and [DATABASE.md](DATABASE.md).
