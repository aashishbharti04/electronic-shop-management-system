# syntax=docker/dockerfile:1
#
# Minimal production image for the Electronic Shop Management System.
# Builds and installs the `elecshop` console command, then runs it as the
# container entrypoint. The container needs network access to a MySQL host —
# see docker-compose.yml for a ready-to-run app + database stack.

FROM python:3.12-slim AS base

# Faster, quieter, reproducible Python in containers.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies first so this layer is cached across code changes.
# The ".[web]" extra adds FastAPI/uvicorn so the same image serves both the
# terminal app (default) and the web frontend (`elecshop --serve`).
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install ".[web]"

# Run as an unprivileged user.
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000

# `elecshop` is registered via [project.scripts] in pyproject.toml.
# Default to the terminal app; compose overrides the command for the web service.
ENTRYPOINT ["elecshop"]
