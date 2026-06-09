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

## Running against managed MySQL

The app connects with `mysql-connector-python`. It works with any
MySQL-compatible managed service (AWS RDS, Azure Database for MySQL, PlanetScale,
etc.). Recommendations:

- Use a **dedicated, least-privilege** database user.
- Enable **TLS** between the app host and the database.
- Restrict inbound access to the database to known hosts.

## Docker (optional)

A minimal image:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN pip install --no-cache-dir .
ENTRYPOINT ["elecshop"]
```

```bash
docker build -t elecshop .
docker run --rm -it --env-file .env elecshop          # interactive app
docker run --rm --env-file .env elecshop --init-db    # one-off init
```

> The container needs network access to your MySQL host. For local testing,
> run MySQL in a sibling container and connect over a shared Docker network.

## Continuous Delivery

`.github/workflows/ci.yml` already performs **build verification** (wheel/sdist
build + import check) on every push and uploads the artifacts. Publishing to
PyPI or attaching the wheel to a GitHub Release can be added as a follow-up job
gated on a tag push.
