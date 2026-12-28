# Canonical commands for humans, agents and CI (SYS-001 §Quality gates).
.DEFAULT_GOAL := help
COMPOSE ?= docker compose
KIT := .claude/skills
REPORTS := $(CURDIR)/reports
SHELLCHECK_IMAGE := koalaman/shellcheck:v0.11.0@sha256:61862eba1fcf09a484ebcc6feea46f1782532571a34ed51fedf90dd25f925a8d
HADOLINT_IMAGE := hadolint/hadolint:v2.14.0@sha256:27086352fd5e1907ea2b934eb1023f217c5ae087992eb59fde121dce9c9ff21e

.PHONY: backup backup-verify build-frontend cert-init check check-backend check-compose check-frontend check-infra check-kit check-types coverage-backend down e2e format-backend format-frontend help hooks lint-backend lint-docker lint-frontend lint-kit lint-shell logs prod-up ps restore rules-backend rules-frontend scan-secrets smoke test-backend-integration test-backend-unit test-frontend-unit test-kit typecheck-backend typecheck-frontend types up

help: ## List targets
	@grep -E '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-26s %s\n", $$1, $$2}'

up: ## Start the dev stack and wait until healthy
	$(COMPOSE) up -d --wait

down: ## Stop the dev stack (keeps volumes)
	$(COMPOSE) down

ps: ## Show service status
	$(COMPOSE) ps

logs: ## Follow logs of all services
	$(COMPOSE) logs -f --tail=100

# --- Gates: one target per check, so CI shows each as its own step (TASK-016) ---------

lint-backend: ## Backend lint (ruff check)
	cd backend && uv run ruff check .

format-backend: ## Backend code style (ruff format --check)
	cd backend && uv run ruff format --check .

typecheck-backend: ## Backend types (mypy strict)
	cd backend && uv run mypy

rules-backend: ## Backend layer and import rules (pyguard, import-linter)
	cd backend && python3 ../$(KIT)/fk-backend/scripts/pyguard.py . && uv run lint-imports

test-backend-unit: ## Backend unit tests (no database); starts the coverage data
	cd backend && uv run pytest -q -m "not integration" --cov-fail-under=0 --junitxml=$(REPORTS)/backend-unit.xml

test-backend-integration: ## Backend integration tests (PostgreSQL via testcontainers); adds to the coverage data
	cd backend && uv run pytest -q -m integration --cov-append --cov-fail-under=0 --junitxml=$(REPORTS)/backend-integration.xml

coverage-backend: ## Combined backend branch coverage >= 90% (run after both test targets)
	cd backend && uv run coverage report --fail-under=90 --skip-covered

check-backend: lint-backend format-backend typecheck-backend rules-backend test-backend-unit test-backend-integration coverage-backend ## Every backend gate

lint-frontend: ## Frontend lint (eslint, no warnings)
	cd frontend && npm run lint

format-frontend: ## Frontend code style (Prettier --check)
	cd frontend && npm run format:check

typecheck-frontend: ## Frontend types (tsc)
	cd frontend && npm run typecheck

test-frontend-unit: ## Frontend unit tests (vitest) with coverage >= 90%
	cd frontend && npx vitest run --coverage --coverage.reporter=text --coverage.reporter=json-summary \
		--reporter=default --reporter=junit --outputFile.junit=$(REPORTS)/frontend-unit.xml

rules-frontend: ## Frontend dependency rules (dependency-cruiser) and security rules (nextguard)
	cd frontend && npm run deps && python3 ../$(KIT)/fk-frontend/security/scripts/nextguard.py .

build-frontend: ## Frontend production build
	cd frontend && npm run build

check-frontend: lint-frontend format-frontend typecheck-frontend test-frontend-unit rules-frontend build-frontend ## Every frontend gate

types: ## Regenerate frontend API types from the backend's OpenAPI (no running api needed)
	bash infra/scripts/api_types.sh write

check-types: ## Frontend API types match the backend contract (ADR-0003)
	bash infra/scripts/api_types.sh check

check-compose: ## Compose files are valid; rule D1 (only nginx publishes ports in prod)
	$(COMPOSE) config -q
	python3 infra/scripts/check_compose_ports.py

lint-kit: ## Kit tests and infra Python scripts: lint and code style (ruff)
	uv run ruff check . && uv run ruff format --check .

test-kit: ## Agent kit tests (fast)
	uv run pytest -q -m "not slow" --junitxml=$(REPORTS)/kit.xml

scan-secrets: ## Secret and Python security scan (fails on high)
	python3 $(KIT)/fk-security/scan/scripts/secscan.py scan . --engines secrets,python --fail-on high

check-kit: lint-kit test-kit scan-secrets ## Every kit gate

lint-shell: ## Shell scripts (shellcheck, warnings and errors), from a pinned image
	git ls-files -z '*.sh' '.githooks/*' | xargs -0 docker run --rm -v "$(CURDIR):/mnt:ro" -w /mnt $(SHELLCHECK_IMAGE) --severity=warning

lint-docker: ## Dockerfiles (hadolint), from a pinned image
	@for f in $$(git ls-files '*Dockerfile'); do echo "hadolint $$f"; docker run --rm -i $(HADOLINT_IMAGE) < "$$f" || exit 1; done

check-infra: lint-shell lint-docker ## Every infra lint gate

smoke: ## Build images, run the prod stack with a self-signed cert, check TLS, BFF, D1, headers
	bash infra/scripts/smoke.sh

e2e: ## Browser tests (Playwright + axe, Chromium) against the dev stack, rebuilt first
	$(COMPOSE) up -d --build --wait
	cd frontend && E2E_BASE_URL=http://127.0.0.1:3000 E2E_BACKEND=1 PLAYWRIGHT_JUNIT_OUTPUT_NAME=$(REPORTS)/e2e.xml \
		npx playwright test --project=chromium --reporter=list,junit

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

hooks: ## Once per clone: install the branch and commit hooks (ADR-0006)
	python3 $(KIT)/fk-git-flow/scripts/gitflow.py install-hooks

check: check-compose check-infra check-backend check-types check-frontend check-kit ## Every gate except e2e and smoke
