UV := uv
APP := src.main:app
HOST := 0.0.0.0
PORT := 8000

.PHONY: help sync dev run

help:
	@echo "Available commands:"
	@echo "  make sync   - Install/update Python dependencies with uv"
	@echo "  make dev    - Run FastAPI app with uvicorn in reload mode (development)"
	@echo "  make run    - Run FastAPI app with uvicorn (no reload, production-ish)"

sync:
	$(UV) sync

dev:
	$(UV) run uvicorn $(APP) --reload --host $(HOST) --port $(PORT)

run:
	$(UV) run uvicorn $(APP) --host $(HOST) --port $(PORT)


