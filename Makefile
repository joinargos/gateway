-include .env
export

.DEFAULT_GOAL := help
.PHONY: help setup api-lint api-format api-dev api-test migration-generate

setup: ## Setup the project
	@command -v uv >/dev/null || (echo "uv not installed. Run: curl -LsSf https://astral.sh/uv/install.sh | sh" && exit 1)
	uv python install 3.10
	uv sync --directory api --python 3.10 --all-groups
	mkdir -p api/$$(dirname $(GATEWAY_DATABASE_PATH))
	touch api/$(GATEWAY_DATABASE_PATH)
	uv run --directory api alembic upgrade head

api-lint: ## Api: run ruff and pyright linting checks
	uv run --directory api ruff format --check
	uv run --directory api ruff check
	uv run --directory api pyright

api-format: ## Api: run ruff formatting
	uv run --directory api ruff check --fix
	uv run --directory api ruff format

api-dev: ## Api: run the development server
	uv run --directory api uvicorn gateway.main:app --host $(GATEWAY_API_HOST) --port $(GATEWAY_API_PORT) --reload --reload-dir src

api-test: ## Api: run pytest tests
	uv run --directory api pytest tests

migration-upgrade: ## Upgrade the Alembic migrations
	uv run --directory api alembic upgrade head

migration-downgrade: ## Downgrade the Alembic migrations
	uv run --directory api alembic downgrade -1

migration-generate: ## Generate an Alembic migration (usage: make migration-generate name="migration_name")
	uv run --directory api alembic revision --autogenerate -m "$(name)"

help: ## Show this help
	@echo "Available commands:"
	@grep -E '^[a-zA-Z0-9_-]+:.*##' Makefile \
		| awk -F':.*##' '{printf "  %-20s %s\n", $$1, $$2}'
