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
contributors: none
model: claude-sonnet-5-6
---

# Task record: INIT-MK47APP-002, TSK-W2-02

## built

`POST /api/v1/offers` (`recordOffer`): the request rules of the body model, every refusal returned together, and the write of
a complete offer as one row with who and when. Serves BEH-01 to BEH-04, BEH-08, BEH-10, BEH-11 and REQ-01, REQ-02, REQ-03,
REQ-07, REQ-09, REQ-10, REQ-11, and the rejected-body part of REQ-04.

A failed statement or commit of the store is answered 500 as before, and logs only the error's class and SQLSTATE
(`src/api/v1/error_handlers.py`).

The code commit `6fff24f` came from an earlier run whose record was refused. The run that first wrote this record
checked it, reported no fault in the source within this task, and changed one test: TCS-064 compared `app.routes`, which does not list the routes of an
included router, so its "only two routes" line passed whatever was mounted. It now lists every served route, and failed
against a copy with a third route left out of the API description.

The review of `2a2c72b` then found a fault that report missed: a failed write reached the log with submitted values.
This run fixed it and extended the TCS-065 test with the two sendings the store refuses. Before the fix that test
failed: the sent `attempt_id` and the marked text of the part were both in the logs.

## cases

"Failed first" was shown by this run: the test files of `6fff24f` run against the code of the base (`90e71cc`) gave
21 failures out of 21 in the integration file, a failed import of the offer service in the unit file, and a failure of the
API description test in `test_auth.py`. The two sendings added to TCS-065 after the review were seen failing against
the source of `2cccb4b`, before the change to `error_handlers.py`.

| Case | Test | Failed first |
|---|---|---|
| TCS-001 | `tests/integration/test_record_offer.py::test_tcs_001_the_operator_signs_in_and_records_a_complete_offer` | yes |
| TCS-002 | `tests/integration/test_record_offer.py::test_tcs_002_every_part_is_kept_code_point_for_code_point` | yes |
| TCS-005 | `tests/integration/test_record_offer.py::test_tcs_005_each_text_part_left_out_or_blank_is_one_missing_part` | yes |
| TCS-015 | `tests/integration/test_record_offer.py::test_tcs_015_the_shop_is_known_whatever_its_case_and_end_spaces` | yes |
| TCS-026 | `tests/integration/test_record_offer.py::test_tcs_026_an_unreadable_body_is_invalid_request_alone` | yes |
| TCS-058 | `tests/integration/test_record_offer.py::test_tcs_058_the_token_is_judged_before_the_body` | yes |
| TCS-062 | `tests/integration/test_record_offer.py::test_tcs_062_the_row_names_the_operator_and_the_time_of_writing` | yes |
| TCS-064 | `tests/integration/test_record_offer.py::test_tcs_064_only_sign_in_and_record_exist_and_nothing_is_given_back` | yes |
| TCS-065 | `tests/integration/test_record_offer.py::test_tcs_065_no_reply_and_no_log_line_holds_what_was_sent` | yes |
| TCS-072 | `tests/integration/test_record_offer.py::test_tcs_072_only_yyyy_mm_dd_is_read_as_a_date` | yes |
| TCS-083 | `tests/integration/test_record_offer.py::test_tcs_083_part_is_present_only_where_the_contract_names_one` | yes |

Proof at this head: `make test` against a temporary PostgreSQL 16, 238 passed, run again after the fix. `make check` clean (black, ruff, pyright,
import-linter). No migration was applied.

## deviations

Q1 (task-scope), answered by the decider bot as acting, not by the owner: `tests/unit/test_auth.py` added for one line, the
exact set of described paths.

## manifest

