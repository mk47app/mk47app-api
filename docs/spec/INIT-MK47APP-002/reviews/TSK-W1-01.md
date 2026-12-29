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

# Change review: TSK-W1-01, set up the service

Change review of TSK-W1-01 at `3092af1`, by an agent acting through the `codemk47` account. Findings only; this is not an approval.

**Outcome: pass.** No blocking finding, five advisory ones.

## Findings

- `TCS-081` advisory: The record marks the case failed-first: false because the run that wrote the record did not build the code. That is not the ground the field is for (the case already met by earlier code). The test itself is sound: with diagnose=True both forms fail. Fix: on the next task, run each case's test before the code and record what was seen.
- `deviations` advisory: The record's Reads section says the stop on ticket #6 about ../CLAUDE.md is still open; the pull request body says it was accepted later. Fix: when the record is next edited, bring that line up to date.
- `REQ-01` advisory: .pre-commit-config.yaml has no exclude, so its Black and Ruff hooks also cover the harness Python under .github/. In a throwaway clone, pre-commit run --all-files rewrote .github/prayog/prayog/ci/github.py and .github/prayog/prayog/rules/policy.py and Ruff reported 77 more errors. Fix: limit the Black and Ruff hooks to src/ and tests/, as make check does.
- `REQ-01` advisory: src/app.py:30 keeps FastAPI's default pages, so /docs and /openapi.json answer 200 without sign-in (seen on a running service). They show the interface only, no data. Fix: turn them off, or have the task that adds the token check decide who may read them.
- `REQ-01` advisory: src/app.py:19-21 starts the services before the try block, so if one fails to start, those already started are not closed. No service exists yet, so nothing leaks today. Fix: move initialize_all_services() inside the try before the first real service is added, and make close safe for a service that never started.

## Checked

- **Proof run by this review.** In a fresh clone of the head, `make setup`, `make check` and `make test` succeeded: 20 passed, none skipped, pyright strict with no errors, three import contracts kept, no file changed by `make check`.
- **TCS-081** asserts the case's `then` in text and JSON logs. It fails in both when `diagnose` is turned on. A second test fails when `backtrace` is turned on.
- **SDC-01.** The four pinned versions match the lock, and the lock matches `pyproject.toml`. The two migration scripts belong to TSK-W2-01.
- **Files.** The diff holds the 35 files the plan and the record name, plus the record.
- **Security.** Settings are validated and input is hidden in their errors. No secret or personal data was found in the diff. `.env` and key files are ignored by git. The service listens on 127.0.0.1 by default. A probe token sent to the running service at the TRACE setting did not reach its log. The runtime libraries added are the ones SDC-01 names, with Starlette and h11 listed directly to pin them. No vulnerability scan was run.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-01",
  "head": "3092af116234b74ee076b445574251d6a30321b2",
  "outcome": "pass",
  "findings": [
    {
      "ref": "TCS-081",
      "severity": "advisory",
      "finding": "The record marks the case failed-first: false because the run that wrote the record did not build the code. That is not the ground the field is for (the case already met by earlier code). The test itself is sound: with diagnose=True both forms fail. Fix: on the next task, run each case's test before the code and record what was seen."
    },
    {
      "ref": "deviations",
      "severity": "advisory",
      "finding": "The record's Reads section says the stop on ticket #6 about ../CLAUDE.md is still open; the pull request body says it was accepted later. Fix: when the record is next edited, bring that line up to date."
    },
    {
      "ref": "REQ-01",
      "severity": "advisory",
      "finding": ".pre-commit-config.yaml has no exclude, so its Black and Ruff hooks also cover the harness Python under .github/. In a throwaway clone, pre-commit run --all-files rewrote .github/prayog/prayog/ci/github.py and .github/prayog/prayog/rules/policy.py and Ruff reported 77 more errors. Fix: limit the Black and Ruff hooks to src/ and tests/, as make check does."
    },
    {
      "ref": "REQ-01",
      "severity": "advisory",
      "finding": "src/app.py:30 keeps FastAPI's default pages, so /docs and /openapi.json answer 200 without sign-in (seen on a running service). They show the interface only, no data. Fix: turn them off, or have the task that adds the token check decide who may read them."
    },
    {
      "ref": "REQ-01",
      "severity": "advisory",
      "finding": "src/app.py:19-21 starts the services before the try block, so if one fails to start, those already started are not closed. No service exists yet, so nothing leaks today. Fix: move initialize_all_services() inside the try before the first real service is added, and make close safe for a service that never started."
    }
  ],
  "stamp": {
    "contract-version": 3,
    "skill": "review-change",
    "skill-version": "3.0.0-rc.9.2",
    "kind": "initiative",
    "repo": "mk47app/mk47app-api",
    "role": "code-reviewer",
    "lane": "build",
    "act": "review",
    "actor": "claude-code",
    "actor-type": "agent",
    "on-behalf-of": "codemk47",
    "model": "claude-opus-5-6"
  },
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-01.md",
      "commit": "3092af116234b74ee076b445574251d6a30321b2",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "task-record",
      "what": "unsigned: it is on the task branch and not yet on the integration branch",
      "effect": "expected for a task under review; this review holds only for the record at the head it names"
    }
  ],
  "handoff": {
    "stage": "review-change",
    "outcome": "pass"
  }
}
```
