---
contract-version: "3"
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

# TSK-W1-03: sign-in, token and token check

## built

Sign-in at `POST /api/v1/auth/login` for the one test operator, an RS256 token that lasts 12 hours, and an ASGI
middleware that refuses every other path without that token before the body is read (BEH-09, REQ-08, ADR-0001). A
body the framework rejects is answered with the contract's shape and echoes nothing: 401 on sign-in, 422
`INVALID_REQUEST` elsewhere. The framework's default 422 is taken out of the generated API description. A fault during
sign-in is a bare 500.

The tests send real HTTP requests to the service on a loopback port, with no new dependency. Besides the cases, they
check that sign-in is the only public path, the generated description, and the reply to a rejected body outside
sign-in.

## cases

| Case | Test | Failed before the code |
|---|---|---|
| TCS-053 | `tests/unit/test_auth.py::test_tcs_053_sign_in_gives_a_token_that_recording_accepts` | yes |
| TCS-054 | `tests/unit/test_auth.py::test_tcs_054_wrong_sign_in_values_are_one_same_refusal` | yes |
| TCS-056 | `tests/unit/test_auth.py::test_tcs_056_a_refused_token_records_nothing` | yes |
| TCS-060 | `tests/unit/test_auth.py::test_tcs_060_with_no_operator_every_sign_in_and_token_is_refused` | yes |
| TCS-061 | `tests/unit/test_auth.py::test_tcs_061_a_fault_during_sign_in_shows_no_detail` | yes |
| TCS-069 | `tests/unit/test_auth.py::test_tcs_069_a_hash_of_another_password_refuses_the_intended_one` | yes |
| TCS-070 | `tests/unit/test_auth.py::test_tcs_070_each_hash_from_the_script_signs_the_operator_in` | yes |
| TCS-078 | `tests/unit/test_auth.py::test_tcs_078_a_refused_token_is_401_before_the_body_is_judged` | yes |
| TCS-084 | `tests/unit/test_auth.py::test_tcs_084_an_unreadable_sign_in_is_401_with_no_part` | yes |

## deviations

None.

## manifest

```json
{
  "task": "TSK-W1-03",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-MK47APP-002-TSK-W1-03",
  "base": "feature/INIT-MK47APP-002",
  "cases": [
    {
      "case": "TCS-053",
      "test": "tests/unit/test_auth.py::test_tcs_053_sign_in_gives_a_token_that_recording_accepts"
    },
    {
      "case": "TCS-054",
      "test": "tests/unit/test_auth.py::test_tcs_054_wrong_sign_in_values_are_one_same_refusal"
    },
    {
      "case": "TCS-056",
      "test": "tests/unit/test_auth.py::test_tcs_056_a_refused_token_records_nothing"
    },
    {
      "case": "TCS-060",
      "test": "tests/unit/test_auth.py::test_tcs_060_with_no_operator_every_sign_in_and_token_is_refused"
    },
    {
      "case": "TCS-061",
      "test": "tests/unit/test_auth.py::test_tcs_061_a_fault_during_sign_in_shows_no_detail"
    },
    {
      "case": "TCS-069",
      "test": "tests/unit/test_auth.py::test_tcs_069_a_hash_of_another_password_refuses_the_intended_one"
    },
    {
      "case": "TCS-070",
      "test": "tests/unit/test_auth.py::test_tcs_070_each_hash_from_the_script_signs_the_operator_in"
    },
    {
      "case": "TCS-078",
      "test": "tests/unit/test_auth.py::test_tcs_078_a_refused_token_is_401_before_the_body_is_judged"
    },
    {
      "case": "TCS-084",
      "test": "tests/unit/test_auth.py::test_tcs_084_an_unreadable_sign_in_is_401_with_no_part"
    }
  ],
  "files": [
    "src/common/auth/issuance.py",
    "src/common/auth/auth_middleware.py",
    "src/business_services/auth_service.py",
    "src/models/auth_models.py",
    "src/models/reply_models.py",
    "src/api/v1/auth_routes.py",
    "src/utils/__init__.py",
    "src/utils/clock.py",
    "tests/unit/test_auth.py",
    "src/app.py",
    "src/di/dependency_container.py",
    "src/api/v1/error_handlers.py",
    "src/di/modules/business_services_module.py"
  ],
  "commits": [
    "7ec4e95e3306e08f26ab5d58e95900eaaf2791db"
  ],
  "deviations": [],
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
  "callouts": [
    {
      "source": "author",
      "what": "POST /api/v1/offers has no route and there is no offer store yet",
      "effect": "TCS-053 and TCS-078 see only that a good token is not answered 401 (the reply is 404 now), and the 'no row' of TCS-056 and TCS-060 is not observed; the tasks that add the route and the store have to cover it"
    },
    {
      "source": "author",
      "what": "TSK-W1-02's start-up check accepts an RSA key shorter than 2048 bits; the spec states no minimum and src/configs/settings.py is not a file of this task",
      "effect": "unchanged here; it is an open question for the tech lead"
    },
    {
      "source": "author",
      "what": "/docs, /redoc and /openapi.json are now answered 401 without a token, because the spec makes sign-in the only public path",
      "effect": "the generated description cannot be read in a browser without the operator's token"
    },
    {
      "source": "author",
      "what": "the first read of the work-manifest printed more than this task's entry: top-level fields and the entries of TSK-W1-01 and TSK-W1-02, cut short in the output; the run also had CLAUDE.md files and the coordinator's messages in context",
      "effect": "reading wider than the skill's read scope; nothing in the build rests on it"
    }
  ],
  "read": [
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "src/app.py",
    "src/main.py",
    "src/configs/settings.py",
    "src/common/auth/password_hash.py",
    "src/di/dependency_container.py",
    "src/business_services/base_business_service.py",
    "src/logging/setup.py",
    "src/exceptions/base.py",
    "scripts/make_password_hash.py",
    "tests/unit/test_settings.py",
    "tests/unit/test_app_setup.py",
    "Makefile",
    "pyproject.toml",
    ".importlinter",
    "README.md",
    ".harness/profile.yaml",
    "constitution/architecture.mdc",
    "constitution/dependency-injection.mdc",
    "constitution/fail-fast.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/python-imports.mdc",
    "constitution/strong-typing.mdc",
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/forge-reads.md",
    "prayog-skills/references/sources.md"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-03 sign-in, token and token check: INIT-MK47APP-002",
      "head_ref": "initiative/INIT-MK47APP-002-TSK-W1-03",
      "base_ref": "feature/INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
        "src/common/auth/issuance.py",
        "src/common/auth/auth_middleware.py",
        "src/business_services/auth_service.py",
        "src/models/auth_models.py",
        "src/models/reply_models.py",
        "src/api/v1/auth_routes.py",
        "src/utils/__init__.py",
        "src/utils/clock.py",
        "tests/unit/test_auth.py",
        "src/app.py",
        "src/di/dependency_container.py",
        "src/api/v1/error_handlers.py",
        "src/di/modules/business_services_module.py"
      ]
    }
  }
}
```
