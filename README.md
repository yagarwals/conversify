## Monorepo (Turborepo + Vite + Python backend)

This repository is a minimal Turborepo monorepo with:

- `apps/fe`: Vite + React frontend
- `apps/be`: Python (FastAPI) backend

### Getting started

Install Node dependencies (from repo root):

```bash
npm install
```

Run all apps in dev mode via Turborepo:

```bash
npm run dev
```

### Frontend (Vite)

From repo root:

```bash
cd apps/fe
npm install
npm run dev
```

### Backend (Python / FastAPI with uv)

From repo root:

```bash
cd apps/be
uv sync
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Docker (backend)

Build and run the backend container from the repo root:

```bash
docker build -t coversify-api .
docker run --rm -p 8000:8000 coversify-api
```


