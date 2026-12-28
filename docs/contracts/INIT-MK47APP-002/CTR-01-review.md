---
contract-version: "3"
skill: review-contract
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: tech-lead
lane: contract
act: judge
actor: claude-code
actor-type: agent
on-behalf-of: kmanoj845
contributors: none
model: claude-opus-5-6
---

# Contract review — INIT-MK47APP-002 CTR-01 v1, round 2

## rows

| Row | Verdict | Quote | What it shows |
|---|---|---|---|
| I1 consumers | PASS | "Several problems can come in one 422 reply; the consumer shows a message for each." | Checked against the signed solution and the PRD, as mk47app-console has no code or spec. Sign-in, one attempt, a late or repeated sending, and each outcome the console must show (MSG-01 to MSG-03, MSG-05 to MSG-08) have a field or a reply. MSG-04 is the console's own waiting state. `server_time` is in every reply, so the console can set `keep_by` (SLD-05). The new `INVALID_REQUEST` has its message, MSG-05. |
| I2 agreement | PASS | "Next, a request that breaks this contract's rules for what is sent is answered 422 `INVALID_REQUEST`. Next, a repeat of a kept attempt is answered 200." | The three findings of round 1 are fixed (see below). The 23 fields agree between the table and the manifest (by script), and with the spec's types, closed sets and rules (by reading). |
| I3 complete examples | PASS | "Each pair is in `openapi.yaml` under the same name." | All 13 pairs were compared by script with the spec: same path, status, request and reply, and the spec holds no other pair. Each operation and each error has one. Times and dates in each pair give the reply shown. |
| I4 compatibility | PASS | "Version 1 is the first version of this interface: there is no previous version to compare with." | `contracts/` holds only this version, and the integration branch holds none. `INVALID_REQUEST` joined a closed set before version 1 was signed, so nobody relies on the older set. The solution names version 1, not breaking. |
| I5 boundary | PASS | "signed; sent back as a Bearer token; the consumer does not read its content" | No table, class or internal name is promised. The meta repo has no API style ruleset. The writes take one JSON body, as `constitution/http-api-conventions.mdc` asks. |

### Findings of round 1

| Finding (all on I2) | Now | The fix |
|---|---|---|
| 1. A late repeat of a kept attempt had two answers | resolved | `contract.md` line 36 answers it 200 recorded, "also when it arrives after its own `keep_by` or after the end date has passed". Line 82 and `openapi.yaml` lines 82 and 127 limit 503 to a new attempt. The pair `late_repeat` shows it. |
| 2. Requests that break the field rules had no reply | resolved | `contract.md` line 37 and `openapi.yaml` lines 173 to 179 answer them 422 `INVALID_REQUEST`: "It is the only problem in the reply, with no `part`." The pair `invalid_request` shows it. |
| 3. The 401 sign-in reply was closed in the contract and open in the spec | resolved | `openapi.yaml` line 41 now uses `LoginRefused` (lines 221 to 233), closed to `refused` and `UNAUTHORIZED`. |

### The readings the contract asked this review to check

- **Null is a value of the wrong type.** The contract and the spec agree. Question Q5's example says the opposite ("A null value counts as absent"), and its answer does not mention null. This does not stop a consumer from building, so no row fails; the owner sees both readings in the decision packet.
- **A repeated stock statement is `INVALID_REQUEST`.** Q5 does not mention it. Both files say it, and no requirement is broken: nothing is recorded.
- **Parts are compared exactly as sent.** Q5's example says so. A kept attempt sent again with only the shop's letter case changed is therefore refused, which fits "a change to any part" making a new attempt.
- **`INVALID_REQUEST` comes before the other 422 problems and before a repeat.** Q5's answer has exactly one problem in that reply, so the order follows.
- **A sign-in body that is not JSON, or a value that is not a string, is answered 401.** It agrees with Q2: a wrong or missing value is answered 401.
- **Only spaces is a missing part** for `items`, `price_or_discount` and `conditions`. It agrees with requirement REQ-02 and with Q3 on the shop.
- **A repeat after the end date has passed is answered recorded.** It agrees with the solution: "A repeat of an attempt already kept is answered as recorded."

### Notes (no row fails on these)

