#!/usr/bin/env bash
# Apply or take back revisions on the database named by DATABASE_URL. This changes that database:
# it is run by a person, or by an agent only when a person asks for it.
set -euo pipefail

if [[ $# -ne 1 || -z "$1" ]]; then
    echo "usage: $0 head | +N | -N | base | REVISION" >&2
    exit 2
fi
cd "$(dirname "$0")/.."
: "${DATABASE_URL:?DATABASE_URL is not set}"

case "$1" in
    -* | base) .venv/bin/alembic downgrade "$1" ;;
    *) .venv/bin/alembic upgrade "$1" ;;
esac
