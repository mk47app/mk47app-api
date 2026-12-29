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

# Spec review: INIT-MK47APP-002, mk47app-api, round 3

## summary

The package passes. It does what the PRD and contract CTR-01 (recording an offer) ask, and no finding is critical. All five findings of round 2 are fixed: the two waits and the reply during a stop now have the owner's answers, and TCS-085 to TCS-093 test them. Two rows still fail as should-fix, with four new findings. The main one is that the time limit for each asking of the store after an unclear commit is not decided. Reviewed at commit 8d16c85.

## rows

| Row | Verdict | Severity | Why |
|---|---|---|---|
| S1 | PASS | none | Checked REQ by REQ against the PRD. The 10-second screen bound (REQ-04) and dropping a confirmation (REQ-07) are mk47app-console's by the signed solution. |
| S2 | PASS | none | Agrees with the grounding: no product code, and GRI-01 to GRI-06 are each resolved. No REQ is widened. |
| S3 | PASS | none | Operations, order of answers, request rules, errors and version agree with the contract, now also on when `part` is absent. A 503 after a lookup that runs out of time fits the contract's 503. The sign-in 500 is stated as not listed by the contract. |
| S4 | PASS | none | All nine decisions scored. The ADR's two options both satisfy the PRD and CTR-01 and differ at run time. The additions to SDC-07 are easy to change and need no ADR. None is deferred. |
| S5 | PASS | none | TCS-085 closes the last review's finding. TCS-086 to TCS-093 would fail if either 5-second wait or the 200 during a stop were missing. |
| S6 | PASS | none | Same data, holder and lifetime as the PRD's data flows. Refused and failed attempts are not kept. |
| S7 | PASS | none | Wave 1 is provable without the store; wave 2 by `make test`, which needs a person's PostgreSQL 16. TSK-W2-04's live check is a person's and names no command, but `make test` already exercises every REQ of the wave. |
| S8 | FAIL | should-fix | Findings 1 and 2. Everything the last review named here is fixed. |
| S9 | FAIL | should-fix | Findings 3 and 4. Both agreement findings of the last review are fixed. |
| S10 | PASS | none | The readings that touch what the operator sees have the owner's recorded answer (decisions.md Q2, Q4, Q5, Q6 and Q7; questions.md Q8 to Q11). |

The verbatim quote for each row is in the manifest.

## recommendation

**pass**, to the spec pull request.

Findings, all should-fix:

1. (S8) One wait in the unclear commit is still not decided (SDC-07, spec.md lines 231-232): how long one asking of the store may take before it counts as timed out and is tried again. The spec says "A timeout or any other error settles nothing" and that asking repeats 1 second apart, but gives no figure for the timeout. Without one, an asking on a connection that stays open and silent never ends, so the offer is never settled even after the store is back. The spec also does not say whether a stop that comes in the first 5 seconds of a commit still waiting for its answer drops the connection at once or waits for that answer; no case tests it. Neither can cause a false reply. The tech lead should settle both before TSK-W2-03 (keep_by, once per attempt and the unclear commit) is built.
2. (S8) TSK-W2-04 (live verify script and documents) does not list the contract files in its context (manifest.yaml lines 773-791). Its script has to sign in and send a complete offer, and the field names and formats are only in contract.md and openapi.yaml; its spec sections (interfaces, acceptance-tests, waves) do not list them all. Add both paths, as TSK-W1-03 and TSK-W2-02 have.
3. (S9) A callout in the spec is out of date (spec.md line 330). It says test-cases.md does not yet test the two waits, the 200 during a stop or a kept attempt_id sent with U+0000 or an unpaired surrogate. TCS-085 to TCS-093 now test all of these. The callout stays in the paper the spec gate signs, so the decider would read something untrue. Remove or reword it.
4. (S9) test-cases.md gives TCS-082 (no submitted value in replies or logs on the repeat and unclear-commit paths) to TSK-W2-03, under ACT-10. The work-manifest's exit criteria for TSK-W2-03 (manifest.yaml line 726) name ACT-05, ACT-06, ACT-07, ACT-08 and ACT-12, not ACT-10, and only TSK-W2-02 must pass ACT-10, before those paths exist. Add ACT-10 to the exit criteria of TSK-W2-03.

For the owner or tech lead, not decided here: the time limit of one asking, and what a stop does while a commit is still waiting for its first answer (finding 1).

## manifest