```json
{
  "task": "TSK-W2-02",
  "wave": 2,
  "flow": "feature",
  "branch": "initiative/INIT-MK47APP-002-TSK-W2-02",
  "base": "feature/INIT-MK47APP-002",
  "cases": [
    {
      "case": "TCS-001",
      "test": "tests/integration/test_record_offer.py::test_tcs_001_the_operator_signs_in_and_records_a_complete_offer"
    },
    {
      "case": "TCS-002",
      "test": "tests/integration/test_record_offer.py::test_tcs_002_every_part_is_kept_code_point_for_code_point"
    },
    {
      "case": "TCS-005",
      "test": "tests/integration/test_record_offer.py::test_tcs_005_each_text_part_left_out_or_blank_is_one_missing_part"
    },
    {
      "case": "TCS-015",
      "test": "tests/integration/test_record_offer.py::test_tcs_015_the_shop_is_known_whatever_its_case_and_end_spaces"
    },
    {
      "case": "TCS-026",
      "test": "tests/integration/test_record_offer.py::test_tcs_026_an_unreadable_body_is_invalid_request_alone"
    },
    {
      "case": "TCS-058",
      "test": "tests/integration/test_record_offer.py::test_tcs_058_the_token_is_judged_before_the_body"
    },
    {
      "case": "TCS-062",
      "test": "tests/integration/test_record_offer.py::test_tcs_062_the_row_names_the_operator_and_the_time_of_writing"
    },
    {
      "case": "TCS-064",
      "test": "tests/integration/test_record_offer.py::test_tcs_064_only_sign_in_and_record_exist_and_nothing_is_given_back"
    },
    {
      "case": "TCS-065",
      "test": "tests/integration/test_record_offer.py::test_tcs_065_no_reply_and_no_log_line_holds_what_was_sent"
    },
    {
      "case": "TCS-072",
      "test": "tests/integration/test_record_offer.py::test_tcs_072_only_yyyy_mm_dd_is_read_as_a_date"
    },
    {
      "case": "TCS-083",
      "test": "tests/integration/test_record_offer.py::test_tcs_083_part_is_present_only_where_the_contract_names_one"
    }
  ],
  "files": [
    "src/api/v1/offer_routes.py",
    "src/business_services/offer_service.py",
    "src/models/offer_models.py",
    "src/models/reply_models.py",
    "src/app.py",
    "src/di/dependency_container.py",
    "src/di/modules/business_services_module.py",
    "src/api/v1/error_handlers.py",
    "tests/unit/test_offer_rules.py",
    "tests/integration/test_record_offer.py",
    "tests/unit/test_auth.py"
  ],
  "commits": [
    "6fff24f6ca13f71a549dd55f3c21dd02a6c005c3",
    "6cb0f31681c37c66fb7f9b35c832051c4fff1f30",
    "483358c5bb14dac7214f87fccb20e0f063cd1507"
  ],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "tests/unit/test_auth.py is added to the task for one change: the exact set of described paths becomes the sign-in path and the record path (https://github.com/mk47app/mk47app-api/issues/11#issuecomment-8183932476)",
      "answered_by": "acting",
      "files": [
        "tests/unit/test_auth.py"
      ]
    }
  ],
  "read": [
    ".claude/skills/build-task/SKILL.md",
    ".claude/skills/build-task/references/task-record.md",
    ".claude/skills/commit-workspace/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/stop.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/forge-reads.md",
    "prayog-skills/references/sources.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "src/api/v1/offer_routes.py",
    "src/business_services/offer_service.py",
    "src/models/offer_models.py",
    "src/models/reply_models.py",
    "src/app.py",
    "src/di/dependency_container.py",
    "src/di/modules/business_services_module.py",
    "src/api/v1/error_handlers.py",
    "src/common/auth/auth_middleware.py",
    "src/database/postgres/repository/offer_repository.py",
    "src/utils/clock.py",
    "src/api/v1/auth_routes.py",
    "src/infra_services/postgres_service.py",
    "tests/unit/test_offer_rules.py",
    "tests/integration/test_record_offer.py",
    "tests/unit/test_auth.py",
    "tests/_helpers/database.py",
    "Makefile",
    "constitution/strong-typing.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/python-imports.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/architecture.mdc",
    "src/logging/setup.py",
    "src/exceptions/base.py"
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
      "source": "build-task",
      "what": "the code commit 6fff24f6ca13f71a549dd55f3c21dd02a6c005c3 came from an earlier run whose task record was refused for reads outside the read scope (https://github.com/mk47app/mk47app-api/issues/11#issuecomment-8184012407; decision https://github.com/mk47app/mk47app-api/issues/11#issuecomment-8184034891)",
      "effect": "this run did not write that code; it checked it against the task, the cases, the spec and the contract, showed that the tests fail without it, added one test commit and wrote this record; it read no record, note or output of the earlier run"
    },
    {
      "source": "task-split",
      "what": "the lookup of a kept offer, keep_by, the unstorable-character reply and the store-failure replies (spec behaviour steps 3, 5 and 6) are not built here; they are TSK-W2-03's",
      "effect": "at this head a repeat of a kept attempt, an unpaired surrogate and U+0000 in a new attempt are answered 500 with no contract body, and an attempt past its keep_by is recorded; the record route must not be used before TSK-W2-03. This callout first said that none of the probe's sent values was logged; that was untrue, as the review showed. Probe after the fix: the service over HTTP on a temporary PostgreSQL 16, its whole stdout and stderr written to a file, at INFO and TRACE, in text and JSON log format; a repeat, a surrogate in a short part and in a part of over 5000 characters, U+0000, and a past keep_by, each with its own marker. With the source of 2cccb4b the repeat logged the sent attempt_id and both surrogate sendings logged the part's marker (U+0000 did not); with the fix no marker and neither the repeated attempt_id nor another sent attempt_id was in any capture, and there was no traceback"
    },
    {
      "source": "author",
      "what": "keep_by with a leap second (seconds 60), which RFC 3339 allows, is answered 422 INVALID_REQUEST",
      "effect": "the review rated it advisory; left as is: the spec and the contract name the format but not which instant a leap second is read as, so the tech lead can state the reading"
    },
    {
      "source": "author",
      "what": "the plan was used through prayog lint task plan and prayog upstream only; this run did not open it",
      "effect": "the wave order rests on the validators' output"
    },
    {
      "source": "author",
      "what": "more of manifest.yaml and test-cases.md was opened than this task's entry and its covering cases (the TSK-W2-03 entry, the start of TSK-W2-04's and neighbouring cases)",
      "effect": "nothing was built from them beyond knowing what TSK-W2-03 holds"
    },
    {
      "source": "author",
      "what": "the runtime loaded the programme's rules file above the repo, the session owner's global instructions and a memory index into context; this run opened none of them",
      "effect": "they are outside the read scope and are not in the read list"
    },
    {
      "source": "author",
      "what": "the body of question Q1 was written by this run from the answer's comment; the earlier run asked it",
      "effect": "the answer and its author are as the comment states; the option wording is a reconstruction"
    },
    {
      "source": "author",
      "what": "the store handler covers SQLAlchemyError only; a fault outside it, such as a connection that cannot be opened and is raised unwrapped, still goes unhandled and is logged with its traceback",
      "effect": "not probed; TSK-W2-03 builds the store-failure replies and has to keep the store's error text out of the logs when it catches these errors itself"
    },
    {
      "source": "author",
      "what": "the comment in src/infra_services/postgres_service.py says hidden parameters keep every submitted value out of errors and log lines; the driver's own message is not covered",
      "effect": "the file is not one this task declares, so the comment is unchanged"
    },
    {
      "source": "author",
      "what": "the run after the review took the findings from the review comment on the pull request; it opened this record, this task's manifest entry, spec sections behaviour, interfaces, SDC-06 and SDC-07, the TCS-065 case with the lines around it (TCS-066 and the start of TCS-067, the traceability rows, the start of the TSK-W2-03 entry) and listed file names, spec headings and ticket titles; the runtime had loaded the rules file, global instructions and memory index named above, and the launch message",
      "effect": "no file under reviews/ was opened and nothing was built from the neighbouring lines"
    }
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W2-02 record route, request rules and refusals: INIT-MK47APP-002",
      "head_ref": "initiative/INIT-MK47APP-002-TSK-W2-02",
      "base_ref": "feature/INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-02.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-02.md",
        "src/api/v1/offer_routes.py",
        "src/business_services/offer_service.py",
        "src/models/offer_models.py",
        "src/models/reply_models.py",
        "src/app.py",
        "src/di/dependency_container.py",
        "src/di/modules/business_services_module.py",
        "src/api/v1/error_handlers.py",
        "tests/unit/test_offer_rules.py",
        "tests/integration/test_record_offer.py",
        "tests/unit/test_auth.py"
      ]
    }
  }
}
```

