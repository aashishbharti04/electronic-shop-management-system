# Development Setup Guide

## Prerequisites

- Python **3.10+**
- MySQL **5.7+/8.x** (only needed to *run* the app — tests don't need it)
- Git

## 1. Clone & create a virtual environment

```bash
git clone https://github.com/aashishbharti04/electronic-shop-management-system.git
cd electronic-shop-management-system

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

## 2. Install dependencies

```bash
pip install -e ".[dev]"   # editable install: the app + runtime + lint/test tools
```

This registers the `elecshop` command and puts the package on `sys.path`, so
`python -m elecshop` and `elecshop` both work from any directory.

## 3. Configure environment

```bash
cp .env.example .env                  # Windows: copy .env.example .env
# Edit .env: set DB_PASSWORD and a strong ADMIN_SECRET
```

## 4. Initialise the database

```bash
python -m elecshop --init-db
```

## 5. Run the app

```bash
python -m elecshop
```

## Quality gate

Run all three before pushing (CI runs the same checks):

```bash
ruff check src tests       # lint
black src tests            # auto-format  (use --check in CI)
pytest                     # test suite (no MySQL required)
pytest --cov=elecshop      # with coverage
```

## How the test suite avoids MySQL

`tests/conftest.py` provides in-memory fake repositories that implement the same
interface as the real ones. Service and security logic are tested against these
fakes, so `pytest` runs anywhere — including CI — without a database.

## Editor tips

- Point your interpreter at `.venv`.
- Enable **ruff** and **black** on save.
- `pyproject.toml` sets `pythonpath = ["src"]` so imports resolve in tests and
  editors without an editable install (you can also `pip install -e .`).

## Common tasks

| Task | Command |
| --- | --- |
| Recreate schema + demo data | `python -m elecshop --init-db` |
| Schema only (no demo data) | `python -m elecshop --init-db --no-seed` |
| Run the web app | `pip install -e ".[web]"` then `python -m elecshop --serve` |
| Web auto-reload (dev) | `python -m elecshop --serve --reload` |
| Build distributables | `python -m build` |
| Install the `elecshop` command | `pip install -e .` then `elecshop` |
