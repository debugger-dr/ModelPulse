.DEFAULT_GOAL := help
BACKEND := backend

.PHONY: help install lint format typecheck boundaries test check precommit up down migrate

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

install: ## Install backend with dev extras and pre-commit hooks
	cd $(BACKEND) && pip install -e ".[dev]"
	pre-commit install

lint: ## Run ruff lint
	cd $(BACKEND) && ruff check .

format: ## Apply ruff formatting
	cd $(BACKEND) && ruff format .

typecheck: ## Run mypy in strict mode
	cd $(BACKEND) && mypy

boundaries: ## Verify import-linter contracts
	cd $(BACKEND) && lint-imports

test: ## Run the test suite
	cd $(BACKEND) && pytest

check: lint typecheck boundaries test ## Run the full quality gate

precommit: ## Run all pre-commit hooks against all files
	pre-commit run --all-files

up: ## Start the local stack
	docker compose up -d --build

down: ## Stop the local stack
	docker compose down -v

migrate: ## Apply database migrations
	cd $(BACKEND) && alembic upgrade head
