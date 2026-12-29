---
contract-version: 3
skill: build-task
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: software-engineer
lane: build
act: code
actor: claude-code
actor-type: agent
on-behalf-of: kmanoj845
contributors: none
model: claude-sonnet-5-6
---

# TSK-W2-01: offer table, keep_by trigger, repository and migration revision

## built

The offer store of the service (BEH-06, BEH-07, BEH-10; REQ-01, REQ-05, REQ-09): the `offers` table as the spec's data
section states it, the initially deferred constraint trigger `offers_keep_by` (SDC-05), `OfferRepository` (`add`, `find`),
`PostgresService`, which refuses to start on a database that is not UTF8 and hides statement parameters in its errors
(BEH-11), the required setting `DATABASE_URL`, the Alembic set-up with its two scripts, and the first revision.
No operation records an offer yet: that is a later task's.

Choices the spec does not name, for the reviewer:

- The setting is `DATABASE_URL` and takes only a `postgresql+asyncpg` URL.
- The trigger reads its limit from the transaction setting `offers.keep_by_limit` and raises SQLSTATE `MK001`.
- A transaction that sets no limit is not judged. TCS-075 and TCS-076 write rows with none. Setting the limit on a
  real write is not part of this task.

The revision `postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py` was made by
`scripts/create_postgres_migration.sh` against an empty throwaway database. It was then edited to add the trigger, its
function and their downgrade, and the repo's `black` pre-commit hook changed its layout. It was applied to no database;
`scripts/run_postgres_migration.sh` was run only without `DATABASE_URL`, where it refuses. The task declares
`postgres_migrations/versions/.gitkeep` and its exit requires this revision.

Proof: `make test` against a throwaway PostgreSQL 16 (`TEST_DATABASE_URL`), 148 passed, none skipped; without the
variable it exits with an error. `make check` passed.

Read scope: all of `spec.md` was read, not only the sections the task's context names, and a search of the work
manifest for this task's id also printed one line of another entry and the line numbers of task ids.

## cases

| Case | Test | Failed before the code |
|---|---|---|
| TCS-043 | `tests/integration/test_offer_store.py::test_tcs_043_the_service_refuses_to_start_on_a_database_that_is_not_utf8` | yes, at import; also with the encoding check removed |
| TCS-074 | `tests/unit/test_settings.py::test_tcs_074_a_missing_or_blank_database_url_is_refused` | not run before the code; fails with the setting given a default |
| TCS-075 | `tests/integration/test_offer_store.py::test_tcs_075_a_row_is_kept_exactly_in_the_table_the_spec_describes` | yes, at import; also with the trigger removed or not deferred |
| TCS-076 | `tests/integration/test_offer_store.py::test_tcs_076_the_store_refuses_every_row_it_must_not_hold` | yes, at import; also with the confirmation check removed |
| TCS-077 | `tests/integration/test_offer_store.py::test_tcs_077_a_commit_past_its_keep_by_limit_keeps_nothing` | yes, at import; also with the trigger removed or not deferred |

## deviations

