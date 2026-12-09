# Canonical commands for humans, agents and CI (SYS-001 §Quality gates).
.DEFAULT_GOAL := help
COMPOSE ?= docker compose
KIT := .claude/skills

.PHONY: help up down ps logs types check check-backend check-frontend check-compose check-kit check-types smoke e2e prod-up cert-init hooks backup backup-verify restore

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-15s %s\n", $$1, $$2}'

up: ## Start the dev stack and wait until healthy
	$(COMPOSE) up -d --wait

down: ## Stop the dev stack (keeps volumes)
	$(COMPOSE) down

ps: ## Show service status
	$(COMPOSE) ps

logs: ## Follow logs of all services
	$(COMPOSE) logs -f --tail=100

check-backend: ## Backend gates: format, lint, types, layer rules, tests + coverage
	cd backend && uv run ruff format --check . && uv run ruff check . && uv run mypy
	cd backend && python3 ../$(KIT)/fk-py-quality/scripts/pyguard.py . && uv run lint-imports
	cd backend && uv run pytest -q

check-frontend: ## Frontend gates: lint, types, unit tests + coverage, dependency rules, nextguard, build
	cd frontend && npm run check
	cd frontend && python3 ../$(KIT)/fk-next-security/scripts/nextguard.py .
	cd frontend && npm run build

types: ## Regenerate frontend API types from the backend's OpenAPI (no running api needed)
	bash infra/scripts/api_types.sh write

check-types: ## Frontend API types match the backend contract (ADR-0003)
	bash infra/scripts/api_types.sh check

check-compose: ## Compose files are valid; rule D1 (only nginx publishes ports in prod)
	$(COMPOSE) config -q
	python3 infra/scripts/check_compose_ports.py

check-kit: ## Agent kit tests (fast) and security scan
	uv run pytest -q -m "not slow"
	python3 $(KIT)/fk-sec-scan/scripts/secscan.py scan . --engines secrets,python --fail-on high

smoke: ## Build images, run the prod stack with a self-signed cert, check TLS, BFF, D1, headers
	bash infra/scripts/smoke.sh

e2e: ## Browser tests (Playwright + axe, Chromium) against the dev stack, rebuilt first
	$(COMPOSE) up -d --build --wait
	cd frontend && E2E_BASE_URL=http://127.0.0.1:3000 E2E_BACKEND=1 npx playwright test --project=chromium

prod-up: ## On the server: start or update the production stack
	$(COMPOSE) -f compose.yaml -f compose.prod.yaml up -d --build --wait

cert-init: ## On the server, once: first Let's Encrypt certificate (DOMAIN, ACME_EMAIL)
	bash infra/scripts/cert-init.sh

backup: ## Dump the database to backups/ (prod: COMPOSE_FILES="-f compose.yaml -f compose.prod.yaml")
	bash infra/scripts/db_backup.sh backup

backup-verify: ## Restore the newest backup into a scratch database and compare it with the live one
	bash infra/scripts/db_backup.sh verify

restore: ## Replace the database contents with FILE=backups/<name>.dump (asks for --yes)
	bash infra/scripts/db_backup.sh restore "$(FILE)" $(if $(YES),--yes,)

hooks: ## Once per clone: install the branch and commit hooks (ADR-0005)
	python3 $(KIT)/fk-git-flow/scripts/gitflow.py install-hooks

check: check-compose check-backend check-types check-frontend check-kit ## Every gate except e2e and smoke
