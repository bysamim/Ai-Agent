SHELL := /bin/bash
.DEFAULT_GOAL := help

.PHONY: help doctor bootstrap format lint typecheck test-unit test-integration
.PHONY: test-database test-e2e test build policy check
.PHONY: services-up services-status services-down
.PHONY: ollama-start ollama-status ollama-stop ollama-verify
.PHONY: benchmark-model

help: ## List supported commands.
	@./scripts/quality/help.sh

doctor: ## Inspect host and project prerequisites without mutation.
	@./scripts/doctor.sh

bootstrap: ## Install frozen Python and frontend project dependencies.
	@./scripts/bootstrap.sh

format: ## Apply Python and frontend formatters.
	@./scripts/quality/format.sh

lint: ## Run Python and frontend linters without mutation.
	@./scripts/quality/lint.sh

typecheck: ## Run strict Python and TypeScript checks.
	@./scripts/quality/typecheck.sh

test-unit: ## Run fast Python and frontend unit tests.
	@./scripts/quality/test-unit.sh

test-integration: ## Run non-database integration and contract tests.
	@./scripts/quality/test-integration.sh

test-database: ## Start, migrate, and test real PostgreSQL; preserve data.
	@./scripts/database/check-persistence.sh

test-e2e: ## Report the intentionally deferred browser suite.
	@./scripts/quality/test-e2e.sh

test: ## Run the normal backend/frontend test gate.
	@./scripts/quality/test.sh

build: ## Build Python packages and the production dashboard.
	@./scripts/quality/build.sh

policy: ## Validate repository locks, docs, secrets, architecture, and API drift.
	@./scripts/quality/policy.sh

check: ## Run the complete stateless CI-equivalent gate.
	@./scripts/quality/check.sh

services-up: ## Configure, start, and migrate PostgreSQL.
	@./scripts/database/configure.sh
	@./scripts/database/start.sh
	@./scripts/database/migrate.sh upgrade head

services-status: ## Inspect PostgreSQL service state.
	@./scripts/database/status.sh

services-down: ## Stop PostgreSQL without deleting its volume.
	@./scripts/database/stop.sh

ollama-start: ## Start the pinned Ollama server on loopback.
	@./scripts/ollama/start.sh

ollama-status: ## Inspect the project-managed Ollama server.
	@./scripts/ollama/status.sh

ollama-stop: ## Stop the project-managed Ollama server.
	@./scripts/ollama/stop.sh

ollama-verify: ## Verify Ollama version, API, and loopback binding.
	@./scripts/ollama/verify.sh

benchmark-model: ## Run the fixed local V1 chat-model benchmark.
	@./scripts/benchmarks/model-chat.sh
