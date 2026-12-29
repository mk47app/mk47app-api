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

# TSK-W1-02: settings, start-up refusals and the password hash script

## built

The service now reads the test shop, the token key pair and the test operator from settings with no
value in code, and refuses to start on a missing, blank or unusable one, naming the setting and never
its value (ACT-13, REQ-08, REQ-11; BEH-03, BEH-09). With both operator values absent or blank it
starts and logs one WARNING naming both (SDC-09). `scripts/make_password_hash.py` makes the salted
scrypt hash from a prompt or standard input and takes no argument (SDC-04). The database URL case of
ACT-13 is left to TSK-W2-01.

Choices the spec does not fix:

- The new settings are a separate `ServiceSettings` model, loaded by `create_app()`.
- The hash is stored as `scrypt:<salt>:<key>` with n=2^14, r=8, p=5, so a shell reading `.env` leaves it as it is.
- No minimum RSA key size is enforced beyond the library's own.

## cases

| Case | Test | Failed without the behaviour |
|---|---|---|
| TCS-066 | `tests/unit/test_settings.py::test_tcs_066_an_unusable_shop_setting_is_refused` | yes |
| TCS-067 | `tests/unit/test_settings.py::test_tcs_067_an_unusable_key_is_refused` | yes |
| TCS-068 | `tests/unit/test_settings.py::test_tcs_068_only_one_operator_value_is_refused` | yes |
| TCS-071 | `tests/unit/test_settings.py::test_tcs_071_the_script_takes_no_password_argument` | yes |
| TCS-079 | `tests/unit/test_settings.py::test_tcs_079_no_operator_starts_with_one_warning` | yes |
| TCS-080 | `tests/unit/test_settings.py::test_tcs_080_hashes_from_the_script_are_salted_and_start_the_service` | yes |

Before the code, the test module failed at collection (`src.common.auth` did not exist). Each case was
then also seen to fail on its own assertions in a scratch copy of the committed code: with the
settings check removed from `create_app()` (TCS-066, TCS-067, TCS-068, TCS-079), with the script
hashing its argument (TCS-071), and with a fixed salt (TCS-080).

## deviations

Q1 (task-scope, answered by the decider acting): `tests/unit/test_app_setup.py` was also edited, only
to supply valid test settings to the one test that starts the application. Its assertions and every
other test are unchanged.

`prayog ask record` refused the Q1 question block (`bad-target`, then `untargeted`), so the answer is
recorded only as a deviation.

## manifest

```json
{
  "task": "TSK-W1-02",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-MK47APP-002-TSK-W1-02",
  "base": "feature/INIT-MK47APP-002",
  "cases": [
    {
      "case": "TCS-066",
      "test": "tests/unit/test_settings.py::test_tcs_066_an_unusable_shop_setting_is_refused"
    },
    {
      "case": "TCS-067",
      "test": "tests/unit/test_settings.py::test_tcs_067_an_unusable_key_is_refused"
    },
    {
      "case": "TCS-068",
      "test": "tests/unit/test_settings.py::test_tcs_068_only_one_operator_value_is_refused"
    },
    {
      "case": "TCS-071",
      "test": "tests/unit/test_settings.py::test_tcs_071_the_script_takes_no_password_argument"
    },
    {
      "case": "TCS-079",
      "test": "tests/unit/test_settings.py::test_tcs_079_no_operator_starts_with_one_warning"
    },
    {
      "case": "TCS-080",
      "test": "tests/unit/test_settings.py::test_tcs_080_hashes_from_the_script_are_salted_and_start_the_service"
    }
  ],
  "files": [
    ".env.example",
    "README.md",
    "scripts/make_password_hash.py",
    "src/app.py",
    "src/common/auth/__init__.py",
    "src/common/auth/password_hash.py",
    "src/configs/settings.py",
    "tests/unit/test_app_setup.py",
    "tests/unit/test_settings.py"
  ],
  "commits": [
    "9626487f7ae9d6633ddc122fdd63427c2c75edc5"
  ],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "Also edit tests/unit/test_app_setup.py, only to supply valid test settings to test_the_application_starts_and_stops_its_services_in_order and to clear the cached ServiceSettings; every assertion and every other test unchanged",
      "files": [
        "tests/unit/test_app_setup.py"
      ]
    }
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
  "read": [
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    ".claude/skills/commit-workspace/references/output-template.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/forge-reads.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/delivery-contract.yaml",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
    "src/configs/settings.py",
    "src/app.py",
    "src/main.py",
    "src/exceptions/base.py",
    "tests/unit/test_app_setup.py",
    ".env.example",
    "README.md",
    "pyproject.toml",
    "Makefile",
    ".importlinter",
    ".harness/profile.yaml",
    "constitution/architecture.mdc",
    "constitution/fail-fast.mdc",
    "constitution/strong-typing.mdc",
    "constitution/python-tooling.mdc",
    "constitution/python-imports.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/logging-loguru.mdc"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-02 settings, start-up refusals and the password hash script: INIT-MK47APP-002",
      "head_ref": "initiative/INIT-MK47APP-002-TSK-W1-02",
      "base_ref": "feature/INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-02.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-02.md",
        ".env.example",
        "README.md",
        "scripts/make_password_hash.py",
        "src/app.py",
        "src/common/auth/__init__.py",
        "src/common/auth/password_hash.py",
        "src/configs/settings.py",
        "tests/unit/test_app_setup.py",
        "tests/unit/test_settings.py"
      ]
    }
  }
}
```
