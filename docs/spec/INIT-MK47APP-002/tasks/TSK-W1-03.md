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

After the change review's findings at head `e142b61` (pull request #20), two things changed. The log half of TCS-061
could not fail, because the service started before the output was captured; the test now starts the service itself,
reads the output after the service has stopped and requires the forced fault to be in it. With a line that logs the
password added to a scratch copy of `AuthService.sign_in`, the earlier test passed (2 passed) and the new one fails
(2 failed). The generated description also no longer holds the framework's two unused validation schemas (REQ-08).

After the second review's findings at head `63705ef`, two more things changed. The token half of TCS-061 could not
fail, because both forced faults happened before a token existed; a third fault now happens after the token is issued
(`Clock.server_time` raising inside `sign_in`). And the token's `exp` and `iat` are judged by the service's clock, which
issued it, not by the system time (BEH-09, REQ-08); a test that sets the clock 60 days ahead failed before that change.
Each half of TCS-061 was checked in scratch copies: a wrong status, a contract body, the internal detail in the reply,
the password in the reply, the token in the reply, a logged password and a logged token each made a TCS-061 test fail.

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

Q1 (security-handling), answered by whoever is acting, not by the owner: no minimum RSA key size is added in this
task. The 2048-bit minimum is an open spec question for the tech lead, to be settled before anyone but the test
operator uses the service or before it is deployed, whichever is first. Until then, use only keys made with the README
command. The source is the decider bot's comment on ticket mk47app/mk47app-api#8. The question is recorded below.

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
    "7ec4e95e3306e08f26ab5d58e95900eaaf2791db",
    "074e196b13140abe5cbd94ee1ed83e281c9b9b18",
    "d492be9f43135be05816a52eb54db505cfc04753"
  ],
  "deviations": [
    {
      "q": "Q1",
      "kind": "security-handling",
      "decision": "leave TSK-W1-03 as it is; the 2048-bit RSA minimum is a spec question for the tech lead, to be settled before anyone but the test operator uses the service or before it is deployed (provisional, answered by acting)"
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
  "callouts": [
    {
      "source": "author",
      "what": "POST /api/v1/offers has no route and there is no offer store yet",
      "effect": "TCS-053 and TCS-078 see only that a good token is not answered 401 (the reply is 404 now), and the 'no row' of TCS-056 and TCS-060 is not observed; the tasks that add the route and the store have to cover it"
    },
    {
      "source": "author",
      "what": "TSK-W1-02's start-up check accepts an RSA key shorter than 2048 bits; the spec states no minimum and src/configs/settings.py is not a file of this task",
      "effect": "unchanged here; answered provisionally (Q1, acting): still an open spec question for the tech lead"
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
    },
    {
      "source": "author",
      "what": "the run that fixed the review findings printed the decision_kinds block of prayog-skills/delivery-contract.yaml, which the skill's read scope does not list, to name Q1's kind; its search for TCS-061 in the test cases also printed the lines after that case",
      "effect": "reading wider than the skill's read scope; the build does not rest on it, only Q1's kind name does"
    },
    {
      "source": "author",
      "what": "two earlier attempts at the second review's findings were dropped, without being pushed, because they read files outside the skill's read scope; this is a new build made from the reviewer's comment on the pull request",
      "effect": "neither dropped attempt's commit or record is part of this branch; the stops are on pull request #20"
    },
    {
      "source": "author",
      "what": "exp and iat are now checked in the middleware and no longer by PyJWT; a later case that sets the service's Clock also sets the time the token is judged by",
      "effect": "the check refuses a time that is not a number, an expiry at or before now and an issue time after now"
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
    "prayog-skills/references/sources.md",
    "src/api/v1/error_handlers.py",
    "tests/unit/test_auth.py",
    "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
    "prayog-skills/delivery-contract.yaml",
    "prayog-skills/references/stop.md",
    ".github/prayog/policy.json"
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

## Q1 — RSA key size · round 1, 1 of 1

- question: Should the service refuse to start with an RSA key shorter than 2048 bits?
- scenario: the operator starts the service with a 1024-bit key pair; the start-up check accepts it, the signed spec states no minimum key size, and the settings file that holds the check is not a file of task TSK-W1-03.
- example: The 2048-bit minimum for the sign-in key is an open spec question for the tech lead; until it is settled, use only keys made with the README command.
- recommendation: A — The signed spec sets no key size, and changing it is not for this task or for whoever is acting. Exposure is low while nothing is deployed and there is one test operator.
- rests-on: the spec's decision SDC-02 states no minimum key size [observed: docs/spec/INIT-MK47APP-002/spec.md, SDC-02]; nothing is deployed and there is one test operator [observed: the decider's comment on ticket mk47app/mk47app-api#8]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Leave TSK-W1-03 as it is, and raise the 2048-bit minimum as a spec question for the tech lead, to be settled before anyone but the test operator uses the service or before it is deployed, whichever is first | The signed spec and the task's declared files stay as they are | Until it is settled, a short key is accepted at start |
| **B** | Set the 2048-bit minimum now, as a change to the signed spec | A short key is refused at start | A spec change is an escalation for the tech lead in person, and the settings file is not a file of this task |

- raiser: software-engineer
- blocks: false
- kind: security-handling
- answer: Leave TSK-W1-03 as it is, and raise the 2048-bit minimum as a spec question for the tech lead. It has to be settled before anyone but the test operator uses the service, or before it is deployed, whichever is first.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SDC-02
