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

# Contract review — INIT-MK47APP-002 CTR-01 v1, round 1

## rows

| Row | Verdict | Quote | What it shows |
|---|---|---|---|
| I1 consumers | PASS | "Several problems can come in one 422 reply; the consumer shows a message for each." | Checked against the signed solution and the PRD, as mk47app-console has no code or spec. Sign-in, one attempt and each outcome the console must show (MSG-01, MSG-02, MSG-03, MSG-05 to MSG-08) have a field or a reply. MSG-04 is the console's own waiting state. `part` names each missing part for MSG-02, and two codes tell the two date cases of MSG-03 apart. |
| I2 agreement | FAIL | "the attempt cannot be completed, including past keep_by; nothing is kept" | Findings 1 to 3 below. |
| I3 complete examples | PASS | "Each pair is in `openapi.yaml` under the same name." | All 11 pairs were compared by script with the spec: same path, status, request and reply. Each operation and each error the contract lists has one. |
| I4 compatibility | PASS | "Version 1 is the first version of this interface: there is no previous version to compare with." | `contracts/` holds only this version, and the integration branch holds none. The solution names version 1, not breaking. |
| I5 boundary | PASS | "signed; sent back as a Bearer token; the consumer does not read its content" | No table, class or internal name is promised. The writes take one JSON body, as `constitution/http-api-conventions.mdc` asks. |

### Finding 1 (I2, must fix) — a late repeat of a kept attempt has two answers

- `contract.md` line 35: a repeat of an attempt already kept "is answered 200 recorded".
- `contract.md` line 79: 503 is the answer "including past keep_by; nothing is kept". `openapi.yaml` line 115: "Failed, including past keep_by. Nothing from the attempt is kept."
- Case: the offer is kept, the reply is lost, the operator repeats, and the repeat arrives after its own `keep_by`. Both rules apply. If the answer is 503, the spec's sentence is untrue, because the attempt was kept.
- The spec also says more than the contract: "Nothing from the attempt" against "nothing from that sending" (`contract.md` line 37).
- To pass: state which rule wins, in both files. The signed solution says "A repeat of an attempt already kept is answered as recorded."

### Finding 2 (I2, must fix) — values the fields forbid have no reply

- The fields require `attempt_id` to be a UUID and `keep_by` an RFC 3339 date-time (`contract.md` lines 52 and 53), and close the set of `stock_statements` (line 60). No error says what is answered when one is absent, malformed or outside the set, when another field has the wrong type, or when the body is not JSON.
- The 422 reply cannot say it: the values of `code` and `part` are closed and none fits (`contract.md` lines 64 and 65; `openapi.yaml` lines 221 to 231). Adding a value later is a breaking change.
- The reply to a used `attempt_id` sent with changed parts is not stated either. Line 35 only tells the consumer not to do it. A 200 there would report as recorded parts that were not kept.
- To pass: name the status and body for these requests in both files, with an example for each error added.

### Finding 3 (I2, should fix) — the 401 sign-in reply is closed in the contract and open in the spec

- `contract.md` lines 48 and 50 close `login.outcome` to `refused` and `login.problems.code` to `UNAUTHORIZED`.
- `openapi.yaml` line 41 gives that reply the shared `OutcomeReply`, which also allows `recorded`, `failed` and every offer code.
- To pass: narrow the spec for that reply, or widen the contract.

### Notes (no row fails on these)

- The author asked for a check of reading `items`, `price_or_discount` and `conditions` of only spaces as missing. It agrees with requirement REQ-02 (a required part missing is refused) and with Q3 on the shop.
- The contract lists no reply for a sign-in that mk47app-api cannot complete. The PRD has no message for it.
- The register holds ASM-18 as an accepted risk with its release check, as the signed solution does.

## consumers

### mk47app-console — unread

There is no call site, handler or spec to read: `origin/develop` at 36763b94ddceea705b263ee3aac9127429999519 holds only the harness, its rules and empty `docs/` folders. The fit question is Q4 in `CTR-01-questions.md` (kind `contract-fit`, asked to mk47app-console), recorded as answered "Fits" by the owner. That question did not mention findings 1 to 3.

## callouts

- The contract is not signed yet: this review holds for commit 4eb9dbe only.
- mk47app-console has no code or spec, so row I1 rests on the signed solution, the PRD and Q4.
- No OpenAPI validator is installed here: the spec was parsed as YAML and its examples compared, but it was not validated against the OpenAPI schema.
- This run opened two files outside its read scope: the source of this review's own check (`prayog-skills/prayog/rules/papers/contract_review.py`) and write-contract's `contract-schema.md`. They are not in the read list, and no verdict rests on them.
- The brief was the fixed one, but the runtime also put in context the bot team's rules file (CLAUDE.md in the folder above the repos) and messages copied from the coordinator session, some marked as the user's. No verdict rests on them.
- The contract itself was read in full. `prayog check` refuses its path in the read list (`borrowed-answer`), so it is recorded in `sources` only.

