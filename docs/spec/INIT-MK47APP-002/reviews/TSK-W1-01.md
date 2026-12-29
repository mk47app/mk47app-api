---
contract-version: 3
skill: review-change
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: code-reviewer
lane: build
act: review
actor: claude-code
actor-type: agent
on-behalf-of: codemk47
model: claude-opus-5-6
---

# Review: TSK-W1-01

Reviewed at `9a4df4ecae3f13f9e960f107b6e0cab030c54fde`, against the task entry, SDC-01, BEH-11 and TCS-081. No blocking finding.

What was run, in a fresh clone of this head:

- `make setup`, `make check` and `make test` each exit 0: pyright strict with 0 errors, 3 import contracts kept, 20 tests passed, none skipped.
- TCS-081 fails (text and json) with `diagnose=True`; the separate traceback test fails with `backtrace=True`.
- The service starts over h11 and answers; a bad `APP_PORT` is refused without its value being shown.

Also checked: FastAPI, Starlette, Pydantic and Uvicorn are pinned as SDC-01 says and the lock is committed; every locked package comes from the default index; no key, secret or personal data is in the diff. There is no contract route yet, so there is no access control to judge.

Not checked: the constitution's tooling rule, which SDC-01 cites, is outside this review's read scope.

## findings

- REQ-10 advisory: Uvicorn's access log is left on (src/main.py:23-30) and writes the query string: at this head GET /api/v1/offers?shop=CANARY1 put CANARY1 in the log. BEH-11 says no log line holds a submitted value. The contract sends values in the body, so this needs a malformed call. Turn the access log off or log the path without its query, here or at the latest with TCS-082 (TSK-W2-03).
- REQ-01 advisory: scripts/setup_dev.sh:10 installs pip and Poetry unpinned, into the same .venv as the service, so the tool that reads the committed lock can change between set-ups. Pin the Poetry version.
- TCS-081 advisory: The record's failed-first why says no failing run was recorded; it does not say the case was met by earlier code. The test itself can fail: with diagnose=True in src/logging/setup.py this review saw both variants fail, and both pass at this head. Keep the test; for later tasks record the failing run before the code.
- record files advisory: The diff against feature/INIT-MK47APP-002 also holds .gitmodules and prayog-skills, which the record's files list leaves out. They come from the merge of develop (01163b5), as the record's text says. Merge pull request #16 so the diff matches the record before the task gate.
- record read advisory: The record says an earlier run read .claude/skills/sync-board/SKILL.md, outside build-task's scope, and that no owner answer exists. The code commit came first by the record's account; this review did not check that. The owner answers it before approving.
- record commits advisory: The prayog status fails at this head with unattributed-commit for 1188f97, c48fadf, 01163b5 and 9a4df4e: the commit email is not linked to a GitHub account. Link that address to the committing account, then re-run the check; do not rewrite the pushed commits.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-01",
  "head": "9a4df4ecae3f13f9e960f107b6e0cab030c54fde",
  "outcome": "pass",
  "findings": [
    {
      "ref": "REQ-10",
      "severity": "advisory",
      "finding": "Uvicorn's access log is left on (src/main.py:23-30) and writes the query string: at this head GET /api/v1/offers?shop=CANARY1 put CANARY1 in the log. BEH-11 says no log line holds a submitted value. The contract sends values in the body, so this needs a malformed call. Turn the access log off or log the path without its query, here or at the latest with TCS-082 (TSK-W2-03)."
    },
    {
      "ref": "REQ-01",
      "severity": "advisory",
      "finding": "scripts/setup_dev.sh:10 installs pip and Poetry unpinned, into the same .venv as the service, so the tool that reads the committed lock can change between set-ups. Pin the Poetry version."
    },
    {
      "ref": "TCS-081",
      "severity": "advisory",
      "finding": "The record's failed-first why says no failing run was recorded; it does not say the case was met by earlier code. The test itself can fail: with diagnose=True in src/logging/setup.py this review saw both variants fail, and both pass at this head. Keep the test; for later tasks record the failing run before the code."
    },
    {
      "ref": "record files",
      "severity": "advisory",
      "finding": "The diff against feature/INIT-MK47APP-002 also holds .gitmodules and prayog-skills, which the record's files list leaves out. They come from the merge of develop (01163b5), as the record's text says. Merge pull request #16 so the diff matches the record before the task gate."
    },
    {
      "ref": "record read",
      "severity": "advisory",
      "finding": "The record says an earlier run read .claude/skills/sync-board/SKILL.md, outside build-task's scope, and that no owner answer exists. The code commit came first by the record's account; this review did not check that. The owner answers it before approving."
    },
    {
      "ref": "record commits",
      "severity": "advisory",
      "finding": "The prayog status fails at this head with unattributed-commit for 1188f97, c48fadf, 01163b5 and 9a4df4e: the commit email is not linked to a GitHub account. Link that address to the committing account, then re-run the check; do not rewrite the pushed commits."
    }
  ],
  "handoff": {
    "stage": "review-change",
    "outcome": "pass"
  },
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-01.md",
      "commit": "9a4df4ecae3f13f9e960f107b6e0cab030c54fde",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "task-record",
      "what": "the task record is on the task branch, not on the integration branch yet",
      "effect": "this review holds for the head it names; a changed record or code needs a new review"
    }
  ]
}
```
