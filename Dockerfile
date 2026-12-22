# Stage 1: Build the React dashboard
FROM node:22-slim AS dashboard

WORKDIR /dashboard

COPY dashboard/package.json dashboard/package-lock.json ./

RUN npm ci

COPY dashboard/ ./

RUN npm run build


# Stage 2: Build the Python application
FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

COPY app/ ./app/

# Copy the compiled React dashboard
COPY --from=dashboard /dashboard/dist ./dashboard/dist

EXPOSE 10000

CMD ["/bin/sh", "-c", ".venv/bin/uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
