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
model: claude-sonnet-5-6
---

# Task record: TSK-W1-01, set up the service

## built

The service set-up of REQ-01, laid out as SDC-01 says: the Python 3.12 Poetry project with a committed lock, the
`make` targets, the layer packages with their import-linter contracts, pyright in strict mode, settings read once from
the environment, the injector container, the FastAPI application factory, the Uvicorn entry point over `h11`, and
loguru logging with `diagnose` and `backtrace` off (BEH-11). Git ignores `.env` files and key files.

The code is commit 1c55d38. This record was written by a later run that did not write that code.

On a fresh clone of 1c55d38, `make setup`, `make check` and `make test` (20 passed) succeeded, the three
import-linter contracts were kept, pyright reported no errors and `make check` changed no file.

### Reads

The `read` list below holds the files this run opened. The plan and the contract are in `sources` as `prayog upstream`
printed them; this run did not open either. Outside the `read` list:

- The harness put the project's `CLAUDE.md` (one folder above the repo), the user's own `CLAUDE.md` and the agent's
  memory index into this run's context at start. This run did not open them.
- This run read ticket #6, which tells the history of earlier runs, and was given no earlier task record.
- An earlier run of this task read `.claude/skills/sync-board/SKILL.md`, after the code was committed. Ticket #6
  records the owner's acceptance of that read, as posted by the coordinator's agent.
- An earlier run listed `../CLAUDE.md` in its record and `prayog check` refused it. That stop on ticket #6 is still
  open and is for the owner to settle. This record does not settle it.

## cases

| Case | Test | Seen failing |
|---|---|---|
| TCS-081 | `tests/unit/test_app_setup.py::test_tcs_081_logged_traceback_holds_no_values_of_the_failing_code` | Not before the code. In a throwaway clone with `diagnose=True`, both forms (text and json) failed. |

## deviations

None.

## manifest

```json
{
  "task": "TSK-W1-01",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-MK47APP-002-TSK-W1-01",
  "base": "feature/INIT-MK47APP-002",
  "cases": [
    {
      "case": "TCS-081",
      "test": "tests/unit/test_app_setup.py::test_tcs_081_logged_traceback_holds_no_values_of_the_failing_code",
      "failed-first": false,
      "why": "The run that wrote this record did not build the code, so it did not see the test fail before it. In a throwaway clone of 1c55d38 with diagnose turned on in src/logging/setup.py, both forms of the test failed."
    }
  ],
  "files": [
    ".env.example",
    ".gitignore",
    ".importlinter",
    ".pre-commit-config.yaml",
    "Makefile",
    "README.md",
    "poetry.lock",
    "pyproject.toml",
    "pyrightconfig.json",
    "scripts/setup_dev.sh",
    "src/__init__.py",
    "src/api/__init__.py",
    "src/api/v1/__init__.py",
    "src/app.py",
    "src/business_services/__init__.py",
    "src/business_services/base_business_service.py",
    "src/common/__init__.py",
    "src/configs/__init__.py",
    "src/configs/settings.py",
    "src/database/__init__.py",
    "src/database/postgres/__init__.py",
    "src/database/postgres/repository/__init__.py",
    "src/database/postgres/schema/__init__.py",
    "src/di/__init__.py",
    "src/di/dependency_container.py",
    "src/di/modules/__init__.py",
    "src/exceptions/__init__.py",
    "src/exceptions/base.py",
    "src/infra_services/__init__.py",
    "src/infra_services/base_infra_service.py",
    "src/logging/__init__.py",
    "src/logging/setup.py",
    "src/main.py",
    "src/models/__init__.py",
    "tests/unit/test_app_setup.py"
  ],
  "commits": ["1c55d38c3afe22b5e929f3bc448278f55ff72c5c"],
  "deviations": [],
  "read": [
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/sources.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    ".gitignore",
    ".importlinter",
    "Makefile",
    "pyproject.toml",
    "pyrightconfig.json",
    "scripts/setup_dev.sh",
    "src/app.py",
    "src/main.py",
    "src/configs/settings.py",
    "src/di/dependency_container.py",
    "src/logging/setup.py",
    "tests/unit/test_app_setup.py"
  ],
  "sources": [
    {"artifact": "work-manifest", "repo": "mk47app/mk47app-api", "path": "docs/spec/INIT-MK47APP-002/manifest.yaml", "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9", "status": "signed"},
    {"artifact": "test-cases", "repo": "mk47app/mk47app-api", "path": "docs/spec/INIT-MK47APP-002/test-cases.md", "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9", "status": "signed"},
    {"artifact": "plan", "repo": "mk47app/mk47app-design", "path": "docs/plan/INIT-MK47APP-002.md", "commit": "ebb9443c42f6e8cdbca65d96d092cb743ea5846b", "status": "signed"},
    {"artifact": "contract", "repo": "mk47app/mk47app-api", "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md", "commit": "9e0b774aeb16556d8dc9ef29343286e095a48aa9", "status": "signed"}
  ],
  "callouts": [],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-01 set up the service: INIT-MK47APP-002",
      "head_ref": "initiative/INIT-MK47APP-002-TSK-W1-01",
      "base_ref": "feature/INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-01.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-01.md",
        ".env.example",
        ".gitignore",
        ".importlinter",
        ".pre-commit-config.yaml",
        "Makefile",
        "README.md",
        "poetry.lock",
        "pyproject.toml",
        "pyrightconfig.json",
        "scripts/setup_dev.sh",
        "src/__init__.py",
        "src/api/__init__.py",
        "src/api/v1/__init__.py",
        "src/app.py",
        "src/business_services/__init__.py",
        "src/business_services/base_business_service.py",
        "src/common/__init__.py",
        "src/configs/__init__.py",
        "src/configs/settings.py",
        "src/database/__init__.py",
        "src/database/postgres/__init__.py",
        "src/database/postgres/repository/__init__.py",
        "src/database/postgres/schema/__init__.py",
        "src/di/__init__.py",
        "src/di/dependency_container.py",
        "src/di/modules/__init__.py",
        "src/exceptions/__init__.py",
        "src/exceptions/base.py",
        "src/infra_services/__init__.py",
        "src/infra_services/base_infra_service.py",
        "src/logging/__init__.py",
        "src/logging/setup.py",
        "src/main.py",
        "src/models/__init__.py",
        "tests/unit/test_app_setup.py"
      ]
    }
  }
}
```
