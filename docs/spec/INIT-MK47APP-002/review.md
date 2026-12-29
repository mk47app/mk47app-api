---
contract-version: "3"
skill: review-spec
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
model: claude-opus-5-6
---

# Spec review: INIT-MK47APP-002, mk47app-api, round 1

## summary

The package passes. It does what the PRD and contract CTR-01 (recording an offer) ask, and no finding is critical. The owner's comment, to refuse dates not in the contract's format and test it, is met: the spec refuses them and three cases test it. Three rows fail as should-fix: the test cases (S5), what each task is given (S8) and agreement between the papers (S9). The main one is that the spec still calls the owner's answers provisional. Reviewed at commit c65a824.

This review replaces the one made at 27f3a65, before the owner's answers and the revised test cases.

## rows

| Row | Verdict | Severity | Why |
|---|---|---|---|
| S1 | PASS | none | Checked REQ by REQ against the PRD. The 10-second screen bound (REQ-04) and dropping a confirmation (REQ-07) are mk47app-console's by the signed solution. |
| S2 | PASS | none | Agrees with the grounding's as-built and gaps; GRI-01 to GRI-06 are each resolved. No REQ is widened. |
| S3 | PASS | none | Operations, order of answers, request rules, errors and version agree with the contract, including the date format. The sign-in 500 is stated as not listed by the contract. |
| S4 | PASS | none | The ADR's two options both satisfy the PRD and CTR-01 and differ at run time in what key can make a token. No spec-only decision passes the ADR test. None is deferred. |
| S5 | FAIL | should-fix | Findings 1 and 2. The two test case findings of the last review are fixed. |
| S6 | PASS | none | Same data, holder and lifetime as the PRD's data flows. Refused and failed attempts are not kept. |
| S7 | PASS | none | Wave 1 is provable without the store; wave 2 by `make test`, which needs a person's PostgreSQL 16. TSK-W2-04's live check is a person's and names no command, but `make test` already exercises every REQ of the wave. |
| S8 | FAIL | should-fix | Findings 8, 9 and 10. The work manifest has not changed since the last review. |
| S9 | FAIL | should-fix | Findings 3 to 7. |
| S10 | PASS | none | The readings that touch what the operator sees now have the owner's recorded answer (decisions.md Q2, Q4, Q5, Q6 and Q7). |

The verbatim quote for each row is in the manifest.

## recommendation

**pass**, to the spec pull request.

Findings, all should-fix:

