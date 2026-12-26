# Shortcuts for common project commands. Run `make` or `make help` to list them.
# All commands are meant to be run from the WSL terminal.

.DEFAULT_GOAL := help

# The repo lives on the Windows drive but uv's cache is in WSL; tell uv to copy files
# instead of hard-linking them (hard links can't cross filesystems).
export UV_LINK_MODE := copy

.PHONY: help install up down lint format test clean

help: ## List available commands
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-10s %s\n", $$1, $$2}'

install: ## Create .venv from uv.lock and connect the git pre-commit hooks
	uv sync --locked
	uv run pre-commit install

up: ## Start storage and PostgreSQL, and wait until they are ready
	@test -f .env || { echo "No .env file. Run: cp .env.example .env, then fill in the credentials."; exit 1; }
	docker compose up -d --wait storage postgres
	@# Creates any missing buckets; run separately so a failure here also fails `make up`
	docker compose run --rm storage-init
	@echo "Ready. Data lake console: http://localhost:9001/rustfs/console/"

down: ## Stop the services (the data is kept)
	docker compose down

lint: ## Check code for style problems and common bugs (changes nothing)
	uv run ruff check .
	uv run ruff format --check .

format: ## Auto-fix lint problems and format the code
	uv run ruff check --fix .
	uv run ruff format .

test: ## Run the offline unit tests
	uv run pytest

clean: ## Delete Python and tool caches (never touches data, .env or .venv)
	find . -path ./.venv -prune -o -path ./.git -prune -o -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache
