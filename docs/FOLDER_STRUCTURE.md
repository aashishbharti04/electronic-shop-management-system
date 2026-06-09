# Folder Structure

```
electronic-shop-management-system/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── config.yml
│   ├── workflows/
│   │   ├── ci.yml              # lint + test (matrix) + build verification
│   │   └── codeql.yml          # weekly security scanning
│   └── PULL_REQUEST_TEMPLATE.md
├── assets/                     # presentation & project report (binaries)
├── docs/
│   ├── ARCHITECTURE.md         # layered design & request flow
│   ├── FOLDER_STRUCTURE.md     # this file
│   ├── DATABASE.md             # schema + repository "API" reference
│   ├── DEPLOYMENT.md           # packaging, remote DB, Docker
│   └── DEVELOPMENT.md          # local dev setup & workflow
├── legacy/                     # original procedural scripts (reference only)
│   └── source codes/
├── scripts/
│   └── init_db.py              # convenience wrapper for --init-db
├── src/
│   └── elecshop/
│       ├── __init__.py         # version & app name
│       ├── __main__.py         # enables `python -m elecshop`
│       ├── cli.py              # argument parsing & entry point
│       ├── app.py              # interactive controller (menu loop)
│       ├── config.py           # env-based configuration
│       ├── db.py               # connections, schema, seeding
│       ├── repositories.py     # parameterised data access
│       ├── models.py           # typed domain models
│       ├── security.py         # password hashing/verification
│       ├── validation.py       # input validators
│       ├── services/
│       │   ├── __init__.py
│       │   ├── auth.py         # accounts & authentication
│       │   ├── inventory.py    # stock & products
│       │   └── sales.py        # purchasing
│       ├── ui/                 # terminal presentation (Rich)
│       │   ├── __init__.py
│       │   ├── console.py      # Rich console + dark/light themes
│       │   ├── components.py   # banner, footer, tables, states
│       │   └── prompts.py      # validated, re-prompting input
│       └── web/                # web presentation (FastAPI + Jinja2)
│           ├── __init__.py     # create_app()
│           ├── __main__.py     # `python -m elecshop.web`
│           ├── app.py          # app factory, middleware, error handlers
│           ├── server.py       # uvicorn launcher / `elecshop-web`
│           ├── deps.py         # per-request services, session, CSRF, render
│           ├── routes/         # shop, auth, stock route handlers
│           ├── templates/      # Jinja2 pages + partials
│           └── static/         # CSS design system, JS, favicon
├── tests/
│   ├── conftest.py             # in-memory fake repositories & fixtures
│   ├── test_security.py
│   ├── test_validation.py
│   ├── test_services.py
│   └── test_web.py             # web routes via TestClient (no MySQL)
├── .env.example                # configuration template (copy to .env)
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE                      # MIT
├── README.md
├── SECURITY.md
├── Dockerfile                  # container image (CLI + web)
├── docker-compose.yml          # app + web + MySQL stack
├── pyproject.toml              # packaging + ruff/black/pytest config
├── requirements.txt            # runtime dependencies
├── requirements-web.txt        # web frontend dependencies
└── requirements-dev.txt        # dev/test dependencies
```

## Conventions

- **`src/` layout** keeps the importable package isolated from project files and
  prevents accidental imports of un-installed code.
- **One responsibility per module.** UI never touches SQL; services never print.
- **Tests mirror the package** and run without a database.