- A new attempt that is both past `keep_by` and refused for another reason is answered 422. Only `contract.md` line 35 gives that order; the spec does not contradict it, but a reader of the spec alone cannot tell.
- The contract lists no reply for a sign-in that mk47app-api cannot complete, and the PRD has no message for it. The console has to treat it as any failed call.
- Access and input: `recordOffer` needs the token, a refused sign-in does not say which value was wrong, no reply gives an offer back, and the examples hold made-up values only. No part has an upper length, as the PRD decides, so the limit on the size of a request is left to the build.

## consumers

### mk47app-console — unread

There is no call site, handler or spec to read: `origin/develop` at 36763b94ddceea705b263ee3aac9127429999519 holds only the harness, its rules and empty `docs/` folders. Its fit questions are Q4 and Q6 in `CTR-01-questions.md` (kind `contract-fit`, asked to mk47app-console), both recorded as answered "Fits" by the owner. Q6 covers the `INVALID_REQUEST` refusal and the late repeat.

## callouts

- The contract is not signed yet: this review holds for commit 416c8e7 only.
- Mk47app-console has no code or spec to read: row I1 rests on the signed solution, the PRD and the fit answers Q4 and Q6.
- The contract says the owner answered the renewed fit question Q6 after being shown a shorter version of it, which did not carry the author's readings (null, a repeated stock statement, exact comparison, the order of answers): the fit answer does not cover those readings; the first build of mk47app-console is their first test.
- Questions Q1, Q2, Q3 and Q5 were answered by someone acting, not by the owner: they wait in CTR-01-decisions.md; the gate cannot sign until the owner resolves them.
- Question Q5's example says a null value counts as absent; its answer does not mention null, and the contract and the spec both answer null with INVALID_REQUEST. The contract calls this the author's reading but does not say that the example says the opposite: no row fails, as the contract and the spec agree; the owner is shown both readings in CTR-01-decisions.md.
- ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release: as the contract says: an offer can be refused in time, or kept after the operator was told it failed.
- No OpenAPI or JSON Schema validator is installed here: the spec was parsed and its examples compared by script and read against the schemas, not validated by a tool.
- The brief was the fixed one, but the runtime also put in context the bot team's rules file (CLAUDE.md in the folder above the repos), the user's own rules and messages copied from the coordinator session, some marked as the user's: no verdict rests on them.
- The contract's own path cannot go in the read list, as round 1 found (borrowed-answer): the contract was read in full and is recorded in sources only.

## recommendation

**pass** — the contract can go to its pull request. The gate waits for the owner to resolve the four answers in `CTR-01-decisions.md`.