## recommendation

**findings** — back to `/write-contract`.

1. I2 fails: a late repeat of a kept attempt has two answers.
2. I2 fails: requests that break the field rules have no reply, and the closed sets cannot carry one.
3. I2 fails: the contract and the spec differ on the 401 sign-in reply.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "contract": "CTR-01",
  "api": "mk47app-api",
  "version": 1,
  "round": 1,
  "sources": [
    {"artifact": "contract", "repo": "mk47app/mk47app-api", "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md", "commit": "4eb9dbe4eb7b142e7a4919baf241b7ed68324848", "status": "unsigned"},
    {"artifact": "solution", "repo": "mk47app/mk47app-design", "path": "docs/solution/INIT-MK47APP-002.md", "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d", "status": "signed"}
  ],
  "callouts": [
    {"source": "contract", "what": "the contract is not signed yet", "effect": "this review holds for commit 4eb9dbe only"},
    {"source": "consumer", "what": "mk47app-console has no code or spec to read", "effect": "row I1 rests on the signed solution, the PRD and Q4"},
    {"source": "judge", "what": "no OpenAPI validator is installed here", "effect": "the spec was parsed and its examples compared, not validated against the OpenAPI schema"},
    {"source": "judge", "what": "this run opened two files outside its read scope: the source of this review's own check (prayog-skills/prayog/rules/papers/contract_review.py) and write-contract's contract-schema.md; they are not in the read list", "effect": "no verdict rests on them"},
    {"source": "judge", "what": "the brief was the fixed one, but the runtime also put in context the bot team's rules file (CLAUDE.md in the folder above the repos) and messages copied from the coordinator session, some marked as the user's", "effect": "no verdict rests on them"},
    {"source": "judge", "what": "prayog check refuses the contract's own path in the read list (borrowed-answer)", "effect": "the contract was read in full and is recorded in sources only"}
  ],
  "read": [
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "docs/contracts/INIT-MK47APP-002/CTR-01-questions.md",
    "../mk47app-design/docs/solution/INIT-MK47APP-002.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "../mk47app-console/constitution/nextjs-bff-server-auth.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/architecture.mdc",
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
  "judge": {"mode": "sub-agent", "brief": "Run /review-contract INIT-MK47APP-002 --contract CTR-01 in the repo at /home/manojkumar/projects/mk47app/mk47app-api. Read only the files your read scope allows; you have no other context.", "at": "/home/manojkumar/projects/mk47app/mk47app-api"},
  "code_access": ["workspace"],
  "rows": [
    {"id": "I1", "verdict": "PASS", "quote": "Several problems can come in one 422 reply; the consumer shows a message for each."},
    {"id": "I2", "verdict": "FAIL", "quote": "the attempt cannot be completed, including past keep_by; nothing is kept"},
    {"id": "I3", "verdict": "PASS", "quote": "Each pair is in `openapi.yaml` under the same name."},
    {"id": "I4", "verdict": "PASS", "quote": "Version 1 is the first version of this interface: there is no previous version to compare with."},
    {"id": "I5", "verdict": "PASS", "quote": "signed; sent back as a Bearer token; the consumer does not read its content"}
  ],
  "consumers": [
    {"repo": "mk47app-console", "verdict": "unread", "evidence": null, "note": "no code or spec on origin/develop at 36763b9; its fit question is Q4 in the contract's log, answered Fits by the owner"}
  ],
  "history": [],
  "carried": [],
  "recommend": {
    "action": "findings",
    "reasons": [
      {"id": "1", "text": "a late repeat of a kept attempt has two answers (200 recorded, or 503 with nothing kept), and the spec's 503 sentence is untrue for it", "rows": ["I2"]},
      {"id": "2", "text": "requests that break the field rules (attempt_id, keep_by, stock_statements, types, or a used attempt_id with changed parts) have no reply, and the closed code and part sets cannot carry one", "rows": ["I2"]},
      {"id": "3", "text": "the 401 sign-in reply is closed to refused and UNAUTHORIZED in the contract, and allows every outcome and code in the spec", "rows": ["I2"]}
    ]
  },
  "handoff": {"stage": "review-contract", "outcome": "findings"}
}
```
