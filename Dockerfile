# syntax=docker/dockerfile:1

# =============================================================================
# Stage 1: "builder". Has uv; installs locked dependencies into /app/.venv.
# Nothing from this stage ships except the files we explicitly copy out.
# =============================================================================
FROM python:3.14-slim AS builder

# Copy the uv binary from its official image (pinned to the same version as CI).
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Install dependencies BEFORE copying our code. Docker caches each layer; this
# one only rebuilds when uv.lock or pyproject.toml change, not on every edit.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev --no-install-project

COPY app ./app

# =============================================================================
# Stage 2: "runtime". Python + venv + code only. No uv, no compilers, no
# dev tools (pytest, ruff, mypy), so it's a smaller image with less to attack.
# =============================================================================
FROM python:3.14-slim AS runtime

# Run as an unprivileged user: if the app is compromised, the attacker isn't root.
RUN groupadd --system app && useradd --system --gid app --no-create-home app

WORKDIR /app
# Files stay owned by root, so the app user can read but not modify its own code.
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

USER app
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