1. I1 to I5 pass; the three findings of round 1 are resolved.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "contract": "CTR-01",
  "api": "mk47app-api",
  "version": 1,
  "round": 2,
  "sources": [
    {
      "artifact": "contract",
      "repo": "mk47app/mk47app-api",
      "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "commit": "416c8e7792c920ea2ed177b8b088507922fdfc5b",
      "status": "unsigned"
    },
    {
      "artifact": "solution",
      "repo": "mk47app/mk47app-design",
      "path": "docs/solution/INIT-MK47APP-002.md",
      "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d",
      "status": "signed"
    }
  ],
  "callouts": [
    {
      "source": "contract",
      "what": "the contract is not signed yet",
      "effect": "this review holds for commit 416c8e7 only"
    },
    {
      "source": "consumer",
      "what": "mk47app-console has no code or spec to read",
      "effect": "row I1 rests on the signed solution, the PRD and the fit answers Q4 and Q6"
    },
    {
      "source": "contract-questions",
      "what": "the contract says the owner answered the renewed fit question Q6 after being shown a shorter version of it, which did not carry the author's readings (null, a repeated stock statement, exact comparison, the order of answers)",
      "effect": "the fit answer does not cover those readings; the first build of mk47app-console is their first test"
    },
    {
      "source": "contract-questions",
      "what": "questions Q1, Q2, Q3 and Q5 were answered by someone acting, not by the owner",
      "effect": "they wait in CTR-01-decisions.md; the gate cannot sign until the owner resolves them"
    },
    {
      "source": "contract-questions",
      "what": "question Q5's example says a null value counts as absent; its answer does not mention null, and the contract and the spec both answer null with INVALID_REQUEST. The contract calls this the author's reading but does not say that the example says the opposite",
      "effect": "no row fails, as the contract and the spec agree; the owner is shown both readings in CTR-01-decisions.md"
    },
    {
      "source": "assumption",
      "what": "ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release",
      "effect": "as the contract says: an offer can be refused in time, or kept after the operator was told it failed"
    },
    {
      "source": "judge",
      "what": "no OpenAPI or JSON Schema validator is installed here",
      "effect": "the spec was parsed and its examples compared by script and read against the schemas, not validated by a tool"
    },
    {
      "source": "judge",
      "what": "the brief was the fixed one, but the runtime also put in context the bot team's rules file (CLAUDE.md in the folder above the repos), the user's own rules and messages copied from the coordinator session, some marked as the user's",
      "effect": "no verdict rests on them"
    },
    {
      "source": "judge",
      "what": "the contract's own path cannot go in the read list, as round 1 found (borrowed-answer)",
      "effect": "the contract was read in full and is recorded in sources only"
    }
  ],
  "read": [
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "docs/contracts/INIT-MK47APP-002/CTR-01-questions.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-review.md",
    "../mk47app-design/docs/solution/INIT-MK47APP-002.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "../mk47app-console/constitution/nextjs-bff-server-auth.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/pydantic-schemas.mdc",
    ".claude/skills/review-contract/SKILL.md",
    ".claude/skills/review-contract/references/contract-review-schema.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/judge-context.md",
    "prayog-skills/references/code-access.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/decision-packet.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/manifest-core.md",
    "prayog-skills/references/escalation.md",
    "prayog-skills/delivery-contract.yaml"
  ],
  "judge": {
    "mode": "sub-agent",
    "brief": "Run /review-contract INIT-MK47APP-002 --contract CTR-01 in the repo at /home/manojkumar/projects/mk47app/mk47app-api. Read only the files your read scope allows; you have no other context.",
    "at": "/home/manojkumar/projects/mk47app/mk47app-api"
  },
  "code_access": [
    "workspace"
  ],
  "rows": [
    {
      "id": "I1",
      "verdict": "PASS",
      "quote": "Several problems can come in one 422 reply; the consumer shows a message for each."
    },
    {
      "id": "I2",
      "verdict": "PASS",
      "quote": "Next, a request that breaks this contract's rules for what is sent is answered 422 `INVALID_REQUEST`. Next, a repeat of a kept attempt is answered 200."
    },
    {
      "id": "I3",
      "verdict": "PASS",
      "quote": "Each pair is in `openapi.yaml` under the same name."
    },
    {
      "id": "I4",
      "verdict": "PASS",
      "quote": "Version 1 is the first version of this interface: there is no previous version to compare with."
    },
    {
      "id": "I5",
      "verdict": "PASS",
      "quote": "signed; sent back as a Bearer token; the consumer does not read its content"
    }
  ],
  "consumers": [
    {
      "repo": "mk47app-console",
      "verdict": "unread",
      "evidence": null,
      "note": "no code or spec on origin/develop at 36763b9; its fit questions are Q4 and Q6 in the contract's log, both answered Fits by the owner"
    }
  ],
  "history": [
    {
      "round": 1,
      "action": "findings",
      "failed": [
        "I2"
      ]
    }
  ],
  "carried": [
    {
      "row": "I2",
      "finding": "1",
      "status": "resolved",
      "what": "a late repeat of a kept attempt had two answers",
      "quote": "also when it arrives after its own `keep_by` or after the end date has passed"
    },
    {
      "row": "I2",
      "finding": "2",
      "status": "resolved",
      "what": "requests that break the field rules had no reply",
      "quote": "It is the only problem in the reply, with no `part`."
    },
    {
      "row": "I2",
      "finding": "3",
      "status": "resolved",
      "what": "the 401 sign-in reply was closed in the contract and open in the spec",
      "quote": "outcome: {type: string, enum: [refused], examples: [\"refused\"]}"
    }
  ],
  "recommend": {
    "action": "pass",
    "reasons": [
      {
        "id": "1",
        "text": "I1 to I5 pass; the three findings of round 1 are resolved",
        "rows": [
          "I1",
          "I2",
          "I3",
          "I4",
          "I5"
        ]
      }
    ]
  },
  "handoff": {
    "stage": "review-contract",
    "outcome": "pass",
    "forge": {
      "title": "contract: INIT-MK47APP-002 CTR-01 v1",
      "body-from": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "comment-from": "docs/contracts/INIT-MK47APP-002/CTR-01-review.md",
      "includable": [
        "contracts/INIT-MK47APP-002-CTR-01/v1/",
        "docs/contracts/INIT-MK47APP-002/"
      ]
    }
  }
}
```
