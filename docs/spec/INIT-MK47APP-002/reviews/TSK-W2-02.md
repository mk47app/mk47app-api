---
contract-version: "3"
skill: review-change
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: code-reviewer
lane: build
act: review
actor: claude-code
actor-type: agent
on-behalf-of: kmanoj845
model: claude-opus-5-6
---

# Review of TSK-W2-02

Pull request #23, head `2a2c72b97916f4f8ae720f3b10167a0c5a73166e`. Outcome: findings.

## findings

- REQ-10 blocking: src/business_services/offer_service.py:46: an error of the store write leaves the route unhandled, so the server logs its traceback, and that holds submitted values. Seen over HTTP at this head at the default INFO level: a new attempt with items '<marker> 5 kg rice' plus an unpaired surrogate is answered 500 and the log holds the items text (asyncpg DataError, 'invalid input for query argument $3: ...'); a long part is logged cut short; a repeated attempt_id logs 'Key (attempt_id)=(<the value sent>) already exists'. hide_parameters=True does not cover the driver's message. BEH-11 and SDC-06 say that no log line holds a submitted value. Fix: stop the store's error text and its cause from reaching any log line when the write fails (src/api/v1/error_handlers.py, a declared file of this task, is one place). If this is meant for TSK-W2-03, that needs an answered question recorded as a deviation.
- TCS-065 blocking: tests/integration/test_record_offer.py:456: the case says no log line, including tracebacks, holds a submitted value, but no request in the test makes the record route fail, so no traceback is ever looked at and the test passes with the leak above. Fix: add to the test a repeat of a kept attempt_id and a part with an unpaired surrogate, and assert that neither the sent attempt_id nor the marked text is in the logs; show that it fails on this head first.
- TSK-W2-02 callouts[1] blocking: the record says of its probe at this head that 'none of the probe's sent values was logged' for a repeat, an unpaired surrogate and U+0000. In this review the surrogate attempt logged the part's text and the repeat logged the attempt_id (the U+0000 attempt did not log its part). The gate would sign an untrue statement; the pull request description repeats the callout. Fix: correct the callout after the fix, with what was captured and how.
- REQ-04 advisory: src/models/offer_models.py:79: a keep_by at a leap second (23:59:60Z) is answered INVALID_REQUEST, although RFC 3339, the format the contract names, allows it (the record asks the review to check this). It fails safe, nothing is recorded, and server_time never has that form, so it does not block. Fix: read second 60 as the following second, or have the tech lead state the refusal as the spec's reading.

## checked

- Tests, on a temporary PostgreSQL 16, no migration applied: `make test` on an export of this head gave 234 passed and 4 failed. The 4 are `test_git_ignores_env_and_key_files`, which need a git repository; that file passes in the clone at the same head (20 of 20). `make check` is clean. No test is skipped.
- Against the base code `90e71cc`, all 21 tests of the new integration file and the API description test fail, and the unit file does not import, as the record says.
- The 11 covered cases each have a test with their id. 13 faults put into the source one at a time (trimming, UTC instead of the shop's day, a body value logged, a hidden route, `part: null` and others) were each caught.
- Access control: the token is judged before the body on this route. Input rules match the contract, apart from the advisory above. No secret, no personal data and no new dependency in the diff.
- Files: the diff holds only declared files, the task record and `tests/unit/test_auth.py`, whose one changed line is what the Q1 answer allows.
- Steps 3, 5 and 6 of the behaviour (kept offer, `keep_by`, unstorable characters) are not built here. The test cases for them are given to TSK-W2-03, so their absence is not a finding. The route must not be used before that task.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W2-02",
  "head": "2a2c72b97916f4f8ae720f3b10167a0c5a73166e",
  "outcome": "findings",
  "findings": [
    {
      "ref": "REQ-10",
      "severity": "blocking",
      "finding": "src/business_services/offer_service.py:46: an error of the store write leaves the route unhandled, so the server logs its traceback, and that holds submitted values. Seen over HTTP at this head at the default INFO level: a new attempt with items '<marker> 5 kg rice' plus an unpaired surrogate is answered 500 and the log holds the items text (asyncpg DataError, 'invalid input for query argument $3: ...'); a long part is logged cut short; a repeated attempt_id logs 'Key (attempt_id)=(<the value sent>) already exists'. hide_parameters=True does not cover the driver's message. BEH-11 and SDC-06 say that no log line holds a submitted value. Fix: stop the store's error text and its cause from reaching any log line when the write fails (src/api/v1/error_handlers.py, a declared file of this task, is one place). If this is meant for TSK-W2-03, that needs an answered question recorded as a deviation."
    },
    {
      "ref": "TCS-065",
      "severity": "blocking",
      "finding": "tests/integration/test_record_offer.py:456: the case says no log line, including tracebacks, holds a submitted value, but no request in the test makes the record route fail, so no traceback is ever looked at and the test passes with the leak above. Fix: add to the test a repeat of a kept attempt_id and a part with an unpaired surrogate, and assert that neither the sent attempt_id nor the marked text is in the logs; show that it fails on this head first."
    },
    {
      "ref": "TSK-W2-02 callouts[1]",
      "severity": "blocking",
      "finding": "the record says of its probe at this head that 'none of the probe's sent values was logged' for a repeat, an unpaired surrogate and U+0000. In this review the surrogate attempt logged the part's text and the repeat logged the attempt_id (the U+0000 attempt did not log its part). The gate would sign an untrue statement; the pull request description repeats the callout. Fix: correct the callout after the fix, with what was captured and how."
    },
    {
      "ref": "REQ-04",
      "severity": "advisory",
      "finding": "src/models/offer_models.py:79: a keep_by at a leap second (23:59:60Z) is answered INVALID_REQUEST, although RFC 3339, the format the contract names, allows it (the record asks the review to check this). It fails safe, nothing is recorded, and server_time never has that form, so it does not block. Fix: read second 60 as the following second, or have the tech lead state the refusal as the spec's reading."
    }
  ],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-02.md",
      "commit": "2a2c72b97916f4f8ae720f3b10167a0c5a73166e",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "task-record",
      "what": "the task record is not on the integration branch yet; it was read on the task branch at the reviewed head",
      "effect": "this review holds for that head only"
    },
    {
      "source": "author",
      "what": "the review also opened files its read scope does not list: src/main.py, src/logging/setup.py, src/api/v1/auth_routes.py, src/infra_services/postgres_service.py, src/database/postgres/schema/offer_schema.py, the Q1 answer comment, and part of the review of TSK-W2-01 (for the paper's shape)",
      "effect": "the TSK-W2-01 review was opened after the log finding was made by a probe; it names the same weakness in the store's errors, and the finding does not rest on it"
    }
  ],
  "handoff": {
    "stage": "review-change",
    "outcome": "findings"
  }
}
```