1. (S5) TCS-065 (test-cases.md line 418) says no reply holds a token, and its steps include a sign-in that succeeds. Contract CTR-01 (recording an offer) requires `token` in that reply, so the case fails a correct service. ACT-10 (spec.md line 268) says the same. The token in the 200 sign-in reply has to be the stated exception.
2. (S5) The contract sends `part` only with MISSING_PART, UNKNOWN_SHOP, END_BEFORE_START and END_DATE_PAST, and never as null. No case checks that `part` is absent with AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST or UNAUTHORIZED (for example TCS-023, TCS-010, TCS-056), so a reply with `part: null` passes every case.
3. (S9) The spec still says the owner has not answered, but decisions.md records the owner's answer to all seven questions and the ADR is `accepted`. Out of date in spec.md: lines 23-24 (answers provisional), 195-196 (late keep left open), 229-231 (store away left for the owner), 251-253 (MSG-07 reading) and callouts 300-303 (one says the ADR stays proposed). Out of date in manifest.yaml: the status notes of ASM-25 and ASM-26 (lines 884, 899). The gate prints these callouts to the signer. decisions.md is dropped at the spec gate, so the out-of-date words are what would stay in the merged papers.
4. (S9) The spec's review record (spec.md line 407) says the owner's date comment is 'not yet applied to the spec or the test cases'. The test cases now apply it (TCS-012, TCS-072, TCS-073), and BEH-02 (line 44) already refuses any date not written YYYY-MM-DD. The record should say so.
5. (S9) BEH-04 (spec.md lines 50-52) still does not say that END_BEFORE_START and END_DATE_PAST carry `part: end_date`. The contract does and the cases now expect it. Carried from the last review.
6. (S9) BEH-05 (spec.md line 55) says an unclear commit is the one case with no reply. SDC-07 (lines 222-226), ACT-06 and TCS-040 also send no reply when the handler fails or is cancelled after a successful commit. Carried from the last review.
7. (S9) ASM-29 is `carried` to the plan (manifest.yaml line 943), but the spec's manifest has no callout for it, so the gate does not show it. TSK-W1-01 implements REQ-01 in the work manifest, but the trace (spec.md line 395) leaves it out. ACT-13 does not name the database URL (TCS-074) and ACT-06 does not name the encoding check (TCS-043). Carried from the last review.
8. (S8) Task contexts still leave out what the task needs (manifest.yaml). TSK-W2-02 and TSK-W1-03 do not list the contract files. TSK-W2-02 lacks `src/configs/settings.py` and `src/utils/clock.py`, though it checks the shop name and today's date (lines 594-603). TSK-W2-03 lacks the spec's interfaces section, the clock and `src/infra_services/postgres_service.py` (lines 669-682). Carried from the last review.
9. (S8) TSK-W2-01 adds a required database URL and an encoding check at start, but does not list the wave 1 tests that start the service (`tests/unit/test_settings.py`, `tests/unit/test_auth.py`), which TCS-079 and TCS-080 need to keep passing. TSK-W2-03 must pass ACT-08 without REQ-08 in `implements` or the sign-in tests in its files (line 689). Carried from the last review; the cases tied to the wrong task are fixed.
10. (S8) Three things a builder would have to invent. There is no time limit for looking up a kept offer (behaviour step 3): BEH-05 (spec.md line 54) limits only a new attempt. SDC-07 does not say how long a commit that gives no answer is waited for before it counts as unclear. SDC-01 does not name `cryptography`, which PyJWT needs for RS256. Carried from the last review.

For the owner; neither was decided here:

- ASM-27 (shop settings and operator username do not change while offers are kept) and ASM-28 (no clock reset between the readings and the commit) are marked as accepted by someone acting. The owner accepted 'the listed limits', but decisions.md does not list these two. The owner should say whether the acceptance covers them.
- The owner's date comment is read as covering `keep_by` as well as the two dates. The wrong-format replies are the contract's: MISSING_PART for a date, INVALID_REQUEST for `keep_by`.

## manifest

