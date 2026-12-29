.PHONY: setup check format lint types layers test run

setup:
	@bash scripts/setup_dev.sh

# Run everything; use this before committing.
check: format lint types layers

format:
	.venv/bin/black --line-length 100 src/ tests/

lint:
	.venv/bin/ruff check --fix src/ tests/

types:
	.venv/bin/pyright

layers:
	.venv/bin/lint-imports

# The store is tested against a real PostgreSQL 16; without one the run fails and skips nothing.
test:
	@test -n "$$TEST_DATABASE_URL" || { echo "TEST_DATABASE_URL is not set" >&2; exit 1; }
	.venv/bin/pytest tests/ -v --ignore=tests/debug/ --ignore=tests/verify/ --ignore=tests/e2e/

# Exports .env, when there is one, into the service environment.
run:
	set -a; if [ -f .env ]; then . ./.env; fi; set +a; .venv/bin/python -m src.main
