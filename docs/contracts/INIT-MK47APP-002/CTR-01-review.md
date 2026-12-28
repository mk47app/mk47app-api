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

# Contract review — INIT-MK47APP-002 CTR-01 v1, round 3

## rows

| Row | Verdict | Quote | What it shows |
|---|---|---|---|
| I1 consumers | PASS | "Several problems can come in one 422 reply; the consumer shows a message for each." | Checked against the signed solution and the PRD, as mk47app-console has no code or spec. Sign-in, one attempt, a repeat, and each outcome the console must show (MSG-01 to MSG-03, MSG-05 to MSG-08) have a field or a reply. MSG-04 is the console's own waiting state. `server_time` is in every listed reply, so the console can set `keep_by` (SLD-05). |
| I2 agreement | PASS | "Next, a request that breaks this contract's rules for what is sent is answered 422 `INVALID_REQUEST`. Next, a repeat of a kept attempt is answered 200." | By script: the 23 fields agree between the table and the manifest, and with the spec's types, required lists and closed sets. By reading: the rules, errors and order of answers do not contradict each other or the owner's four answers. |
| I3 complete examples | PASS | "Each pair is in `openapi.yaml` under the same name." | By script: all 13 pairs are in the spec with the same path, status, request and reply, and the spec holds no other pair. Each operation and each error has one. |
| I4 compatibility | PASS | "Version 1 is the first version of this interface: there is no previous version to compare with." | The integration branch holds no contract, and the solution names version 1, not breaking. |
| I5 boundary | PASS | "signed; sent back as a Bearer token; the consumer does not read its content" | No table, class or internal name is promised. The programme's settings name no API style ruleset. The writes take one JSON body, as `constitution/http-api-conventions.mdc` asks. |

### What the author has to do (from the decision packet, not from a row)

The owner has answered all four entries of `CTR-01-decisions.md`, in one message in their own words. Every answer keeps the option given for them, and the contract already says what each answer says.

| Entry | Compared with the contract | To do |
|---|---|---|
| Q1, the reply format | same | list in `folded` |
| Q2, a request that breaks the rules | same rule. The owner's words add "including null values as invalid request", which the provisional answer did not say; `contract.md` line 37 already says it | list in `folded`, and correct the callouts below |
| Q3, username and password | same | list in `folded` |
| Q4, the shop by name | same | list in `folded` |

1. `contract.md`, manifest: add `"folded": ["Q1", "Q2", "Q3", "Q4"]`. The check refuses a pass without it (see callouts).
2. `contract.md` line 255 and manifest lines 303 to 307: the callout says question Q5's answer "is provisional until the owner decides it". The owner has decided it.
3. `contract.md` line 258 and manifest lines 318 to 322: the callout lists null among the author's readings. The owner has confirmed null; the other readings in it stay the author's.

### Notes (no row fails on these)

- The contract says what happens to a refused or expired token, but not to a request with no token at all. The spec requires the token, and the console always sends one, so no consumer is stopped. Saying that a missing token is also answered 401 would keep the build of mk47app-api from choosing another status.
- A new attempt that is both past `keep_by` and refused for another reason is answered 422. Only `contract.md` line 35 gives that order; the spec is silent.
- The contract lists no reply for a sign-in that mk47app-api cannot complete, and the PRD has no message for it. The console has to treat it as any failed call.
- The author's other readings (a repeated stock statement, exact comparison, the order of answers, a sign-in body that is not JSON, only spaces in a part, a repeat after the end date) agree with the signed papers or are not covered by them. None contradicts them.
- Access and input: `recordOffer` needs the token, a refused sign-in does not say which value was wrong, no reply gives an offer back, and the examples hold made-up values only. No part has an upper length, as the PRD decides, so the limit on the size of a request is left to the build.

## consumers

### mk47app-console — unread

There is no call site, handler or spec to read: `origin/develop` at 36763b94ddceea705b263ee3aac9127429999519 holds only the harness, its rules and empty `docs/` folders. Its fit questions are Q4 and Q6 in `CTR-01-questions.md` (kind `contract-fit`, asked to mk47app-console), both recorded as answered "Fits" by the owner.

## callouts

- The contract is not signed yet: this review holds for commit 09c1187 only; the contract and the spec are unchanged since commit 416c8e7.
- The owner resolved the four entries of CTR-01-decisions.md in their own words, and the contract's manifest has no `folded` list: the outcome is findings although every row passes; the words confirm the answers given for the owner, so no field, error, example or rule has to change.
- The provisional answers in CTR-01-decisions.md carry no option letter and the owner's answers do; prayog check compares the letters, so it counts all four as changed: a pass is refused (wrong-next-step) until the contract lists Q1 to Q4 in `folded`; the packet was not edited to get past this.
- The contract still says question Q5 "was answered by someone acting, not by the owner" and is provisional, and that null is the author's reading; the owner has since answered both: the gate would print a risk that no longer exists; the author corrects these callouts in the fold.
- Mk47app-console has no code or spec to read: row I1 rests on the signed solution, the PRD and the fit answers Q4 and Q6.
- The contract says the owner answered the renewed fit question Q6 after being shown a shorter version of it, without the author's readings: of those readings the owner has since confirmed null only; a repeated stock statement, exact comparison and the order of answers are first tested by the build of mk47app-console.
- ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release: as the contract says: an offer can be refused in time, or kept after the operator was told it failed.
- The spec was parsed and compared by script and read against the schemas; no OpenAPI validator was run: a fault only such a tool finds would not be seen here.
- The brief was the fixed one, but the runtime also put in context the bot team's rules file, the user's own rules and messages copied from the coordinator session, one with the same words the decision packet quotes from the owner: no verdict rests on them; the owner's answers are taken from CTR-01-decisions.md.
- Two things outside the read scope were read: the check's own code (contract_review.py, _judge.py and _loops.py in prayog-skills), to find why a pass is refused, and write-contract's contract-schema.md, for the `folded` key; the contract's own path cannot go in the read list, as round 1 found (borrowed-answer): both are named here only and no row rests on them; the contract was read in full and is recorded in sources.

