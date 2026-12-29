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

Pull request #20, head `63705ef454af0d8417d2947a22eca330cd7f2099`. Outcome: findings.

## findings

- `TCS-061` blocking: tests/unit/test_auth.py:334-361: the token half of "no password or token in the reply or logs" cannot fail. Both forced faults (verify_password, issue_token) happen before a token exists, so the "eyJ" check at line 361 has nothing to find. With a line added to a scratch copy of AuthService.sign_in that logs the token once it is issued, both TCS-061 tests and every other TCS test in the file still pass. Fix: add a third fault that happens after the token is issued, for example Clock.server_time raising inside sign_in, with the same assertions. In a scratch copy that test passes on the unchanged code and fails when the token is logged.
- `REQ-08` advisory: src/common/auth/auth_middleware.py:58-63: the token is issued with the service's Clock but jwt.decode checks exp and iat against the system time. With Clock set 60 days ahead, sign-in is 200 and its new token is answered 401, so cases that put the service clock under test control (TCS-057 is one) cannot rely on Clock for the token check. Production is not affected, because Clock is the system time there. Fix: check exp and iat against the middleware's Clock, or say in the record how those later cases are to set the time.

## checks

Checked at this head:

- `tests/unit/test_auth.py`: 62 passed. The other suites pass too, 128 tests in all; four of them need a git repository and were run after `git init` in the scratch copy. Black (check only), Ruff, pyright and import-linter are clean. No test is skipped.
- The earlier round's findings are fixed. With the password logged in a scratch copy, the new TCS-061 test fails (2 failed) where the old one passed (2 passed), as the record says. The two unused validation schemas are gone from the generated description.
- Each of the nine covering cases has a test named with its id. In scratch copies the tests fail when the operator check, the expiry check or the algorithm limit is removed, or when the lifetime is not 12 hours. "No row" in TCS-056 and TCS-060 is not observed, because there is no offer route or store yet; the record says so.
- Access control and input handling: other paths near sign-in, odd claim types and odd sign-in bodies were tried, and none got past the token check or caused a 500. No token leak was found in the code: the blocking finding is a gap in the test.
- No secret or personal data was found in the diff, and no dependency was added.
- The files in the diff are the task's declared files, its record and the earlier review. The record's one deviation, Q1 (RSA key size), names an answer recorded on mk47app/mk47app-api#8, given by the decider bot and not by the owner. It stays open for the tech lead.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-03",
  "head": "63705ef454af0d8417d2947a22eca330cd7f2099",
  "outcome": "findings",
  "findings": [
    {
      "ref": "TCS-061",
      "severity": "blocking",
      "finding": "tests/unit/test_auth.py:334-361: the token half of \"no password or token in the reply or logs\" cannot fail. Both forced faults (verify_password, issue_token) happen before a token exists, so the \"eyJ\" check at line 361 has nothing to find. With a line added to a scratch copy of AuthService.sign_in that logs the token once it is issued, both TCS-061 tests and every other TCS test in the file still pass. Fix: add a third fault that happens after the token is issued, for example Clock.server_time raising inside sign_in, with the same assertions. In a scratch copy that test passes on the unchanged code and fails when the token is logged."
    },
    {
      "ref": "REQ-08",
      "severity": "advisory",
      "finding": "src/common/auth/auth_middleware.py:58-63: the token is issued with the service's Clock but jwt.decode checks exp and iat against the system time. With Clock set 60 days ahead, sign-in is 200 and its new token is answered 401, so cases that put the service clock under test control (TCS-057 is one) cannot rely on Clock for the token check. Production is not affected, because Clock is the system time there. Fix: check exp and iat against the middleware's Clock, or say in the record how those later cases are to set the time."
    }
  ],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
      "commit": "63705ef454af0d8417d2947a22eca330cd7f2099",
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
    "outcome": "findings"
  }
}
```
