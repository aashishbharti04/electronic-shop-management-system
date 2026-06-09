# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **Web frontend (`elecshop.web`):** a responsive, server-rendered web app built
  with **FastAPI + Jinja2** over the *same* service layer as the CLI (no business
  logic duplicated). Run with `python -m elecshop --serve`, `elecshop-web`, or
  `python -m elecshop.web`.
  - Full feature parity: catalogue + search, user/employee login & registration,
    purchasing, account management and admin-secret-gated stock management.
  - **Premium UI/UX:** a CSS design-system with **light/dark** themes (persisted),
    responsive mobile→desktop layouts, loading spinners, skeleton/empty/error
    states and smooth, `prefers-reduced-motion`-aware animations.
  - **Accessibility:** semantic landmarks, skip link, focus-visible styling,
    ARIA labels and live regions for flash messages.
  - **SEO:** server-rendered HTML with per-page `<title>`/description, Open Graph
    tags and canonical URLs.
  - **Security:** signed session cookies, **per-form CSRF tokens**, a strict
    **Content-Security-Policy**, `X-Frame-Options`/`nosniff`/`Referrer-Policy`
    headers, open-redirect guards and Jinja2 auto-escaping (XSS-safe).
  - `tests/test_web.py` exercises the routes via Starlette's `TestClient` with the
    in-memory fakes — **no MySQL required**, same as the service tests.
  - New optional extra `pip install -e ".[web]"` / `requirements-web.txt`.
- **Docker support:** production `Dockerfile` (slim base, non-root user, cached
  dependency layer, web extra), `.dockerignore`, and a `docker-compose.yml` that
  runs the CLI, the **web** frontend and a health-checked MySQL 8 database.

### Fixed
- **Docs:** install instructions only installed dependencies, never the
  `elecshop` package itself, so a fresh clone failed with
  `No module named elecshop`. README / CONTRIBUTING / DEVELOPMENT now use an
  editable install (`pip install -e .` / `pip install -e ".[dev]"`), so both
  `python -m elecshop` and the `elecshop` command work from any directory.

## [2.0.0] — 2026-06-09

A complete, backward-compatible-in-features rewrite of the original Class-12
project into a secure, modular, open-source application.

### Added
- Layered architecture: `config` → `db` → `repositories` → `services` → `ui`.
- Salted **PBKDF2-HMAC-SHA256** password hashing (`security.py`).
- Centralised input validation (`validation.py`) — no more crashes on bad input.
- **Rich**-powered terminal UI with **Dark/Light themes**, loading spinners and
  empty / error / success states, plus a professional footer.
- Single-command setup: `python -m elecshop --init-db`.
- Typed domain models (`User`, `Employee`, `Product`, `Receipt`).
- `pytest` suite (security, validation, services) that runs **without MySQL**.
- Tooling: `ruff`, `black`, `pyproject.toml`, `requirements*.txt`.
- Full open-source scaffolding: README, LICENSE (MIT), CONTRIBUTING, SECURITY,
  CODE_OF_CONDUCT, issue/PR templates, GitHub Actions CI, and `docs/`.

### Changed
- Database schema modernised: hashed passwords, `DECIMAL` prices, timestamps,
  clearer table/column names (`employees`, `users`, `products`).
- Stock updates are now **atomic and never negative**.
- 12-factor configuration via environment variables / `.env`.

### Fixed
- **Critical:** SQL injection in every query → parameterised statements.
- **Critical:** plaintext integer passwords → salted hashes.
- **Critical:** hard-coded DB credentials and admin password → env-based config.
- **High:** `import elecshop` / `import purchase` recursion replaced by a proper
  menu loop.
- **High:** always-true product-number check (`== ('123456') or (...)`).
- **High:** unhandled `ValueError` crashes on non-numeric input.
- Removed duplicate `source codes/source codes/` tree, dead `sample*.py` scratch
  files and committed `__pycache__`.

### Preserved
- The original procedural scripts are kept under [`legacy/`](legacy/) for
  reference and historical context.

## [1.0.0] — Original
- Initial single-file procedural Electronic Shop Management System (MySQL CLI).
