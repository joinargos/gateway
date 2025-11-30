-include .env
export

.DEFAULT_GOAL := help
.PHONY: help setup api-lint api-format api-dev

setup: ## Setup the project
	@command -v uv >/dev/null || (echo "uv not installed. Run: curl -LsSf https://astral.sh/uv/install.sh | sh" && exit 1)
	uv python install 3.10
	uv sync --directory api --python 3.10 --all-groups

api-lint: ## Api: run ruff and pyright linting checks
	uv run --directory api ruff format --check
	uv run --directory api ruff check
	uv run --directory api pyright

api-format: ## Api: run ruff formatting
	uv run --directory api ruff check --fix
	uv run --directory api ruff format

api-dev: ## Api: run the development server
	uv run --directory api uvicorn gateway.main:app --host $(GATEWAY_API_HOST) --port $(GATEWAY_API_PORT) --reload --reload-dir src

help: ## Show this help
	@echo "Available commands:"
	@grep -E '^[a-zA-Z0-9_-]+:.*##' Makefile \
		| awk -F':.*##' '{printf "  %-18s %s\n", $$1, $$2}'
