#!/usr/bin/env bash
# Write a new revision from the ORM metadata (Alembic autogenerate). Applies nothing.
# Needs DATABASE_URL, naming a database that is already at head.
set -euo pipefail

if [[ $# -ne 1 || -z "$1" ]]; then
    echo "usage: $0 \"description\"" >&2
    exit 2
fi
cd "$(dirname "$0")/.."
: "${DATABASE_URL:?DATABASE_URL is not set}"

.venv/bin/alembic revision --autogenerate -m "$1"
