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

# Review of TSK-W2-01

Pull request #22, head `49407feddb853697b0288ad53e0fa4185512d3a0`. Outcome: pass.

## findings

- REQ-10 advisory: src/infra_services/postgres_service.py:16 and tests/integration/test_offer_store.py:342 say that no store error or log line holds a submitted value (BEH-11), but hide_parameters=True covers only SQLAlchemy's own message. The chained asyncpg error, which a logged traceback prints, holds the attempt_id on a duplicate and the whole row on a check violation; a part with an unpaired surrogate is quoted in the message itself. Nothing logs or returns these errors yet, so no reply or log leaks today. Fix: correct the two sentences, and drop the cause and text of store errors in the repository, or prove in the task that first handles them that neither is logged.
- TSK-W2-01 cases[TCS-074] advisory: failed-first is false because the test was not run before the code, which is not the reason the field is for (a case met by earlier code). In this review the test failed on the earlier source for absent, empty and spaces, so it is a real test. Fix: record that result in why.
- TSK-W2-01 callouts advisory: callouts is empty although the record's text says that all of spec.md and parts of other work-manifest entries were read, so the gate's list does not show it. Fix: add it as a callout.

## checks

Run on a clone of `mk47app/mk47app-api` at the reviewed head, against a temporary PostgreSQL 16.16, since removed.

- `make test`: 148 passed, none skipped. Without `TEST_DATABASE_URL` it exits with an error. Black (check only), Ruff, pyright and import-linter are clean.
- Cases: TCS-043, TCS-074, TCS-075, TCS-076 and TCS-077 each have a test with the id that asserts the case's `then`. I broke the code in 13 ways, one at a time (such as trigger removed or not deferred, another error code, a length limit, an index, a nullable column, each check constraint, no encoding check, a default URL, a changed revision); at least one test failed each time.
- The table, its constraints and the initially deferred trigger match the spec's data section and SDC-05. The revision's operations match the ORM metadata, and its downgrade removes the trigger, table and function.
- **Not checked: the revision has not been run on PostgreSQL**, by the build or by this review. SDC-08 leaves applying it to a person, who then runs the same tests on the migrated database before the trial.
- That the revision came from the create script is the record's statement; I did not re-run the script.
- Not covered yet: no operation records an offer, and `OfferRepository.add` sets no `keep_by` limit, so the trigger judges no real write. The later wave 2 tasks have to cover both.
- Access control: no route or public path was added. Input handling: `DATABASE_URL` is validated and refusals do not show its value. No secret or personal data was found in the diff, and no dependency was added.
- Files: the record's files are the diff's files. All are declared, except the revision, which Q1 covers; that answer came from the decider bot (`acting`), not from the owner. `src/app.py` is declared but unchanged; the start-up check runs through the container.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W2-01",
  "head": "49407feddb853697b0288ad53e0fa4185512d3a0",
  "outcome": "pass",
  "findings": [
    {
      "ref": "REQ-10",
      "severity": "advisory",
      "finding": "src/infra_services/postgres_service.py:16 and tests/integration/test_offer_store.py:342 say that no store error or log line holds a submitted value (BEH-11), but hide_parameters=True covers only SQLAlchemy's own message. The chained asyncpg error, which a logged traceback prints, holds the attempt_id on a duplicate and the whole row on a check violation; a part with an unpaired surrogate is quoted in the message itself. Nothing logs or returns these errors yet, so no reply or log leaks today. Fix: correct the two sentences, and drop the cause and text of store errors in the repository, or prove in the task that first handles them that neither is logged."
    },
    {
      "ref": "TSK-W2-01 cases[TCS-074]",
      "severity": "advisory",
      "finding": "failed-first is false because the test was not run before the code, which is not the reason the field is for (a case met by earlier code). In this review the test failed on the earlier source for absent, empty and spaces, so it is a real test. Fix: record that result in why."
    },
    {
      "ref": "TSK-W2-01 callouts",
      "severity": "advisory",
      "finding": "callouts is empty although the record's text says that all of spec.md and parts of other work-manifest entries were read, so the gate's list does not show it. Fix: add it as a callout."
    }
  ],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W2-01.md",
      "commit": "49407feddb853697b0288ad53e0fa4185512d3a0",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "task-record",
      "what": "the task record is not on the integration branch yet; it was read on the task branch at the reviewed head",
      "effect": "this review holds for that head only"
    }
  ],
  "handoff": {
    "stage": "review-change",
    "outcome": "pass"
  }
}
```
