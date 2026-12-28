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

# Contract review — INIT-MK47APP-002 CTR-01 v1, round 4

## rows

| Row | Verdict | Quote | What it shows |
|---|---|---|---|
| I1 consumers | PASS | "Several problems can come in one 422 reply; the consumer shows a message for each." | Checked against the signed solution and the PRD, as mk47app-console has no code or spec. Sign-in, one attempt, a repeat, and each outcome the console must show (MSG-01 to MSG-03, MSG-05 to MSG-08) have a field or a reply. MSG-04 is the console's own waiting state. `server_time` is in every listed reply, so the console can set `keep_by` (SLD-05). |
| I2 agreement | PASS | "Next, a request that breaks this contract's rules for what is sent is answered 422 `INVALID_REQUEST`. Next, a repeat of a kept attempt is answered 200." | By script: the 23 fields agree between the table and the manifest, and with the spec's types, required lists and closed sets. By reading: the rules, errors and order of answers do not contradict each other or the owner's four answers. |
| I3 complete examples | PASS | "Each pair is in `openapi.yaml` under the same name." | By script: all 13 pairs are in the spec with the same path, status, request and reply, and the spec holds no other pair. Each operation and each error has one. |
| I4 compatibility | PASS | "Version 1 is the first version of this interface: there is no previous version to compare with." | The integration branch holds no contract, and the solution names version 1, not breaking. |
| I5 boundary | PASS | "signed; sent back as a Bearer token; the consumer does not read its content" | No table, class or internal name is promised. The programme's settings name no API style ruleset. The writes take one JSON body, as `constitution/http-api-conventions.mdc` asks. |

### What round 3 asked for

All three points are done, in `contract.md` only; the spec is unchanged since round 3.

1. `folded` lists Q1 to Q4 (`contract.md` line 640). By script, each owner answer in `CTR-01-decisions.md` is the provisional text with an option letter and the owner's confirmation added, so no field, error, example or rule had to change.
2. The callout that called question Q5's answer provisional is gone.
3. Null is no longer listed as the author's reading; the callout says the owner confirmed it.

### Notes (no row fails on these)

- A request with no token at all has no stated answer (see callouts).
- A new attempt that is both past `keep_by` and refused for another reason is answered 422. Only `contract.md` line 35 gives that order; the spec is silent.
- The contract lists no reply for a sign-in that mk47app-api cannot complete, and the PRD has no message for it. The console has to treat it as any failed call.
- The author's readings left for this review (a repeated stock statement, exact comparison, the order of answers, a sign-in body that is not JSON, only spaces in a part, a repeat after the end date) agree with the signed papers or are not covered by them. None contradicts them.
- Access and input: `recordOffer` needs the token, a refused sign-in does not say which value was wrong, no reply gives an offer back, and the examples hold made-up values only. No part has an upper length, as the PRD decides, so the limit on the size of a request is left to the build.

## consumers

### mk47app-console — unread

There is no call site, handler or spec to read: `origin/develop` at 36763b94ddceea705b263ee3aac9127429999519 holds only the harness, its rules and empty `docs/` folders. Its fit questions are Q4 and Q6 in `CTR-01-questions.md` (kind `contract-fit`, asked to mk47app-console), both recorded as answered "Fits" by the owner.

## callouts

- The contract is not signed yet: this review holds for commit 2812d6f only.
- mk47app-console has no code or spec to read: row I1 rests on the signed solution, the PRD and the fit answers Q4 and Q6.
- The contract says the owner answered the renewed fit question Q6 after being shown a shorter version of it, without the author's readings: of those readings the owner has since confirmed null only; a repeated stock statement, exact comparison and the order of answers are first tested by the build of mk47app-console.
- Neither the contract nor the spec says what a request to record with no token at all is answered: the console always sends a token, so no consumer is stopped; the spec of mk47app-api has to settle it, and 401 as for a refused token is the reading that fits requirement REQ-08.
- ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release: as the contract says: an offer can be refused in time, or kept after the operator was told it failed.
- The spec was parsed and compared by script and read against the schemas; no OpenAPI or JSON Schema validator was available: a fault only such a tool finds would not be seen here.
- The brief was the fixed one, but the runtime also put in context the bot team's rules file, the user's own rules and messages copied from the coordinator session, one with the same words the decision packet quotes from the owner: no verdict rests on them; the owner's answers are taken from CTR-01-decisions.md.
- The contract's own path is not in the read list, because the check refuses it there (borrowed-answer, found in round 1): the contract was read in full and is recorded in sources.

## recommendation

**pass** — the contract can go to its pull request.

1. I1 to I5 pass.
2. The owner resolved packet entries Q1 to Q4 and the contract lists all four in `folded`; its rules say what each answer says.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "contract": "CTR-01",
  "api": "mk47app-api",
  "version": 1,
  "round": 4,
  "sources": [
    {
      "artifact": "contract",
      "repo": "mk47app/mk47app-api",
      "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "commit": "2812d6fb89111acdebb5f43f5ecdb2677c1960d4",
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
      "effect": "this review holds for commit 2812d6f only"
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
      "source": "contract",
      "what": "neither the contract nor the spec says what a request to record with no token at all is answered",
      "effect": "the console always sends a token, so no consumer is stopped; the spec of mk47app-api has to settle it, and 401 as for a refused token is the reading that fits requirement REQ-08"
    },
    {
      "source": "assumption",
      "what": "ASM-18: nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this until release",
      "effect": "as the contract says: an offer can be refused in time, or kept after the operator was told it failed"
    },
    {
      "source": "judge",
      "what": "the spec was parsed and compared by script and read against the schemas; no OpenAPI or JSON Schema validator was available",
      "effect": "a fault only such a tool finds would not be seen here"
    },
    {
      "source": "judge",
      "what": "the brief was the fixed one, but the runtime also put in context the bot team's rules file, the user's own rules and messages copied from the coordinator session, one with the same words the decision packet quotes from the owner",
      "effect": "no verdict rests on them; the owner's answers are taken from CTR-01-decisions.md"
    },
    {
      "source": "judge",
      "what": "the contract's own path is not in the read list, because the check refuses it there (borrowed-answer, found in round 1)",
      "effect": "the contract was read in full and is recorded in sources"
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
    },
    {
      "round": 3,
      "action": "findings",
      "failed": []
    }
  ],
  "carried": [],
  "recommend": {
    "action": "pass",
    "reasons": [
      {
        "id": "1",
        "text": "I1 to I5 pass",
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
        "text": "the owner resolved packet entries Q1 to Q4 and the contract lists all four in folded; its rules say what each answer says",
        "rows": [
          "I2"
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
        "contracts/INIT-MK47APP-002-CTR-01/v1/"
      ]
    }
  }
}
```
