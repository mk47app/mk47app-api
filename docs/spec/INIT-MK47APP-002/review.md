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

The package passes. It does what the PRD and contract CTR-01 (recording an offer) ask, and no finding is critical. Three rows fail as should-fix: the test cases (S5), what each task is given (S8) and agreement between the papers (S9). Seven points are for the owner. Reviewed at commit 27f3a65.

## rows

| Row | Verdict | Severity | Why |
|---|---|---|---|
| S1 | PASS | none | Checked REQ by REQ against the PRD. The 10-second screen bound (REQ-04) and dropping a confirmation (REQ-07) are mk47app-console's by the signed solution. |
| S2 | PASS | none | Agrees with the grounding's as-built and gaps; GRI-01 to GRI-06 are each resolved. No REQ is widened. |
| S3 | PASS | none | Operations, order of answers, request rules, errors and version agree with the contract. The sign-in 500 is stated as not listed by the contract. |
| S4 | PASS | none | The ADR's two options both satisfy the PRD and CTR-01 and differ at run time in what key can make a token. No spec-only decision passes the ADR test. None is deferred. |
| S5 | FAIL | should-fix | Findings 1 and 2. |
| S6 | PASS | none | Same data, holder and lifetime as the PRD's data flows. Refused and failed attempts are not kept. |
| S7 | PASS | none | Wave 1 is provable without the store; wave 2 by `make test`, which needs a person's PostgreSQL 16. TSK-W2-04's live check is a person's and names no command, but `make test` already exercises every REQ of the wave. |
| S8 | FAIL | should-fix | Findings 3, 4 and 5. |
| S9 | FAIL | should-fix | Findings 6, 7 and 8. |
| S10 | PASS | none | The readings that touch what the operator sees are put to the owner, not decided as product rules. See the owner points. |

The verbatim quote for each row is in the manifest.

## recommendation

**pass**, to the spec pull request.

Findings, all should-fix:

1. (S5) The contract sends `part: end_date` with END_BEFORE_START and END_DATE_PAST. Neither BEH-04 (spec.md lines 50-52) nor TCS-017, TCS-020, TCS-021, TCS-022 and TCS-025 (test-cases.md lines 130, 148, 154, 160, 178) says so, so a reply without `part`, or with another one, passes every case. TCS callout line 554 says reply fields were not checked against the contract.
2. (S5) TCS-007 (test-cases.md line 69) has no compact or week date, such as 20270310 or 2027-W10-3. A common Python date parser accepts both, and the contract accepts only YYYY-MM-DD.
3. (S8) Task contexts leave out what the task needs (manifest.yaml). TSK-W2-02 and TSK-W1-03 do not list the contract files, and TSK-W2-02 lacks `src/configs/settings.py` and `src/utils/clock.py`, though it checks the shop name and today's date (lines 594-603). TSK-W2-03 lacks the spec's interfaces section, the clock and `src/infra_services/postgres_service.py`, though it must pass ACT-05 and ACT-08 and open a new connection (lines 664-683).
4. (S8) Cases and tests are tied to tasks that cannot run them. TCS-002, TCS-044, TCS-045, TCS-046 and TCS-062 cover TSK-W2-01 but send an attempt, and the route comes in TSK-W2-02. TCS-066 covers TSK-W1-02 with the database URL, which TSK-W2-01 adds; that task does not list the wave 1 unit tests its new required setting may break. TSK-W2-03 must pass ACT-08 without REQ-08 in `implements` or the sign-in tests in its files.
5. (S8) The time allowed for looking up a kept offer (behaviour step 3) is not stated. BEH-05 (spec.md line 54) limits only the store work of a new attempt to the time left to `keep_by`; a repeat may arrive after it, so a builder has to invent the limit. SDC-07 also does not say how long a commit that gives no answer is waited for before it counts as unclear. SDC-01 does not name `cryptography`, which PyJWT needs for RS256.
6. (S9) BEH-05 (spec.md line 55) says an unsettled commit is the one case with no reply. SDC-07 (lines 222-226), ACT-06 and TCS-040 also send no reply after a successful commit when the handler fails or is cancelled.
7. (S9) ASM-29 is `carried` to the plan (manifest.yaml line 943), but the spec's manifest has no callout for it, which the assumptions reference asks for. The gate would not show it.
8. (S9) The work manifest has TSK-W1-01 implement REQ-01 (lines 27-29); the spec's trace of REQ-01 (spec.md line 395) lists only TSK-W2-01 and TSK-W2-02. ACT-13's text also leaves out the database URL that TCS-066 tests, and ACT-06's leaves out the encoding check of TCS-043.

For the owner to accept or reject; none was decided here:

- All seven spec questions, including the ADR, were answered by someone acting for the tech lead. The ADR stays proposed.
- SDC-05: a stall after the trigger and before the commit completes can keep an offer slightly after `keep_by`, against the contract's words.
- SDC-07: with the store away for more than 10 seconds, the console reports failure though the offer may be kept. The owner's acceptance of the lost-reply miss names a lost reply only.
- SDC-09: with only one operator value, or an unreadable hash, the service does not start, so an attempt does not get MSG-07 (this person cannot record an offer).
- BEH-02: a part holding only a tab or a line break is recorded as stated. It follows the contract's words 'only spaces'; REQ-02 speaks of empty conditions.
- SDC-03: a complete offer with U+0000 or an unpaired surrogate is never recorded (ASM-26).
- ASM-25 to ASM-28 were accepted by someone acting, not by the owner.

