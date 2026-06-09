# Contributing Guide

First off, **thank you** for considering a contribution! 🎉 This project welcomes
issues, pull requests, documentation fixes and ideas from everyone.

## Code of Conduct

By participating, you agree to uphold our [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting Started

```bash
git clone https://github.com/aashishbharti04/electronic-shop-management-system.git
cd electronic-shop-management-system

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -e ".[dev]"        # editable install: app + runtime + dev tools
cp .env.example .env           # configure DB + ADMIN_SECRET
```

## Project Layout

See [docs/FOLDER_STRUCTURE.md](docs/FOLDER_STRUCTURE.md) and
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the layered design
(config → db → repositories → services → ui).

## Development Workflow

1. **Fork** the repo and create a branch: `git checkout -b feat/short-description`.
2. Make your change, keeping the layered architecture intact.
3. Run the full quality gate locally:
   ```bash
   ruff check src tests      # lint
   black src tests           # format
   pytest                    # tests (no MySQL required)
   ```
4. **Commit** using [Conventional Commits](https://www.conventionalcommits.org/):
   `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
5. **Push** and open a Pull Request using the PR template.

## Coding Standards

- **Python 3.10+**, fully type-hinted.
- Keep business logic in `services/`, data access in `repositories.py`, and
  presentation in `ui/`. Never put SQL in the UI or vice-versa.
- **All SQL must be parameterised** — no f-strings/`.format()` with user input.
- **Never** commit secrets; read configuration from environment variables.
- Add or update tests for any behavioural change.
- Comment _why_, not _what_; let clear code speak for itself.

## Reporting Bugs / Requesting Features

Use the [issue templates](.github/ISSUE_TEMPLATE/). Please include reproduction
steps, expected vs. actual behaviour, and your environment.

## Questions?

Open a [discussion or issue](https://github.com/aashishbharti04/electronic-shop-management-system/issues)
or reach out via the contacts in the [README](README.md#-contact).
