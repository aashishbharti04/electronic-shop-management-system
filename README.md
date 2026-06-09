<div align="center">

# ⚡ Electronic Shop Management System

**A secure, modular, terminal-based inventory & sales manager for electronics retailers.**

[![CI](https://github.com/aashishbharti04/electronic-shop-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/aashishbharti04/electronic-shop-management-system/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-261230.svg)](https://github.com/astral-sh/ruff)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## 📖 Project Overview

The **Electronic Shop Management System** helps a small electronics shop manage
its **products, stock, employees, customers and sales** from a polished
terminal interface. It began life as a single-file school project and has been
**re-architected into a production-ready, open-source application** — same
features, but secure, tested, themed and maintainable.

> **What changed from v1 → v2?** Plaintext-integer passwords, SQL injection,
> hard-coded credentials and `import elecshop` recursion are all gone. See
> [CHANGELOG.md](CHANGELOG.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## ✨ Features

- 🔐 **Secure authentication** — salted **PBKDF2-HMAC-SHA256** password hashing (stdlib, no native build).
- 👥 **Accounts** — register, sign in, view and delete **User** and **Employee** accounts.
- 📦 **Inventory** — browse the catalogue, view stock, add stock, register new products.
- 🛒 **Sales** — purchase items with live pricing and **atomic, never-negative** stock updates.
- 🧮 **Per-employee purchase tracking**.
- 🛡️ **SQL-injection-proof** — every query is parameterised.
- ✅ **Input validation** everywhere — bad input re-prompts instead of crashing.
- 🎨 **Premium terminal UI** (powered by [Rich](https://github.com/Textualize/rich)) with **Dark & Light themes**, loading spinners, and empty / error / success states.
- ⚙️ **12-factor config** — all secrets via environment variables / `.env`.
- 🧪 **Tested** (pytest) and **linted** (ruff + black), with **CI** on every push.

## 🖼️ Screenshots

> _Screenshots/GIFs of the running app go here. Place images under `docs/assets/`._

| Main Menu | Catalogue (Dark) | Purchase Flow |
| --- | --- | --- |
| _`docs/assets/main-menu.png`_ | _`docs/assets/catalogue-dark.png`_ | _`docs/assets/purchase.png`_ |

## 🚀 Installation Guide

### Prerequisites

- **Python 3.10+**
- **MySQL Server 5.7+ / 8.x** running locally (or reachable over the network)

### Steps

```bash
# 1. Clone
git clone https://github.com/aashishbharti04/electronic-shop-management-system.git
cd electronic-shop-management-system

# 2. (Recommended) create a virtual environment
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

# 3. Install the app and its dependencies
#    (editable install registers the `elecshop` command and pulls in
#     rich / mysql-connector-python / python-dotenv from pyproject.toml)
pip install -e .

# 4. Configure your environment
cp .env.example .env        # Windows: copy .env.example .env
#   …then edit .env and set DB_PASSWORD + ADMIN_SECRET

# 5. Create the database, tables and demo products
python -m elecshop --init-db
```

## 🕹️ Usage Guide

```bash
# Launch the interactive app
python -m elecshop

# Other commands
python -m elecshop --init-db      # (re)create schema + demo data
python -m elecshop --init-db --no-seed   # schema only, no demo products
python -m elecshop --version
```

**Typical first run**

1. **Create account → User account** (or Employee — needs the admin secret).
2. **Sign in** with your new code + password.
3. **Browse catalogue → Purchase items**, or **Manage stock** (admin secret required to add stock/products).
4. **Toggle theme** any time to switch Dark ⇄ Light.

> 🔑 The **admin secret** (default `change-me`, set via `ADMIN_SECRET`) guards
> privileged actions: registering employees, adding stock and adding products.

## ⚙️ Configuration Guide

All settings come from environment variables (see [`.env.example`](.env.example)):

| Variable | Default | Description |
| --- | --- | --- |
| `DB_HOST` | `localhost` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL user |
| `DB_PASSWORD` | _(empty)_ | MySQL password |
| `DB_NAME` | `electronics` | Database name |
| `ADMIN_SECRET` | `change-me` | Secret for privileged operations |
| `ELECSHOP_THEME` | `dark` | `dark` or `light` |
| `SHOP_NAME` | `SSA Electronics` | Branding in header/footer |
| `CURRENCY` | `Rs` | Currency label |
| `DEBUG` | `false` | Verbose output |

## ☁️ Deployment Guide

This is a desktop/terminal application; "deployment" means packaging and
distributing the CLI. See **[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** for:

- Building a wheel (`python -m build`) and `pip install`-ing the `elecshop` command.
- Running against a remote/managed MySQL instance.
- Containerising with Docker.

## 🤝 Contributing Guide

Contributions are welcome! Please read **[CONTRIBUTING.md](CONTRIBUTING.md)** and
our **[Code of Conduct](CODE_OF_CONDUCT.md)**. In short:

```bash
pip install -r requirements-dev.txt
ruff check src tests      # lint
black src tests           # format
pytest                    # test
```

## ❓ FAQ

<details>
<summary><b>Do I need MySQL running to develop or run tests?</b></summary>

To **run the app** you need MySQL. The **test suite runs without MySQL** — it
uses in-memory fakes for the data layer.
</details>

<details>
<summary><b>I get "Could not connect to MySQL".</b></summary>

Check that MySQL is running and your `.env` credentials are correct, then run
`python -m elecshop --init-db`.
</details>

<details>
<summary><b>Where did my old plaintext passwords go?</b></summary>

v2 uses a new, secure schema with hashed passwords. The original procedural
scripts are preserved under [`legacy/`](legacy/) for reference, but the new app
uses its own tables — create fresh accounts on first run.
</details>

<details>
<summary><b>How do I change the admin secret?</b></summary>

Set `ADMIN_SECRET` in your `.env` file.
</details>

## 📄 License

Released under the **[MIT License](LICENSE)**.

## 📬 Contact

**Email:** [aashish@marketdoctorsonline.com](mailto:aashish@marketdoctorsonline.com)

| Platform | Link |
| --- | --- |
| LinkedIn | https://in.linkedin.com/in/aashana1012 |
| GitHub | https://github.com/aashishbharti04 |
| YouTube | https://www.youtube.com/@CodeWithAsur |
| Instagram | https://www.instagram.com/asurwave1012 |

---

<div align="center">

**© CodeWithAsur — All rights reserved.**

_This project is open source and available for educational, learning, and community contributions._

Made with ⚡ by [CodeWithAsur](https://www.youtube.com/@CodeWithAsur)

</div>
