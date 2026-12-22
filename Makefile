# Shortcuts for common project commands. Run `make` or `make help` to list them.
# All commands are meant to be run from the WSL terminal.

.DEFAULT_GOAL := help

# The repo lives on the Windows drive but uv's cache is in WSL; tell uv to copy files
# instead of hard-linking them (hard links can't cross filesystems).
export UV_LINK_MODE := copy

.PHONY: help install lint format test

help: ## List available commands
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-10s %s\n", $$1, $$2}'

install: ## Create .venv from uv.lock and connect the git pre-commit hooks
	uv sync --locked
	uv run pre-commit install

lint: ## Check code for style problems and common bugs (changes nothing)
	uv run ruff check .
	uv run ruff format --check .

format: ## Auto-fix lint problems and format the code
	uv run ruff check --fix .
	uv run ruff format .

test: ## Run the offline unit tests
	uv run pytest
