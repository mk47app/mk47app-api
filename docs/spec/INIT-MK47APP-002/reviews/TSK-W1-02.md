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

# Change review: TSK-W1-02, settings, start-up refusals and the password hash script

Change review of TSK-W1-02 in mk47app/mk47app-api at `f625d2c`, by an agent acting through the `codemk47` account. Findings only; this is not an approval.

**Outcome: pass.** No blocking finding, two advisory ones.

## Findings

- `REQ-08` advisory: src/configs/settings.py:40-59 accepts an RSA key of any size the library loads. The service started with a 1024-bit pair, and PyJWT only gave a warning about that key when a token was used. RS256 calls for 2048 bits or more (RFC 7518 section 3.3). The README's own command makes 2048-bit keys and the record states the choice, so nothing in the spec is broken. Fix: refuse a key under 2048 bits at start, naming the setting, before TSK-W1-03 signs with it.
- `deviations` advisory: The record says Q1 (task-scope) was answered by the decider acting, but it links to no answer, and Q1 in the spec is a different question (the sign-in token). This review could not confirm the answer from the files it may read. The edit itself is needed and weakens nothing. Fix: the decider puts the answer on the task ticket mk47app/mk47app-api#7 and the record links to it.

## Checked

- **Tests run by this review.** In a fresh clone of the head, using the repo's existing virtual environment, all 66 tests passed and none were skipped. Black, Ruff, pyright strict and the three import contracts pass, also on the new script, which `make check` does not cover. The pull request's own check does not run the tests.
- **The six cases.** TCS-066, TCS-067, TCS-068, TCS-071, TCS-079 and TCS-080 each have a test that asserts the case's `then`. This review broke the code in twelve ways, one at a time (such as showing the input in errors, accepting a pair that does not match, dropping the warning, fixing the salt and hashing the argument). The tests failed each time.
- **Running service.** It starts with no operator set up and logs one WARNING naming both settings, in text and JSON logs. A private key given as the public one, an unreadable hash and a username alone were each refused, naming the setting and not its value. A hash from the script works unquoted in an `.env` file loaded the way `make run` loads it.
- **`tests/unit/test_app_setup.py`.** The change adds a fixture with valid test settings to one test. No assertion changed.
- **Files.** The diff holds the eight declared files, the one under Q1 and the record. The database URL case of ACT-13 is left to TSK-W2-01, as the task's exit criteria say.
- **Security.** No route is added. No secret or personal data was found in the diff; test keys and passwords are made at run time. Key files and `.env` are ignored by git. The hash is salted scrypt, compared in constant time. No dependency is added. No vulnerability scan was run.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "task": "TSK-W1-02",
  "head": "f625d2c2d76a02bfd5e9bfcced698e55e48a3d77",
  "outcome": "pass",
  "findings": [
    {
      "ref": "REQ-08",
      "severity": "advisory",
      "finding": "src/configs/settings.py:40-59 accepts an RSA key of any size the library loads. The service started with a 1024-bit pair, and PyJWT only gave a warning about that key when a token was used. RS256 calls for 2048 bits or more (RFC 7518 section 3.3). The README's own command makes 2048-bit keys and the record states the choice, so nothing in the spec is broken. Fix: refuse a key under 2048 bits at start, naming the setting, before TSK-W1-03 signs with it."
    },
    {
      "ref": "deviations",
      "severity": "advisory",
      "finding": "The record says Q1 (task-scope) was answered by the decider acting, but it links to no answer, and Q1 in the spec is a different question (the sign-in token). This review could not confirm the answer from the files it may read. The edit itself is needed and weakens nothing. Fix: the decider puts the answer on the task ticket mk47app/mk47app-api#7 and the record links to it."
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
      "path": "docs/spec/INIT-MK47APP-002/tasks/TSK-W1-02.md",
      "commit": "f625d2c2d76a02bfd5e9bfcced698e55e48a3d77",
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