## manifest

```json
{
  "spec": "docs/spec/INIT-MK47APP-002/spec.md",
  "read": [
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/spec/INIT-MK47APP-002/questions.md",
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
    "constitution/dependency-injection.mdc",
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
      "commit": "27f3a655ad79ed1dfb4669c3cea96e1e27f6c5b8",
      "status": "unsigned"
    },
    {
      "artifact": "test-cases",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "commit": "27f3a655ad79ed1dfb4669c3cea96e1e27f6c5b8",
      "status": "unsigned"
    },
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "27f3a655ad79ed1dfb4669c3cea96e1e27f6c5b8",
      "status": "unsigned"
    },
    {
      "artifact": "grounding-report",
      "repo": "mk47app/mk47app-api",
      "path": "docs/grounding/INIT-MK47APP-002/report.md",
      "commit": "27f3a655ad79ed1dfb4669c3cea96e1e27f6c5b8",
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
      "what": "the bot team's rules file, the user's global instructions and memory index were in this run's context, outside the read scope; this run also opened the write-spec ADR reference and the prayog workflow file",
      "effect": "no row rests on them, except that the ADR test in S4 is also stated in this skill's own checks"
    },
    {
      "source": "spec",
      "what": "the run-time checks behind ASM-22, ASM-23, ASM-24 and ASM-30 have no script in the repo and were not repeated here",
      "effect": "they rest on the author's report until TCS-036, TCS-040, TCS-044 and TCS-058 run in the build"
    }
  ],
  "rows": {
    "S1": {
      "verdict": "PASS",
      "quote": "dates is written as one row and answered 200 recorded. Parts are kept exactly as sent: no trimming, case",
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
      "quote": "The signed contract `contracts/INIT-MK47APP-002-CTR-01/v1/contract.md` and its `openapi.yaml` govern. Nothing here",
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
      "quote": "- Then: 422 with END_BEFORE_START only; no row.",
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
      "quote": "runs out the answer is 503. The one case with no reply is an unclear commit that cannot yet be settled (BEH-06).",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "should-fix"
    },
    "S10": {
      "verdict": "PASS",
      "quote": "sends no MSG-07. The owner should confirm this reading.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    }
  },
  "recommend": {
    "action": "pass",
    "reasons": [
      {
        "id": "1",
        "text": "The contract sends `part: end_date` with END_BEFORE_START and END_DATE_PAST. Neither BEH-04 (spec.md lines 50-52) nor TCS-017, TCS-020, TCS-021, TCS-022 and TCS-025 (test-cases.md lines 130, 148, 154, 160, 178) says so, so a reply without `part`, or with another one, passes every case. TCS callout line 554 says reply fields were not checked against the contract.",
        "rows": [
          "S5"
        ]
      },
      {
        "id": "2",
        "text": "TCS-007 (test-cases.md line 69) has no compact or week date, such as 20270310 or 2027-W10-3. A common Python date parser accepts both, and the contract accepts only YYYY-MM-DD.",
        "rows": [
          "S5"
        ]
      },
      {
        "id": "3",
        "text": "Task contexts leave out what the task needs (manifest.yaml). TSK-W2-02 and TSK-W1-03 do not list the contract files, and TSK-W2-02 lacks `src/configs/settings.py` and `src/utils/clock.py`, though it checks the shop name and today's date (lines 594-603). TSK-W2-03 lacks the spec's interfaces section, the clock and `src/infra_services/postgres_service.py`, though it must pass ACT-05 and ACT-08 and open a new connection (lines 664-683).",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "4",
        "text": "Cases and tests are tied to tasks that cannot run them. TCS-002, TCS-044, TCS-045, TCS-046 and TCS-062 cover TSK-W2-01 but send an attempt, and the route comes in TSK-W2-02. TCS-066 covers TSK-W1-02 with the database URL, which TSK-W2-01 adds; that task does not list the wave 1 unit tests its new required setting may break. TSK-W2-03 must pass ACT-08 without REQ-08 in `implements` or the sign-in tests in its files.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "5",
        "text": "The time allowed for looking up a kept offer (behaviour step 3) is not stated. BEH-05 (spec.md line 54) limits only the store work of a new attempt to the time left to `keep_by`; a repeat may arrive after it, so a builder has to invent the limit. SDC-07 also does not say how long a commit that gives no answer is waited for before it counts as unclear. SDC-01 does not name `cryptography`, which PyJWT needs for RS256.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "6",
        "text": "BEH-05 (spec.md line 55) says an unsettled commit is the one case with no reply. SDC-07 (lines 222-226), ACT-06 and TCS-040 also send no reply after a successful commit when the handler fails or is cancelled.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "7",
        "text": "ASM-29 is `carried` to the plan (manifest.yaml line 943), but the spec's manifest has no callout for it, which the assumptions reference asks for. The gate would not show it.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "8",
        "text": "The work manifest has TSK-W1-01 implement REQ-01 (lines 27-29); the spec's trace of REQ-01 (spec.md line 395) lists only TSK-W2-01 and TSK-W2-02. ACT-13's text also leaves out the database URL that TCS-066 tests, and ACT-06's leaves out the encoding check of TCS-043.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "9",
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
  "carried": [],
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
