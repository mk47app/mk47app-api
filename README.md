# mk47app-api

The mk47app API service. Python 3.12, FastAPI, Poetry.

## Setup

```bash
make setup
```

This creates `.venv`, installs the locked dependencies and installs the pre-commit hooks.

## Commands

| Command | What it does |
|---|---|
| `make check` | Black, Ruff, pyright (strict) and import-linter |
| `make test` | pytest |
| `make run` | Start the service |

## Settings

Settings are environment variables. `make run` exports a local `.env` file if there is one; copy
`.env.example` to start. The service itself does not read `.env`.

| Variable | Default | Meaning |
|---|---|---|
| `APP_ENVIRONMENT` | `local` | Environment name written on each log line |
| `APP_LOG_LEVEL` | `INFO` | Log level |
| `LOG_FORMAT` | `text` | `text` or `json` |
| `APP_HOST` | `127.0.0.1` | Listen address |
| `APP_PORT` | `8000` | Listen port |

Key files and `.env` are ignored by git and must never be committed.

## Layout

`src/main.py` starts the process and `src/app.py` builds the application. The other packages under
`src/` follow the layered layout in `constitution/architecture.mdc`; `.importlinter` enforces it.
