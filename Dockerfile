
# Stage 1: Build the React dashboard
FROM node:22-slim AS dashboard

WORKDIR /dashboard

COPY dashboard/package.json dashboard/package-lock.json ./

RUN npm ci

COPY dashboard/ ./

RUN npm run build


# Stage 2: Build the Python application
FROM python:3.13-slim

# Install Supervisor to manage multiple processes
RUN apt-get update && apt-get install -y --no-install-recommends supervisor \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install uv
RUN pip install --no-cache-dir uv

# Install Python dependencies
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

# Copy application code
COPY app/ ./app/

# Copy the compiled React dashboard
COPY --from=dashboard /dashboard/dist ./dashboard/dist

# Copy Supervisor configuration
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

EXPOSE 10000

# Start Supervisor, which manages FastAPI and the Gmail poller
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
