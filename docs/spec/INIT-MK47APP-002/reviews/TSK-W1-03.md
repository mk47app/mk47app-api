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
on-behalf-of: codemk47
model: claude-opus-5-6
---

# Review of TSK-W1-03

Pull request #20, head `e142b61a2ea3ae27e8c559f46f53f02a2b3e254c`. Outcome: findings.

## findings

- `TCS-061` blocking: tests/unit/test_auth.py:335-358: the check that no password or token is in the logs cannot fail. The `service` fixture starts the application before `capsys` is set up, so the log sink holds the earlier stderr and `capsys.readouterr()` returns empty text for both streams. With a line added to a scratch copy of AuthService.sign_in that logs the password, both TCS-061 tests still pass. Fix: set up `capsys` before the service starts (start the service inside the test), read the captured text after the service has stopped, because the server logs the traceback after it sends the reply, and assert that the captured text holds the forced fault's `detail`, so that an empty capture fails.
- `REQ-08` advisory: src/api/v1/error_handlers.py:41-54: remove_default_422 takes the 422 off each operation but leaves the framework's HTTPValidationError and ValidationError schemas, now used by nothing, in the generated description's components. Fix: remove both schemas too when no operation refers to them.

## checks

Checked at this head:

- `tests/unit/test_auth.py`: 62 passed; whole suite: 128 passed. Black (check only), Ruff, pyright and import-linter are clean.
- Each of the nine covering cases has a test named with its id. Apart from the log half of TCS-061, each asserts what can be observed now. There is no offer route or store yet, so "no row" in TCS-056 and TCS-060 is not observed; the record says so.
- With `capsys` set up first, in a scratch copy, TCS-061 passes on the unchanged code and fails when the password is logged. So this is a gap in the test; no leak was found in the code.
- Access control, input handling, secrets, personal data: malformed tokens beyond the listed cases (odd header and claim types, deep nesting, very large numbers) were all answered 401. No secret or personal data was found in the diff. No dependency was added.
- The files in the diff are the task's declared files and its record.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-03",
  "head": "e142b61a2ea3ae27e8c559f46f53f02a2b3e254c",
  "outcome": "findings",
  "findings": [
    {
      "ref": "TCS-061",
      "severity": "blocking",
      "finding": "tests/unit/test_auth.py:335-358: the check that no password or token is in the logs cannot fail. The `service` fixture starts the application before `capsys` is set up, so the log sink holds the earlier stderr and `capsys.readouterr()` returns empty text for both streams. With a line added to a scratch copy of AuthService.sign_in that logs the password, both TCS-061 tests still pass. Fix: set up `capsys` before the service starts (start the service inside the test), read the captured text after the service has stopped, because the server logs the traceback after it sends the reply, and assert that the captured text holds the forced fault's `detail`, so that an empty capture fails."
    },
    {
      "ref": "REQ-08",
      "severity": "advisory",
      "finding": "src/api/v1/error_handlers.py:41-54: remove_default_422 takes the 422 off each operation but leaves the framework's HTTPValidationError and ValidationError schemas, now used by nothing, in the generated description's components. Fix: remove both schemas too when no operation refers to them."
    }
  ],
  "sources": [
    {
      "artifact": "task-record",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-03.md",
      "commit": "e142b61a2ea3ae27e8c559f46f53f02a2b3e254c",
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
