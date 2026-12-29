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

Pull request #23, head `6098776cfcacf84a124cbe564961a4c415481005`. Outcome: pass, with three advisory findings.

## findings

- REQ-04 advisory: src/models/offer_models.py:79: a keep_by at a leap second (23:59:60Z) is answered INVALID_REQUEST, although RFC 3339, the format the contract names, allows it. It fails safe and nothing is recorded; the record now states it as a callout for the tech lead. Fix: have the tech lead state the reading, in TSK-W2-03 at the latest, where keep_by is used.
- TCS-026 advisory: src/api/v1/offer_routes.py:40: a complete offer whose JSON is encoded as UTF-16 is answered 200 and recorded, because Python's json parsing detects that encoding; the case says a body of bytes that are not UTF-8 is INVALID_REQUEST, and its test sends only bytes that no encoding can read. The spec itself chooses Python's json parsing, and the parts are kept correctly, so it does not block. Fix: refuse a body that is not UTF-8 and add a UTF-16 sending to the test, or have the tech lead state that it is accepted.
- TSK-W2-02 handoff.forge.body-from advisory: the pull request description was not renewed from the corrected record: it still speaks of head 2a2c72b and still says that none of the probe's sent values was logged, which the record now calls untrue. The record on the branch is right, so it does not block the change, but an approver reads the description. Fix: renew the description from the record at the current head before the gate.

## checked

- The earlier round's three blocking findings are fixed at this head. The log leak: the service was run through `src.main` over HTTP on a temporary PostgreSQL 16, at INFO and TRACE, in text and JSON log format, with its whole output captured. A repeated attempt_id, an unpaired surrogate in a short and a long part, U+0000, a connection ended during the insert, a broken check constraint and a missing table were each answered 500; no marker, sent attempt_id, password, token or username was in any capture, and there was no traceback. The TCS-065 test fails with the error handlers of `2cccb4b` and passes with this head's. The callout now matches what this review saw.
- Tests: in a separate clone at this head, `make test` gave 238 passed, none skipped, and `make check` is clean. No migration was applied.
- Against the base code `90e71cc`, all 21 tests of the new integration file and the API description test fail, and the unit file does not import, as the record says.
- The 11 covered cases each have a test with their id that asserts the case's outcome. 9 faults put into a scratch copy of the source one at a time (the store error's text logged, trimming all white space, UTC instead of the shop's day, other date forms, the confirmation ignored and others) were each caught.
- Access control: the token is judged before the body on this route, and who recorded comes from the token, not the body. Input: strict types, unknown members ignored as the spec says, a very large number is answered 422. No secret, no personal data and no new dependency in the diff.
- Files: the diff holds only declared files, the task record, the earlier review and `tests/unit/test_auth.py`, whose one changed line is what the Q1 answer allows (answered as acting by the decider bot, not by the owner).
- Not built here, and not a finding: steps 3, 5 and 6 of the behaviour (kept offer, `keep_by`, unstorable characters) and the 503 replies. Their cases are given to TSK-W2-03. The route must not be used before that task.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W2-02",
  "head": "6098776cfcacf84a124cbe564961a4c415481005",
  "outcome": "pass",
  "findings": [
    {
      "ref": "REQ-04",
      "severity": "advisory",
      "finding": "src/models/offer_models.py:79: a keep_by at a leap second (23:59:60Z) is answered INVALID_REQUEST, although RFC 3339, the format the contract names, allows it. It fails safe and nothing is recorded; the record now states it as a callout for the tech lead. Fix: have the tech lead state the reading, in TSK-W2-03 at the latest, where keep_by is used."
    },
    {
      "ref": "TCS-026",
      "severity": "advisory",
      "finding": "src/api/v1/offer_routes.py:40: a complete offer whose JSON is encoded as UTF-16 is answered 200 and recorded, because Python's json parsing detects that encoding; the case says a body of bytes that are not UTF-8 is INVALID_REQUEST, and its test sends only bytes that no encoding can read. The spec itself chooses Python's json parsing, and the parts are kept correctly, so it does not block. Fix: refuse a body that is not UTF-8 and add a UTF-16 sending to the test, or have the tech lead state that it is accepted."
    },
    {
      "ref": "TSK-W2-02 handoff.forge.body-from",
      "severity": "advisory",
      "finding": "the pull request description was not renewed from the corrected record: it still speaks of head 2a2c72b and still says that none of the probe's sent values was logged, which the record now calls untrue. The record on the branch is right, so it does not block the change, but an approver reads the description. Fix: renew the description from the record at the current head before the gate."
    }
  ],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-02.md",
      "commit": "6098776cfcacf84a124cbe564961a4c415481005",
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
      "what": "the review also opened files its read scope does not list: src/main.py, src/logging/setup.py, src/infra_services/postgres_service.py, the Makefile, the earlier review of this task and its comment, the pull request description, the three comments on the task ticket that the record cites, a part of the TSK-W2-03 and TSK-W2-04 entries of the manifest beside this task's, the framework's body parsing code, and the skill and contract files that say how to run and commit this step",
      "effect": "the earlier findings were each checked again by a run at this head; nothing rests on the neighbouring entries beyond what TSK-W2-03 holds"
    },
    {
      "source": "author",
      "what": "the runtime loaded the programme's rules file, the session owner's global instructions and a memory index into context",
      "effect": "the review did not open them and rests on none of them"
    }
  ],
  "handoff": {
    "stage": "review-change",
    "outcome": "pass"
  }
}
```
