# Deployment Guide

This is a terminal application, so "deployment" means **packaging and
distributing the CLI** and **pointing it at a production-grade MySQL instance**.

## 1. Build distributables

```bash
pip install build
python -m build           # produces dist/elecshop-2.0.0-py3-none-any.whl + .tar.gz
```

## 2. Install the CLI

```bash
pip install dist/elecshop-2.0.0-py3-none-any.whl
elecshop --version        # the `elecshop` command is now on PATH
```

## 3. Configure for the target environment

Set environment variables (or provide a `.env` next to where you run it):

```bash
export DB_HOST=your-db-host
export DB_PORT=3306
export DB_USER=elecshop_app           # least-privilege account, NOT root
export DB_PASSWORD=*****
export DB_NAME=electronics
export ADMIN_SECRET=$(openssl rand -hex 24)
export ELECSHOP_THEME=dark
```

## 4. Initialise the database (first deploy only)

```bash
elecshop --init-db
# or schema only, then load your own data:
elecshop --init-db --no-seed
```

## Deploying the web frontend

The web app is a standard ASGI application (`elecshop.web.app:create_app`), so it
runs behind any ASGI server / reverse proxy.

```bash
pip install ".[web]"                          # FastAPI + uvicorn + Jinja2
export SESSION_SECRET=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
export SESSION_HTTPS=true                      # behind HTTPS
elecshop --init-db                             # first deploy only
elecshop-web                                   # or: elecshop --serve --host 0.0.0.0
```

Production notes:

- **Always set a stable `SESSION_SECRET`** — without it, an ephemeral key is
  generated per process and every restart invalidates existing sessions.
- Set **`SESSION_HTTPS=true`** when served over HTTPS so session cookies are
  marked `Secure`. Terminate TLS at a reverse proxy (nginx/Caddy/Traefik).
- For multiple workers, run via uvicorn/gunicorn, e.g.
  `uvicorn --factory elecshop.web.app:create_app --host 0.0.0.0 --workers 4`.
- A strict `Content-Security-Policy` and security headers are applied by the app
  itself; the reverse proxy can add HSTS.

## Running against managed MySQL

The app connects with `mysql-connector-python`. It works with any
MySQL-compatible managed service (AWS RDS, Azure Database for MySQL, PlanetScale,
etc.). Recommendations:

- Use a **dedicated, least-privilege** database user.
- Enable **TLS** between the app host and the database.
- Restrict inbound access to the database to known hosts.

## Docker (optional)

A production-ready [`Dockerfile`](../Dockerfile) and
[`.dockerignore`](../.dockerignore) ship with the repo (slim base image,
non-root user, cached dependency layer):

```bash
docker build -t elecshop .
docker run --rm -it --env-file .env elecshop          # interactive app
docker run --rm --env-file .env elecshop --init-db    # one-off init
```

> The container needs network access to your MySQL host.

### Full stack with docker compose

For local testing, [`docker-compose.yml`](../docker-compose.yml) brings up the
app **and** a MySQL 8 database on a shared network — the app's `DB_HOST` is set
to the `db` service automatically, and it waits for the database to pass its
health check before starting:

```bash
cp .env.example .env                       # set DB_PASSWORD + ADMIN_SECRET
docker compose run --rm app --init-db      # first run: schema + demo data
docker compose run --rm app                # interactive terminal shop menu
docker compose up web                      # web app → http://localhost:8000
docker compose down -v                     # stop and remove the DB volume
```

The compose file defines three services: **`db`** (MySQL 8, health-checked),
**`app`** (the terminal app / `--init-db`) and **`web`** (the FastAPI frontend on
port 8000). All share the same image and database.

## Continuous Delivery

`.github/workflows/ci.yml` already performs **build verification** (wheel/sdist
build + import check) on every push and uploads the artifacts. Publishing to
PyPI or attaching the wheel to a GitHub Release can be added as a follow-up job
gated on a tag push.