## Q1 — The API description test · round 1, 1 of 1

- question: May build task TSK-W2-02 also edit `tests/unit/test_auth.py`, only to add the record path to the exact set of paths in the API description test?
- scenario: the task adds the record route, the second operation, and the earlier test expects the sign-in path alone, so `make test` cannot pass and the file is not among the task's declared files.
- example: TSK-W2-02 may edit `tests/unit/test_auth.py` only so that the described paths are exactly `/api/v1/auth/login` and `/api/v1/offers`.
- recommendation: A — the signed spec requires both operations, and an exact set of the two is no weaker a check than before.
- rests-on: the spec has two operations, sign-in and recordOffer [observed: spec.md § interfaces and ACT-10]; the test asserts the exact set of paths [observed: tests/unit/test_auth.py]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Add the file to TSK-W2-02 for that one change, the set staying exact | The proof passes and a third path still fails the test | The task touches a file it did not declare |
| **B** | Stop and change the spec | The declared files would be right from the start | No requirement or behaviour changes, so the stop buys nothing |
| **C** | Hide the record route from the API description | The old test stays as it is | Changes the product to fit an outdated test |

- raiser: software-engineer
- blocks: true
- kind: task-scope
- answer: (A) Yes. Record a task-scope deviation that adds tests/unit/test_auth.py to TSK-W2-02, for this one change: the expected set becomes exactly the sign-in path and the record path (/api/v1/auth/login and /api/v1/offers). Keep == on the set and change no other test in the file. Given by the decider bot, not the owner, at https://github.com/mk47app/mk47app-api/issues/11#issuecomment-8183932476
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SDC-06