```json
{
  "spec": "docs/spec/INIT-MK47APP-002/spec.md",
  "read": [
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/spec/INIT-MK47APP-002/questions.md",
    "docs/spec/INIT-MK47APP-002/decisions.md",
    "docs/spec/INIT-MK47APP-002/review.md",
    "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
    "docs/grounding/INIT-MK47APP-002/report.md",
    "docs/grounding/INIT-MK47APP-002/solution.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "constitution/architecture.mdc",
    "constitution/python-tooling.mdc",
    "constitution/database-migrations.mdc",
    "constitution/testing-verify-flows.mdc",
    "constitution/infra-services.mdc",
    "constitution/repository-pattern.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/pydantic-schemas.mdc",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/judge-context.md",
    "prayog-skills/references/escalation.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/manifest-core.md",
    "prayog-skills/delivery-contract.yaml"
  ],
  "sources": [
    {
      "artifact": "spec",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/spec.md",
      "commit": "c65a8249de852222293979f8907a1cc6e849e967",
      "status": "unsigned"
    },
    {
      "artifact": "test-cases",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "commit": "c65a8249de852222293979f8907a1cc6e849e967",
      "status": "unsigned"
    },
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "c65a8249de852222293979f8907a1cc6e849e967",
      "status": "unsigned"
    },
    {
      "artifact": "grounding-report",
      "repo": "mk47app/mk47app-api",
      "path": "docs/grounding/INIT-MK47APP-002/report.md",
      "commit": "c65a8249de852222293979f8907a1cc6e849e967",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "spec",
      "what": "the spec, work-manifest, test cases and grounding are on this lane's branch, not the integration branch",
      "effect": "they are signed together at the spec gate"
    },
    {
      "source": "test-cases",
      "what": "on this lane's branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "work-manifest",
      "what": "on this lane's branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "grounding-report",
      "what": "on this lane's branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "judge",
      "what": "the bot team's rules file, the user's global instructions and memory index, and the owner's message to the launching session were in this run's context, outside the read scope; this run also read the review validator, searched the resolve-spec skill for the word comment, and ran the checks of write-tests, resolve-spec and the spec gate",
      "effect": "no row rests on them; the owner's answers are taken from decisions.md and the spec's review record"
    },
    {
      "source": "spec",
      "what": "the run-time checks behind ASM-22, ASM-23, ASM-24 and ASM-30 have no script in the repo and were not repeated here",
      "effect": "they rest on the author's report until TCS-036, TCS-040, TCS-044 and TCS-058 run in the build"
    },
    {
      "source": "review-spec",
      "what": "the test cases were revised after the last review but the spec and test cases both still say round 1, so this review is round 1 too and replaces the last one",
      "effect": "history is empty; the last review's failing rows are listed in carried, and its text is in git at 17d438f"
    }
  ],
  "rows": {
    "S1": {
      "verdict": "PASS",
      "quote": "that is absent, empty or holds both values. Each is a `MISSING_PART` with its `part`. Nothing is written.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S2": {
      "verdict": "PASS",
      "quote": "contract CTR-01 (recording an offer), version 1. The repo holds no product code, so the service is built from nothing.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S3": {
      "verdict": "PASS",
      "quote": "only spaces; `start_date` or `end_date` that is absent or not a real date written `YYYY-MM-DD`; `stock_statements`",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S4": {
      "verdict": "PASS",
      "quote": "Chosen option: \"RS256 with a private and a public key file\", because it departs from the rule only in who issues.",
      "source": "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
      "severity": "none",
      "covers": [
        "SDC-01",
        "SDC-02",
        "SDC-03",
        "SDC-04",
        "SDC-05",
        "SDC-06",
        "SDC-07",
        "SDC-08",
        "SDC-09"
      ]
    },
    "S5": {
      "verdict": "FAIL",
      "quote": "- Then: No reply and no log line, including tracebacks, holds any submitted value, the recorded offer, the username, the password, its hash, a token or a key.",
      "source": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "severity": "should-fix"
    },
    "S6": {
      "verdict": "PASS",
      "quote": "- Lifetime: until real shops are to be used (PRD data flows). The product does not remove rows. No row is updated.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S7": {
      "verdict": "PASS",
      "quote": "refusals and the password hash script. TSK-W1-03 adds sign-in, the token and its check. It proves who may call",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S8": {
      "verdict": "FAIL",
      "quote": "ACT-05, ACT-06, ACT-07, ACT-08 and ACT-12 pass, the no-reply cases over a real Uvicorn server",
      "source": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "severity": "should-fix"
    },
    "S9": {
      "verdict": "FAIL",
      "quote": "tech lead. Those answers are provisional until the owner confirms them.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "should-fix"
    },
    "S10": {
      "verdict": "PASS",
      "quote": "Accepted limit: a service that refuses to start cannot show the cannot-record message.",
      "source": "docs/spec/INIT-MK47APP-002/decisions.md",
      "severity": "none"
    }
  },
  "recommend": {
    "action": "pass",
    "reasons": [
      {
        "id": "1",
        "text": "TCS-065 (test-cases.md line 418) says no reply holds a token, and its steps include a sign-in that succeeds. Contract CTR-01 (recording an offer) requires `token` in that reply, so the case fails a correct service. ACT-10 (spec.md line 268) says the same. The token in the 200 sign-in reply has to be the stated exception.",
        "rows": [
          "S5"
        ]
      },
      {
        "id": "2",
        "text": "The contract sends `part` only with MISSING_PART, UNKNOWN_SHOP, END_BEFORE_START and END_DATE_PAST, and never as null. No case checks that `part` is absent with AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST or UNAUTHORIZED (for example TCS-023, TCS-010, TCS-056), so a reply with `part: null` passes every case.",
        "rows": [
          "S5"
        ]
      },
      {
        "id": "3",
        "text": "The spec still says the owner has not answered, but decisions.md records the owner's answer to all seven questions and the ADR is `accepted`. Out of date in spec.md: lines 23-24 (answers provisional), 195-196 (late keep left open), 229-231 (store away left for the owner), 251-253 (MSG-07 reading) and callouts 300-303 (one says the ADR stays proposed). Out of date in manifest.yaml: the status notes of ASM-25 and ASM-26 (lines 884, 899). The gate prints these callouts to the signer. decisions.md is dropped at the spec gate, so the out-of-date words are what would stay in the merged papers.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "4",
        "text": "The spec's review record (spec.md line 407) says the owner's date comment is 'not yet applied to the spec or the test cases'. The test cases now apply it (TCS-012, TCS-072, TCS-073), and BEH-02 (line 44) already refuses any date not written YYYY-MM-DD. The record should say so.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "5",
        "text": "BEH-04 (spec.md lines 50-52) still does not say that END_BEFORE_START and END_DATE_PAST carry `part: end_date`. The contract does and the cases now expect it. Carried from the last review.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "6",
        "text": "BEH-05 (spec.md line 55) says an unclear commit is the one case with no reply. SDC-07 (lines 222-226), ACT-06 and TCS-040 also send no reply when the handler fails or is cancelled after a successful commit. Carried from the last review.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "7",
        "text": "ASM-29 is `carried` to the plan (manifest.yaml line 943), but the spec's manifest has no callout for it, so the gate does not show it. TSK-W1-01 implements REQ-01 in the work manifest, but the trace (spec.md line 395) leaves it out. ACT-13 does not name the database URL (TCS-074) and ACT-06 does not name the encoding check (TCS-043). Carried from the last review.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "8",
        "text": "Task contexts still leave out what the task needs (manifest.yaml). TSK-W2-02 and TSK-W1-03 do not list the contract files. TSK-W2-02 lacks `src/configs/settings.py` and `src/utils/clock.py`, though it checks the shop name and today's date (lines 594-603). TSK-W2-03 lacks the spec's interfaces section, the clock and `src/infra_services/postgres_service.py` (lines 669-682). Carried from the last review.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "9",
        "text": "TSK-W2-01 adds a required database URL and an encoding check at start, but does not list the wave 1 tests that start the service (`tests/unit/test_settings.py`, `tests/unit/test_auth.py`), which TCS-079 and TCS-080 need to keep passing. TSK-W2-03 must pass ACT-08 without REQ-08 in `implements` or the sign-in tests in its files (line 689). Carried from the last review; the cases tied to the wrong task are fixed.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "10",
        "text": "Three things a builder would have to invent. There is no time limit for looking up a kept offer (behaviour step 3): BEH-05 (spec.md line 54) limits only a new attempt. SDC-07 does not say how long a commit that gives no answer is waited for before it counts as unclear. SDC-01 does not name `cryptography`, which PyJWT needs for RS256. Carried from the last review.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "11",
        "text": "S1 and S7 pass, no failing row is critical and S10 passes, so the rows derive pass. The three failing rows are for the builder, or for a revision if the owner wants one.",
        "rows": [
          "S1",
          "S7",
          "S10"
        ]
      }
    ]
  },
  "judge": {
    "mode": "sub-agent",
    "brief": "Run /review-spec INIT-MK47APP-002 in the repo at /home/manojkumar/projects/mk47app/mk47app-api. Read only the files your read scope allows; you have no other context.",
    "at": "/home/manojkumar/projects/mk47app/mk47app-api"
  },
  "round": 1,
  "history": [],
  "carried": [
    {
      "row": "S5",
      "status": "resolved",
      "quote": "- Then: 422 with one problem, END_BEFORE_START with part end_date; no row."
    },
    {
      "row": "S8",
      "status": "still-open"
    },
    {
      "row": "S9",
      "status": "still-open"
    }
  ],
  "escalation": null,
  "handoff": {
    "stage": "review-spec",
    "outcome": "pass",
    "forge": {
      "title": "spec: INIT-MK47APP-002",
      "body-from": "docs/spec/INIT-MK47APP-002/spec.md",
      "comment-from": "docs/spec/INIT-MK47APP-002/review.md",
      "includable": [
        "docs/spec/INIT-MK47APP-002/",
        "docs/specification/adr/adr-0001-service-issues-sign-in-token.md"
      ]
    }
  }
}
```