## recommendation

**findings** — the contract goes back to its author for the fold only. No row fails.

1. I1 to I5 pass; no field, error, example or rule has to change.
2. the owner answered packet entries Q1 to Q4 in their own words and the contract has not folded them: list all four in `folded`, and correct the callouts that still call question Q5 provisional and null the author's reading.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "contract": "CTR-01",
  "api": "mk47app-api",
  "version": 1,
  "round": 3,
  "sources": [
    {
      "artifact": "contract",
      "repo": "mk47app/mk47app-api",
      "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "commit": "09c1187961faf03a52ab5bb66cfbf096507afa78",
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
      "effect": "this review holds for commit 09c1187 only; the contract and the spec are unchanged since commit 416c8e7"
    },
    {
      "source": "contract-decisions",
      "what": "the owner resolved the four entries of CTR-01-decisions.md in their own words, and the contract's manifest has no `folded` list",
      "effect": "the outcome is findings although every row passes; the words confirm the answers given for the owner, so no field, error, example or rule has to change"
    },
    {
      "source": "contract-decisions",
      "what": "the provisional answers in CTR-01-decisions.md carry no option letter and the owner's answers do; prayog check compares the letters, so it counts all four as changed",
      "effect": "a pass is refused (wrong-next-step) until the contract lists Q1 to Q4 in `folded`; the packet was not edited to get past this"
    },
    {
      "source": "contract",
      "what": "the contract still says question Q5 \"was answered by someone acting, not by the owner\" and is provisional, and that null is the author's reading; the owner has since answered both",
      "effect": "the gate would print a risk that no longer exists; the author corrects these callouts in the fold"
    },
    {
      "source": "consumer",
      "what": "mk47app-console has no code or spec to read",
      "effect": "row I1 rests on the signed solution, the PRD and the fit answers Q4 and Q6"
    },
    {
      "source": "contract-questions",
      "what": "the contract says the owner answered the renewed fit question Q6 after being shown a shorter version of it, without the author's readings",
      "effect": "of those readings the owner has since confirmed null only; a repeated stock statement, exact comparison and the order of answers are first tested by the build of mk47app-console"
    },
    {
      "source": "assumption",
      "what": "ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release",
      "effect": "as the contract says: an offer can be refused in time, or kept after the operator was told it failed"
    },
    {
      "source": "judge",
      "what": "the spec was parsed and compared by script and read against the schemas; no OpenAPI validator was run",
      "effect": "a fault only such a tool finds would not be seen here"
    },
    {
      "source": "judge",
      "what": "the brief was the fixed one, but the runtime also put in context the bot team's rules file, the user's own rules and messages copied from the coordinator session, one with the same words the decision packet quotes from the owner",
      "effect": "no verdict rests on them; the owner's answers are taken from CTR-01-decisions.md"
    },
    {
      "source": "judge",
      "what": "two things outside the read scope were read: the check's own code (contract_review.py, _judge.py and _loops.py in prayog-skills), to find why a pass is refused, and write-contract's contract-schema.md, for the `folded` key; the contract's own path cannot go in the read list, as round 1 found (borrowed-answer)",
      "effect": "both are named here only and no row rests on them; the contract was read in full and is recorded in sources"
    }
  ],
  "read": [
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "docs/contracts/INIT-MK47APP-002/CTR-01-questions.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-decisions.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-review.md",
    "../mk47app-design/docs/solution/INIT-MK47APP-002.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "constitution/http-api-conventions.mdc",
    ".claude/skills/review-contract/SKILL.md",
    ".claude/skills/review-contract/references/contract-review-schema.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/judge-context.md",
    "prayog-skills/references/code-access.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/decision-packet.md",
    "prayog-skills/references/escalation.md",
    "prayog-skills/delivery-contract.yaml",
    "../mk47app-meta/.prayog/programme.json"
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
    },
    {
      "round": 2,
      "action": "pass",
      "failed": []
    }
  ],
  "carried": [],
  "recommend": {
    "action": "findings",
    "reasons": [
      {
        "id": "1",
        "text": "I1 to I5 pass; no field, error, example or rule has to change",
        "rows": [
          "I1",
          "I2",
          "I3",
          "I4",
          "I5"
        ]
      },
      {
        "id": "2",
        "text": "the owner answered packet entries Q1 to Q4 in their own words and the contract has not folded them: list all four in `folded`, and correct the callouts that still call question Q5 provisional and null the author's reading",
        "rows": [
          "I2"
        ]
      }
    ]
  },
  "handoff": {
    "stage": "review-contract",
    "outcome": "findings"
  }
}
```
