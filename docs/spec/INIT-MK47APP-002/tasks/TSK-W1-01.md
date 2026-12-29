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

## built

The service skeleton for REQ-01: a Poetry project with its lock file, the make targets
(`setup`, `check`, `test`, `run`), strict pyright, import-linter layer contracts and pre-commit hooks;
settings read from the environment; loguru logging with `diagnose` and `backtrace` off, which serves
BEH-11 (a logged traceback holds no value the failing code held); the injector container, the application
factory and the Uvicorn entry point over h11; the empty layer packages and service base classes; and
git ignore rules for `.env` and key files.

Proof, run on resume at 01163b5: `make check && make test` passed (Black, Ruff, pyright with 0 errors,
3 import contracts kept, 20 tests passed). `make setup` was not re-run on resume.

The task branch also carries a merge of `develop` (01163b5, the prayog-skills pin fix). It is not a task
commit. `.gitmodules` and `prayog-skills` show in the diff against `feature/INIT-MK47APP-002` until that pin reaches it
(pull request #16).

About `read` below: it lists the files the resume run that wrote this record opened. Instructions the
runtime loaded into its context (the workspace `CLAUDE.md`, user instructions, memory index) were not
opened as files. Earlier runs' reads are not in this list; ticket #6 records them, including the
constitution and forge skills, and a read of `.claude/skills/sync-board/SKILL.md` by an earlier resume
run, which is outside build-task's read scope. That read came after the task commit (1188f97). No owner
answer about it is on the ticket.

## cases

| Case | Test | Before the code |
|---|---|---|
| TCS-081 | `tests/unit/test_app_setup.py::test_tcs_081_logged_traceback_holds_no_values_of_the_failing_code` | Not recorded as seen failing. On resume it failed (text and json) with `diagnose=True` in a scratch copy, and passes on the branch. |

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
      "why": "No record shows it was seen failing before the code. Shown on resume that it can fail: in a scratch copy of the code with diagnose=True in src/logging/setup.py, both the text and json variants failed on the held shop value appearing in the output."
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
  "commits": [
    "1188f97e77aa9aa1bc7c706f8504b25685359e8e"
  ],
  "deviations": [],
  "read": [
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/stop.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/sources.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    ".env.example",
    ".gitignore",
    ".importlinter",
    ".pre-commit-config.yaml",
    "Makefile",
    "README.md",
    "pyproject.toml",
    "pyrightconfig.json",
    "scripts/setup_dev.sh",
    "src/app.py",
    "src/business_services/base_business_service.py",
    "src/configs/settings.py",
    "src/di/dependency_container.py",
    "src/exceptions/base.py",
    "src/infra_services/base_infra_service.py",
    "src/logging/setup.py",
    "src/main.py",
    "tests/unit/test_app_setup.py"
  ],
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
  },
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
    }
  ],
  "callouts": []
}
```
