PNPM := pnpm
UV := uv

BACKEND_DIR := apps/be
FRONTEND_DIR := apps/fe

PY_APP := src.main:app
HOST := 0.0.0.0
PORT := 8000

.PHONY: help setup setup-backend setup-frontend dev dev-be dev-fe test test-backend test-frontend docker-build docker-run

help:
	@echo "Available commands:"
	@echo "  make setup         - Install backend (uv) and frontend (pnpm) dependencies"
	@echo "  make dev           - Run backend and frontend dev servers together"
	@echo "  make dev-be        - Run only the FastAPI backend dev server"
	@echo "  make dev-fe        - Run only the Vite frontend dev server"
	@echo "  make test          - Run all tests (currently stubs)"
	@echo "  make docker-build  - Build the Docker image (backend + static frontend)"
	@echo "  make docker-run    - Run the Docker image on port 8000"

setup: setup-backend setup-frontend

setup-backend:
	cd $(BACKEND_DIR) && $(UV) sync -v

setup-frontend:
	cd $(FRONTEND_DIR) && $(PNPM) install

dev-be: setup-backend
	cd $(BACKEND_DIR) && $(UV) run uvicorn $(PY_APP) --reload --host $(HOST) --port $(PORT)

dev-fe: setup-frontend
	cd $(FRONTEND_DIR) && $(PNPM) run dev

# Runs backend and frontend dev servers in parallel.
# Stop them with Ctrl+C in the terminal.
dev:
	$(MAKE) -j2 dev-be dev-fe

test-backend:
	@echo "Backend tests are not configured yet. Add tests and update Makefile."

test-frontend:
	@echo "Frontend tests are not configured yet. Add tests and update Makefile."

test: test-backend test-frontend

docker-build:
	docker build -t coversify .

docker-run:
	docker run --rm -p 8000:8000 coversify