- Q1 (`task-scope`): `postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py` is a file of this task. The create script
  generated its name, so the work manifest declares only `versions/.gitkeep`. Answered by the decider bot as `acting`,
  not by the owner (https://github.com/mk47app/mk47app-api/issues/10#issuecomment-8183218183). The answer covers this one file.
  The question's target `SDC-08` was chosen at recording, as the spec decision that governs the revision.

## manifest

```json
{
  "task": "TSK-W2-01",
  "wave": 2,
  "flow": "feature",
  "branch": "initiative/INIT-MK47APP-002-TSK-W2-01",
  "base": "feature/INIT-MK47APP-002",
  "cases": [
    {
      "case": "TCS-043",
      "test": "tests/integration/test_offer_store.py::test_tcs_043_the_service_refuses_to_start_on_a_database_that_is_not_utf8"
    },
    {
      "case": "TCS-074",
      "test": "tests/unit/test_settings.py::test_tcs_074_a_missing_or_blank_database_url_is_refused",
      "failed-first": false,
      "why": "its file was not run before the code: the first run stopped at collection errors in other files. Seen failing afterwards with DATABASE_URL given a default (the absent case)"
    },
    {
      "case": "TCS-075",
      "test": "tests/integration/test_offer_store.py::test_tcs_075_a_row_is_kept_exactly_in_the_table_the_spec_describes"
    },
    {
      "case": "TCS-076",
      "test": "tests/integration/test_offer_store.py::test_tcs_076_the_store_refuses_every_row_it_must_not_hold"
    },
    {
      "case": "TCS-077",
      "test": "tests/integration/test_offer_store.py::test_tcs_077_a_commit_past_its_keep_by_limit_keeps_nothing"
    }
  ],
  "files": [
    ".env.example",
    "Makefile",
    "README.md",
    "alembic.ini",
    "postgres_migrations/env.py",
    "postgres_migrations/script.py.mako",
    "postgres_migrations/versions/.gitkeep",
    "postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py",
    "scripts/create_postgres_migration.sh",
    "scripts/run_postgres_migration.sh",
    "src/configs/settings.py",
    "src/database/postgres/repository/base_repository.py",
    "src/database/postgres/repository/offer_repository.py",
    "src/database/postgres/schema/offer_schema.py",
    "src/di/dependency_container.py",
    "src/di/modules/infra_module.py",
    "src/di/modules/repository_module.py",
    "src/infra_services/postgres_service.py",
    "src/models/offer_models.py",
    "tests/_helpers/database.py",
    "tests/integration/test_offer_store.py",
    "tests/unit/test_app_setup.py",
    "tests/unit/test_auth.py",
    "tests/unit/test_migration_revision.py",
    "tests/unit/test_settings.py"
  ],
  "commits": [
    "a783697c909f6df83a0fa9ad2cff653a090bd536"
  ],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "The generated revision is a file of this task, and no other file or revision (decider bot, answered-by acting, https://github.com/mk47app/mk47app-api/issues/10#issuecomment-8183218183)",
      "files": [
        "postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py"
      ]
    }
  ],
  "read": [
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/forge-reads.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/delivery-contract.yaml",
    ".harness/profile.yaml",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "constitution/database-migrations.mdc",
    "constitution/repository-pattern.mdc",
    "constitution/infra-services.mdc",
    "constitution/dependency-injection.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/strong-typing.mdc",
    "constitution/fail-fast.mdc",
    "constitution/python-imports.mdc",
    "constitution/python-tooling.mdc",
    "constitution/architecture.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/spec-driven-development.mdc",
    "README.md",
    "Makefile",
    ".env.example",
    ".importlinter",
    "pyproject.toml",
    "src/app.py",
    "src/main.py",
    "src/configs/settings.py",
    "src/di/dependency_container.py",
    "src/di/modules/business_services_module.py",
    "src/infra_services/base_infra_service.py",
    "tests/unit/test_app_setup.py",
    "tests/unit/test_settings.py",
    "tests/unit/test_auth.py",
    "alembic.ini",
    "postgres_migrations/env.py",
    "postgres_migrations/script.py.mako",
    "postgres_migrations/versions/.gitkeep",
    "postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py",
    "scripts/create_postgres_migration.sh",
    "scripts/run_postgres_migration.sh",
    "src/database/postgres/repository/base_repository.py",
    "src/database/postgres/repository/offer_repository.py",
    "src/database/postgres/schema/offer_schema.py",
    "src/di/modules/infra_module.py",
    "src/di/modules/repository_module.py",
    "src/infra_services/postgres_service.py",
    "src/models/offer_models.py",
    "tests/_helpers/database.py",
    "tests/integration/test_offer_store.py",
    "tests/unit/test_migration_revision.py",
    "prayog-skills/references/stop.md"
  ],
  "sources": [
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9",
      "status": "signed"
    },
    {
      "artifact": "test-cases",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9",
      "status": "signed"
    },
    {
      "artifact": "plan",
      "repo": "mk47app/mk47app-design",
      "path": "docs/plan/INIT-MK47APP-002.md",
      "commit": "ebb9443c42f6e8cdbca65d96d092cb743ea5846b",
      "status": "signed"
    },
    {
      "artifact": "contract",
      "repo": "mk47app/mk47app-api",
      "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9",
      "status": "signed"
    }
  ],
  "callouts": [],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W2-01 offer table, keep_by trigger, repository and migration revision: INIT-MK47APP-002",
      "head_ref": "initiative/INIT-MK47APP-002-TSK-W2-01",
      "base_ref": "feature/INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-01.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-01.md",
        ".env.example",
        "Makefile",
        "README.md",
        "alembic.ini",
        "postgres_migrations/env.py",
        "postgres_migrations/script.py.mako",
        "postgres_migrations/versions/.gitkeep",
        "postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py",
        "scripts/create_postgres_migration.sh",
        "scripts/run_postgres_migration.sh",
        "src/configs/settings.py",
        "src/database/postgres/repository/base_repository.py",
        "src/database/postgres/repository/offer_repository.py",
        "src/database/postgres/schema/offer_schema.py",
        "src/di/dependency_container.py",
        "src/di/modules/infra_module.py",
        "src/di/modules/repository_module.py",
        "src/infra_services/postgres_service.py",
        "src/models/offer_models.py",
        "tests/_helpers/database.py",
        "tests/integration/test_offer_store.py",
        "tests/unit/test_app_setup.py",
        "tests/unit/test_auth.py",
        "tests/unit/test_migration_revision.py",
        "tests/unit/test_settings.py"
      ]
    }
  }
}
```

## Q1 — the generated revision file · round 1, 1 of 1

- question: Is the generated revision `postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py` a file of build task TSK-W2-01?
- scenario: the create script named the revision at build time (decision SDC-08: a test reads it, no agent applies it), so the work manifest could not list it, and the check refuses it.
- example: TSK-W2-01 also includes `postgres_migrations/versions/20261229_fd8cc1f72b12_create_offers_table.py`, the revision its exit criteria require.
- recommendation: A — the file is what the exit criteria ask for, and nothing else in the scope of the task changes.
- rests-on: the exit criteria require a revision under `postgres_migrations/versions/` made by the create script [observed: docs/spec/INIT-MK47APP-002/manifest.yaml]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Record a task-scope deviation that adds this one file | Meets the exit criterion with no spec change | The declared list is widened after the spec was signed |
| **B** | Reopen the spec to declare it | The manifest is exact | The spec lane runs again for a name known only from this build |
| **C** | Leave the revision out of this task | Stays inside the declared list | Fails the exit criterion |

- raiser: software-engineer
- blocks: true
- kind: task-scope
- answer: A. Record a task-scope deviation that adds this one file to TSK-W2-01. It covers no other file and no other revision. (Decider bot, https://github.com/mk47app/mk47app-api/issues/10#issuecomment-8183218183)
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SDC-08
