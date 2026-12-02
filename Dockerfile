
FROM ghcr.io/astral-sh/uv:0.13.9 AS uv

FROM python:3.14-slim

WORKDIR /app

COPY --from=uv /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV PATH="/app/.venv/bin:$PATH"

# Copiamos primero las dependencias para aprovechar la caché de Docker.
COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-install-project --no-dev

# Incorporamos el código de la API.
COPY app/ ./app/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
