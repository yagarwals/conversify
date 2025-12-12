### Stage 1: Build the Vite frontend as static assets (using pnpm)
FROM node:20-alpine AS frontend

WORKDIR /app

# Enable corepack so pnpm is available
RUN corepack enable

# Install frontend dependencies with pnpm
COPY apps/fe/package.json ./apps/fe/
WORKDIR /app/apps/fe
RUN pnpm install

# Copy the rest of the frontend source and build it
COPY apps/fe ./
RUN pnpm run build


### Stage 2: Python backend + serve built frontend statically
FROM python:3.11-slim AS backend

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install uv (Python package/dependency manager)
RUN pip install --no-cache-dir uv

# Copy backend project (pyproject.toml + source)
COPY apps/be ./apps/be

# Copy the built Vite frontend into the backend's static directory
COPY --from=frontend /app/apps/fe/dist ./apps/be/static

WORKDIR /app/apps/be

EXPOSE 8000

RUN uv sync --frozen

CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]


