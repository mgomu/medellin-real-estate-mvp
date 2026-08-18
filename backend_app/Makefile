.PHONY: setup db-up db-migrate seed run test help

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create venv and install deps
	python3.11 -m venv .venv
	.venv/bin/pip install -r requirements.txt

db-up: ## Start PostgreSQL+PostGIS via Docker
	docker compose up -d

db-migrate: ## Run SQL migrations
	.venv/bin/python run_migrations.py

seed: ## Seed data via API
	.venv/bin/python -m app.seed

run: ## Start the API server
	.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test: ## Quick smoke test (app loads, routes registered)
	.venv/bin/python3.11 test_app.py
