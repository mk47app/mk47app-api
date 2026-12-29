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

# Review of TSK-W1-03

Pull request #20, head `1d4348ae3bdd93a3e2585a9c4e3ceef8ce9126e3`. Outcome: pass.

## findings

None.

## checks

Checked at this head:

- `tests/unit/test_auth.py`: 64 passed. Whole suite: 130 passed. Black (check only), Ruff on `src` and `tests`, pyright and import-linter are clean. No test is skipped.
- The second round's findings are fixed. With the issued token logged in a scratch copy of `AuthService.sign_in`, the new third case of TCS-061 fails; with the password logged, all three fail. With the token times judged by the system time again, the new clock test fails.
- Each of the nine covering cases has a test named with its id that asserts what can be observed now. In scratch copies, tests fail when the signature, expiry, issue-time, required-expiry or operator check is removed, when the lifetime is 13 hours, when sign-in ignores the username or the password, when `part` is sent as null, and when `/docs` is made public.
- Not observed: "no row" in TCS-056 and TCS-060, and any reply to a good token other than "not 401" (it is 404 now), because there is no offer route or store yet. The record says so. The tasks that add them have to cover it.
- Access control and input handling: 17 validly signed tokens with odd or untimely claims (times that are NaN, text, true, null or a list; issued or valid only later; no or a non-text subject; an audience; content that is not an object) were all 401. Six variants of the sign-in path gave no way past the token check.
- No secret or personal data was found in the diff, and no dependency was added.
- The files in the diff are the task's declared files, its record and the earlier review. The record matches the diff. Its one deviation, Q1 (RSA key size), names an answer on mk47app/mk47app-api#8, given by the decider bot and not by the owner. The start-up check still accepts a key shorter than 2048 bits; this stays open for the tech lead, before anyone but the test operator uses the service or it is deployed.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-03",
  "head": "1d4348ae3bdd93a3e2585a9c4e3ceef8ce9126e3",
  "outcome": "pass",
  "findings": [],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
      "commit": "1d4348ae3bdd93a3e2585a9c4e3ceef8ce9126e3",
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
