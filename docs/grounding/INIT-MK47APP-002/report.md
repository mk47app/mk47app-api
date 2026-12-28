---
contract-version: "3"
skill: ground-solution
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: tech-lead
lane: spec
act: judge
actor: claude-code
actor-type: agent
on-behalf-of: kmanoj845
contributors: none
model: claude-sonnet-5-6
---

# Grounding report: INIT-MK47APP-002, mk47app-api

mk47app-api is in. It provides contract CTR-01 (recording an offer), version 1, and the repo holds no product code at c0a2b9c, so everything its share needs is still to be built. Nothing read here refutes the signed solution. No product or domain question came out of this repo.

## in-or-out

| Id | Verdict | What this repo does |
|---|---|---|
| CAP-01 (record one shop's offer) | in | checks each attempt and keeps the offer |
| CAP-02 (only with the shop's agreement) | in | refuses an attempt without the confirmation and keeps the confirmation |
| CAP-03 (limit recording, keep actions traceable) | in | signs the test operator in, refuses others, keeps who and when, gives no record back |
| REQ-01, REQ-02, REQ-03, REQ-11 | in | keeps the parts as stated; refuses missing parts, an unknown shop and impossible dates |
| REQ-04, REQ-05, REQ-06 | in | answers each attempt with an outcome, keeps all or nothing, nothing after `keep_by`, once per attempt |
| REQ-07 | in | refuses an attempt without the confirmation; dropping it when a part changes is mk47app-console's (solution decision SLD-04) |
| REQ-08, REQ-09 | in | refuses a person it cannot identify; keeps who and when |
| REQ-10 | in | no operation or reply of this service gives an offer or who recorded it back |
| CTR-01 | provider, version 1 | the two operations `login` and `recordOffer` |

## as-built

Outside the harness and vendored folders, the tracked files are the contract (`contracts/INIT-MK47APP-002-CTR-01/v1/`), empty `docs/grounding/`, `docs/migration/` and `docs/spec/` folders, and repository set-up files. There is no `src/`, no `tests/`, no build manifest, no `docs/specification/` and no architecture decision record. No CAP or REQ has code evidence.

By requirement, searched in `contracts/`, `docs/spec/` and `docs/migration/`:

| Requirement | Code today |
|---|---|
| REQ-01 | no operation that records an offer and no store |
| REQ-02 | no check for a missing part |
| REQ-11 | no preloaded shop and no shop check |
| REQ-03 | no date check and no shop time zone |
| REQ-04 | no reply that states an outcome |
| REQ-05 | no transaction and no `keep_by` check |
| REQ-06 | no attempt identity and no repeat handling |
| REQ-07 | no check of the agreement confirmation |
| REQ-08 | no sign-in, token or token check |
| REQ-09 | nothing keeps who or when |
| REQ-10 | no operation at all, so none returns an offer or who recorded it |

What the code confirms of the solution and the contract:

- This repo has no earlier interface or record, so version 1 of CTR-01 changes nothing that exists (ASM-19).
- The rules this repo follows say that only an identity service issues tokens (`constitution/architecture.mdc`, section JWT verification), as solution decision SLD-01 says (ASM-20).
- Nothing here reads an offer back or returns who recorded it (ASM-21).

## gaps

All to be built in this repo:

- The service itself: layout, entry point, settings, logging, build manifest, lock file, `Makefile`, scripts and tests (all of REQ-01 to REQ-11).
- `POST /api/v1/auth/login`, the token it issues and the check of that token (REQ-08, CTR-01).
- `POST /api/v1/offers` with the order of answers, the request rules and the refusals (REQ-01 to REQ-03, REQ-07, REQ-11, CTR-01).
- A durable store of each offer with its confirmation, who and when, and its migration (REQ-01, REQ-05, REQ-06, REQ-09).
- The preloaded test shop with its local date, and the one test operator (REQ-03, REQ-08, REQ-11).

## impact

No existing behaviour, data or caller changes: the repo has none (CTR-01, ASM-19). mk47app-console is the one consumer the solution names, and it merges after this repo (CTR-01). The new durable things are a store of offers and a key that signs tokens (REQ-05, REQ-08); neither is deployed in this item.

## harness

The build manifest and `tests/` do not exist, so the repo has no test command that runs today. The rule this repo follows names `make test`, which runs pytest on `tests/` (`constitution/python-tooling.mdc`). It cannot run this item's acceptance tests until the service's set-up is added: engineering item GRI-01. `.harness/profile.yaml` was not read in this run, on the caller's instruction, so the tests directory and the other layout settings come from the constitution and the repo's file list.

## risks

- The rules refer to a chassis (`python-fastapi-foundation`) and its migration scripts, none of which is in this repo. Applying a migration to a live database is a person's step (`constitution/database-migrations.mdc`), which the trial of the two repos together will need (REQ-05).
- The framework's default validation reply and the rules' 401 envelope differ from the reply CTR-01 promises; the default reply also returns what was sent (CTR-01, REQ-10): GRI-05.
- No source gives the test shop's name or where it is, and REQ-03 decides "today" by where the shop is. This report treats both as set-up values with no default, not as values to choose here (GRI-04).
- Parts are kept exactly as stated with no upper length (REQ-01); some stores refuse some characters, for example U+0000 in PostgreSQL text (GRI-03).
- Two accepted risks of the signed papers stay as they are: a lost reply (REQ-05, accepted for this item) and a reset of this service's clock (ASM-18, accepted until release).
- The solution names the impact map and candidate papers as unsigned at the time it was written. `prayog upstream` now passes on the solution and impact map on their integration branch.

## questions

None. No product or domain item was found, so there is no `questions.md`. Every open item is engineering and stays for `/write-spec`:

| Item | For the spec |
|---|---|
| GRI-01 | the service set-up and test command |
| GRI-02 | this service as token issuer, against its own rule |
| GRI-03 | the store: all or nothing, once per attempt, `keep_by`, exact text |
| GRI-04 | how the test shop and test operator are set up |
| GRI-05 | the reply shape and order of answers |
| GRI-06 | cases CTR-01 states no reply for |

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "solution_source": {
    "repo": "mk47app/mk47app-design",
    "via": "clone",
    "sha": "194b54a4921fbbc2b7961b46e32678cf7def2679"
  },
  "sources": [
    {
      "artifact": "solution",
      "repo": "mk47app/mk47app-design",
      "path": "docs/solution/INIT-MK47APP-002.md",
      "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d",
      "status": "signed"
    },
    {
      "artifact": "impact",
      "repo": "mk47app/mk47app-design",
      "path": "docs/impact/INIT-MK47APP-002.md",
      "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d",
      "status": "signed"
    },
    {
      "artifact": "contract",
      "repo": "mk47app/mk47app-api",
      "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
      "commit": "c0a2b9c33ef387439ce8fc8766657e41c33c1664",
      "status": "signed"
    }
  ],
  "callouts": [
    {
      "source": "code",
      "what": "mk47app-api holds no product code, build manifest or tests at c0a2b9c",
      "effect": "no id has code evidence and no test command runs today (GRI-01)"
    },
    {
      "source": "harness",
      "what": ".harness/profile.yaml was not read, on the caller's instruction",
      "effect": "the repo's layout settings are taken from the constitution and the file list; check them in the spec lane"
    },
    {
      "source": "author",
      "what": "this run had the bot team's rules file, CLAUDE.md in the folder above the repos, and messages from the launching session in context; they are outside the read scope and so are not in the read list",
      "effect": "no finding of this report rests on them"
    }
  ],
  "read": [
    "docs/grounding/INIT-MK47APP-002/solution.md",
    "../mk47app-design/docs/solution/INIT-MK47APP-002.md",
    "../mk47app-design/docs/impact/INIT-MK47APP-002.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "../mk47app-meta/.prayog/programme.json",
    "../mk47app-meta/.prayog/service-catalog-mk47app.yaml",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    ".gitmodules",
    "constitution/architecture.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/python-tooling.mdc",
    "constitution/testing-verify-flows.mdc",
    "constitution/infra-services.mdc",
    "constitution/database-migrations.mdc",
    "constitution/repository-pattern.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/fail-fast.mdc",
    "constitution/spec-driven-development.mdc",
    ".claude/skills/ground-solution/SKILL.md",
    ".claude/skills/ground-solution/references/grounding.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/code-access.md",
    "prayog-skills/references/manifest-core.md",
    "prayog-skills/references/forge-reads.md",
    "prayog-skills/references/ids.md",
    "prayog-skills/references/question-message.md"
  ],
  "code_access": [
    "workspace"
  ],
  "caps": [
    {
      "id": "CAP-01",
      "verdict": "in",
      "why": "checks each attempt and keeps the offer"
    },
    {
      "id": "CAP-02",
      "verdict": "in",
      "why": "refuses an attempt without the shop's agreement confirmed and keeps the confirmation"
    },
    {
      "id": "CAP-03",
      "verdict": "in",
      "why": "signs the test operator in, refuses others, keeps who and when, gives no record back"
    }
  ],
  "reqs": [
    {
      "id": "REQ-01",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-02",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-11",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-03",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-04",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-05",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-06",
      "cap": "CAP-01",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-07",
      "cap": "CAP-02",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-08",
      "cap": "CAP-03",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-09",
      "cap": "CAP-03",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    },
    {
      "id": "REQ-10",
      "cap": "CAP-03",
      "verdict": "in",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    }
  ],
  "contracts": [
    {
      "id": "CTR-01",
      "role": "provider",
      "version": 1,
      "sha256": "bebbf48071fa85893d280a57bbd1a5583eb94522d9f07688576a039a4075e041",
      "evidence": [],
      "searched": [
        "contracts",
        "docs/spec",
        "docs/migration"
      ]
    }
  ],
  "assumptions": [
    {
      "id": "ASM-18",
      "assumption": "mk47app-api's clock is not reset between the reply mk47app-console took its time from and the keeping of the offer",
      "kind": "bet",
      "evidence": "assumed",
      "kills_shape": false,
      "confirm_by": {
        "who": "tech-lead",
        "stage": "release"
      },
      "status": "accepted-risk",
      "status_note": "Accepted by the owner for this item only until release (solution decision packet Q5); no code here can show it",
      "if_false": "the time limit is measured another way, such as holding the offer until a second call",
      "shown_false_by": "an offer is kept after the console reported failure for lateness, or an attempt sent in time is refused as late"
    },
    {
      "id": "ASM-19",
      "assumption": "mk47app-api has no earlier interface or offer record that contract CTR-01 version 1 would change",
      "kind": "code",
      "evidence": "observed",
      "kills_shape": false,
      "confirm_by": {
        "who": "tech-lead",
        "stage": "spec"
      },
      "status": "confirmed",
      "status_note": "git ls-files at c0a2b9c: no product code; contracts/INIT-MK47APP-002-CTR-01/v1/ is the only contract",
      "if_false": "the spec must state what changes for existing callers and data"
    },
    {
      "id": "ASM-20",
      "assumption": "mk47app-api's rules say only an identity service issues tokens, so signing the operator in departs from them",
      "kind": "code",
      "evidence": "observed",
      "kills_shape": false,
      "confirm_by": {
        "who": "tech-lead",
        "stage": "spec"
      },
      "status": "confirmed",
      "status_note": "constitution/architecture.mdc, section JWT verification",
      "if_false": "no departure needs stating in the spec"
    },
    {
      "id": "ASM-21",
      "assumption": "nothing in mk47app-api gives a recorded offer or who recorded it back",
      "kind": "code",
      "evidence": "observed",
      "kills_shape": false,
      "confirm_by": {
        "who": "tech-lead",
        "stage": "spec"
      },
      "status": "confirmed",
      "status_note": "git ls-files at c0a2b9c: no product code",
      "if_false": "the spec must close that route (REQ-10)"
    }
  ],
  "items": [
    {
      "id": "GRI-01",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-01"
      ],
      "text": "The repo has no service set-up: no source tree, build manifest, Makefile, scripts or tests, so no test command runs",
      "for_spec": "Set up the service as the constitution lays it out, with make test able to run this item's acceptance tests in tests/, the pipeline's checks and the migration scripts"
    },
    {
      "id": "GRI-02",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-08",
        "REQ-09"
      ],
      "text": "Solution decision SLD-01 makes this service a token issuer, which its rules give to a separate identity service; it has no key, issuer or token check",
      "for_spec": "State the departure (decision record), and decide the signing method, how the key is supplied, the token's lifetime and what identifies the test operator in it"
    },
    {
      "id": "GRI-03",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-01",
        "REQ-05",
        "REQ-06",
        "REQ-09"
      ],
      "text": "There is no store; an offer must be kept whole or not at all, once per attempt_id even when two sendings arrive together, nothing after keep_by, with each part exactly as stated",
      "for_spec": "Choose the store and its migration, where keep_by is checked so nothing is committed later, how one attempt_id is kept to one record, and how every string the contract accepts is kept or failed"
    },
    {
      "id": "GRI-04",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-03",
        "REQ-08",
        "REQ-11"
      ],
      "text": "Nothing preloads the test shop or sets up the test operator, and no source states the shop's name, its time zone or the sign-in values; the signed PRD leaves set-up of the operator outside this item",
      "for_spec": "Make the shop's name, the shop's time zone and the operator's username and password set-up values with no default in code, fail at start when one is missing, and keep no password in plain text in the store or the repo"
    },
    {
      "id": "GRI-05",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-02",
        "REQ-07",
        "REQ-10"
      ],
      "text": "The framework's default validation reply and the rules' 401 envelope are not the reply CTR-01 promises, and default type coercion would accept values the contract calls INVALID_REQUEST",
      "for_spec": "Produce outcome, problems and server_time on every reply the contract lists, with strict types, no echo of what was sent, and the contract's order: token, request rules, repeat, refusals, keep_by"
    },
    {
      "id": "GRI-06",
      "route": "engineering",
      "refs": [
        "CTR-01",
        "REQ-05",
        "REQ-08"
      ],
      "text": "CTR-01 states no reply for a record request with no token or for a sign-in the service cannot complete, and only contract.md (not openapi.yaml) says a late attempt with another fault is answered 422",
      "for_spec": "Answer no token as a refused token, decide the failed sign-in reply without changing what CTR-01 promises (a change goes through /correct-course), and test the 422-before-503 order"
    }
  ],
  "programme_repos": [
    "mk47app-meta",
    "mk47app-design",
    "mk47app-api",
    "mk47app-console",
    "mk47app-web",
    "mk47app-shopper"
  ],
  "harness": {
    "command": "make test",
    "runs_acceptance": false,
    "item": "GRI-01"
  },
  "verdict": "in",
  "handoff": {
    "stage": "ground-solution",
    "outcome": "pass"
  }
}
```
