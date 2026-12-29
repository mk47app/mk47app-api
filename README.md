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
| `make test` | pytest; needs `TEST_DATABASE_URL` |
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
| `SHOP_NAME` | none, required | The test shop's name |
| `SHOP_TIME_ZONE` | none, required | The shop's IANA time zone name |
| `JWT_PRIVATE_KEY_PATH` | none, required | PEM file of the RSA private key that signs sign-in tokens, not encrypted |
| `JWT_PUBLIC_KEY_PATH` | none, required | PEM file of the matching public key |
| `OPERATOR_USERNAME` | none | The test operator's username, never a real person's name |
| `OPERATOR_PASSWORD_HASH` | none | Salted scrypt hash of the test operator's password |
| `DATABASE_URL` | none, required | The offer store, as `postgresql+asyncpg://USER:PASSWORD@HOST:PORT/DATABASE` |

The service refuses to start on a missing, blank or unusable value, naming the setting and never its
value. The one exception is the operator: with both `OPERATOR_USERNAME` and `OPERATOR_PASSWORD_HASH`
absent or blank it starts and logs a warning. Setting only one of them is refused.

### Keys and password hash

Make a key pair for each place the service runs:

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out private.pem
openssl pkey -in private.pem -pubout -out public.pem
```

Make the value of `OPERATOR_PASSWORD_HASH`. The script asks for the password, or reads one line from
standard input; it takes no arguments.

```bash
.venv/bin/python scripts/make_password_hash.py
```

Key files and `.env` are ignored by git and must never be committed.

## Database

The offers are kept in PostgreSQL 16, in a database encoded as `UTF8`; the service refuses to start
on any other encoding.

### Tests

`make test` needs `TEST_DATABASE_URL`, a `postgresql+asyncpg://` URL of a PostgreSQL 16 whose user
may create and drop databases. The tests make their own throwaway databases there and drop them.
Without the variable the run fails; no test is skipped.

### Migrations

Both scripts read `DATABASE_URL` from the environment (they do not read `.env`).

```bash
./scripts/create_postgres_migration.sh "description"   # writes a revision to review
./scripts/run_postgres_migration.sh head               # applies it; -1 takes one back
```

The create script needs the database to be at head already. Applying a revision changes a live
database: a person does it, or an agent only when a person asks for it in that session.

## Layout

`src/main.py` starts the process and `src/app.py` builds the application. The other packages under
`src/` follow the layered layout in `constitution/architecture.mdc`; `.importlinter` enforces it.