```json
{
  "spec": "docs/spec/INIT-MK47APP-002/spec.md",
  "read": [
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/spec/INIT-MK47APP-002/decisions.md",
    "docs/spec/INIT-MK47APP-002/questions.md",
    "docs/spec/INIT-MK47APP-002/review.md",
    "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
    "docs/grounding/INIT-MK47APP-002/report.md",
    "docs/grounding/INIT-MK47APP-002/solution.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    ".harness/profile.yaml",
    ".github/workflows/prayog.yml",
    "constitution/testing-verify-flows.mdc",
    "prayog-skills/delivery-contract.yaml",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/judge-context.md",
    "prayog-skills/references/escalation.md",
    "prayog-skills/references/assumptions.md"
  ],
  "sources": [
    {
      "artifact": "spec",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/spec.md",
      "commit": "8d16c85055194ac7848b14247dea545e7bedb37f",
      "status": "unsigned"
    },
    {
      "artifact": "test-cases",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "commit": "8d16c85055194ac7848b14247dea545e7bedb37f",
      "status": "unsigned"
    },
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "8d16c85055194ac7848b14247dea545e7bedb37f",
      "status": "unsigned"
    },
    {
      "artifact": "grounding-report",
      "repo": "mk47app/mk47app-api",
      "path": "docs/grounding/INIT-MK47APP-002/report.md",
      "commit": "8d16c85055194ac7848b14247dea545e7bedb37f",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "spec",
      "what": "on this lane's branch, not the integration branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "test-cases",
      "what": "on this lane's branch, not the integration branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "work-manifest",
      "what": "on this lane's branch, not the integration branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "grounding-report",
      "what": "on this lane's branch, not the integration branch",
      "effect": "signed at the spec gate"
    },
    {
      "source": "spec",
      "what": "the run-time checks behind ASM-22, ASM-23, ASM-24 and ASM-30 have no script in the repo and were not repeated here",
      "effect": "they rest on the author's report until TCS-036, TCS-040, TCS-044 and TCS-058 run in the build"
    },
    {
      "source": "spec",
      "what": "the owner's answers Q8 to Q11 are in questions.md and the spec, not in decisions.md, which holds only Q1 to Q7",
      "effect": "the owner saw a short table with one suggested answer each, not the other options, as the spec's callout says"
    },
    {
      "source": "judge",
      "what": "the bot team's rules file, the user's global instructions and memory index, and the owner's messages to the launching session were in this run's context, outside the read scope; the other constitution files were only searched for timeouts",
      "effect": "no row rests on them; the owner's answers are taken from questions.md, decisions.md and the spec"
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
      "quote": "only for `MISSING_PART`, `UNKNOWN_SHOP`, `END_BEFORE_START` and `END_DATE_PAST`; on every other problem, among them",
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
      "verdict": "PASS",
      "quote": "Each is 422 refused with INVALID_REQUEST alone, never 200, 500 or 503, and not UNKNOWN_SHOP for the shop; the row is unchanged; no second row",
      "source": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "severity": "none"
    },
    "S6": {
      "verdict": "PASS",
      "quote": "- Lifetime: until real shops are to be used (PRD data flows). The product does not remove rows. No row is updated.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "none"
    },
    "S7": {
      "verdict": "PASS",
      "quote": "ACT-13 passes, except its database URL case, which TSK-W2-01 adds",
      "source": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "severity": "none"
    },
    "S8": {
      "verdict": "FAIL",
      "quote": "A timeout or any other error settles nothing.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "should-fix"
    },
    "S9": {
      "verdict": "FAIL",
      "quote": "test-cases.md is not changed by this step and does not yet test the two waits",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "should-fix"
    },
    "S10": {
      "verdict": "PASS",
      "quote": "Accepted limit: a part containing only tabs or line breaks counts as filled in.",
      "source": "docs/spec/INIT-MK47APP-002/decisions.md",
      "severity": "none"
    }
  },
  "recommend": {
    "action": "pass",
    "reasons": [
      {
        "id": "1",
        "text": "One wait in the unclear commit is still not decided (SDC-07, spec.md lines 231-232): how long one asking of the store may take before it counts as timed out and is tried again. The spec says \"A timeout or any other error settles nothing\" and that asking repeats 1 second apart, but gives no figure for the timeout. Without one, an asking on a connection that stays open and silent never ends, so the offer is never settled even after the store is back. The spec also does not say whether a stop that comes in the first 5 seconds of a commit still waiting for its answer drops the connection at once or waits for that answer; no case tests it. Neither can cause a false reply. The tech lead should settle both before TSK-W2-03 (keep_by, once per attempt and the unclear commit) is built.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "2",
        "text": "TSK-W2-04 (live verify script and documents) does not list the contract files in its context (manifest.yaml lines 773-791). Its script has to sign in and send a complete offer, and the field names and formats are only in contract.md and openapi.yaml; its spec sections (interfaces, acceptance-tests, waves) do not list them all. Add both paths, as TSK-W1-03 and TSK-W2-02 have.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "3",
        "text": "A callout in the spec is out of date (spec.md line 330). It says test-cases.md does not yet test the two waits, the 200 during a stop or a kept attempt_id sent with U+0000 or an unpaired surrogate. TCS-085 to TCS-093 now test all of these. The callout stays in the paper the spec gate signs, so the decider would read something untrue. Remove or reword it.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "4",
        "text": "test-cases.md gives TCS-082 (no submitted value in replies or logs on the repeat and unclear-commit paths) to TSK-W2-03, under ACT-10. The work-manifest's exit criteria for TSK-W2-03 (manifest.yaml line 726) name ACT-05, ACT-06, ACT-07, ACT-08 and ACT-12, not ACT-10, and only TSK-W2-02 must pass ACT-10, before those paths exist. Add ACT-10 to the exit criteria of TSK-W2-03.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "5",
        "text": "S1, S7 and S10 pass and no failing row is critical, so the rows derive pass. The two failing rows are for the builder, or for a revision if the owner wants one.",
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
  "round": 3,
  "history": [
    {
      "round": 1,
      "action": "pass",
      "failed": [
        "S5",
        "S8",
        "S9"
      ]
    },
    {
      "round": 2,
      "action": "pass",
      "failed": [
        "S5",
        "S8",
        "S9"
      ]
    }
  ],
  "carried": [
    {
      "row": "S5",
      "status": "resolved",
      "quote": "The same attempt_id is sent with U+0000, and then with an unpaired surrogate, in each of shop, items, price_or_discount and conditions"
    },
    {
      "row": "S8",
      "status": "resolved",
      "quote": "until `keep_by`, or 5 seconds if `keep_by` has passed. Then the answer is 503 with empty `problems`; nothing from"
    },
    {
      "row": "S9",
      "status": "resolved",
      "quote": "- An offer known to be kept (the commit succeeded, or the asking found it) is answered 200 also when the service has"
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
