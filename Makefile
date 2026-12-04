# VoiceGuard AI - developer shortcuts. Recipes use tabs.
PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

.PHONY: help install install-frontend run-backend run-frontend test test-unit test-integration test-invariants test-adversarial benchmark up down clean

help:
	@echo "make install            Create venv and install backend deps"
	@echo "make install-frontend   npm ci in src/frontend"
	@echo "make run-backend        Start FastAPI on :8000 (reload)"
	@echo "make run-frontend       Start Vite dev server on :5173"
	@echo "make test               Run all tests except performance"
	@echo "make benchmark          Run the benchmark suite (Phase 7)"
	@echo "make up / make down     Docker Compose build+run / clean shutdown"

install:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r src/backend/requirements-dev.txt

install-frontend:
	cd src/frontend && npm ci

run-backend:
	cd src/backend && ../../$(BIN)/uvicorn app.main:app --reload --port 8000

run-frontend:
	cd src/frontend && npm run dev

test:
	$(BIN)/pytest -m "not performance"

test-unit:
	$(BIN)/pytest tests/unit

test-integration:
	$(BIN)/pytest tests/integration

test-invariants:
	$(BIN)/pytest tests/invariants

test-adversarial:
	$(BIN)/pytest tests/adversarial

benchmark:
	$(BIN)/python tests/performance/benchmark.py

up:
	docker compose up --build

down:
	docker compose down --remove-orphans

clean:
	rm -rf $(VENV) .pytest_cache src/frontend/dist src/frontend/node_modules data
