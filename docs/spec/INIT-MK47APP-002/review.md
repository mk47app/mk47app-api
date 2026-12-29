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

# Spec review: INIT-MK47APP-002, mk47app-api, round 2

## summary

The package passes. It does what the PRD and contract CTR-01 (recording an offer) ask, and no finding is critical. Most findings of round 1 are fixed, including the out-of-date words about the owner's answers. The owner's comment, to refuse dates not in the contract's format and test it, is met by BEH-02 (a part is missing) and by TCS-012, TCS-072 and TCS-073. Three rows still fail as should-fix, with five findings. The main one is that two waits a builder needs are not decided. Reviewed at commit 300bec0.

## rows

| Row | Verdict | Severity | Why |
|---|---|---|---|
| S1 | PASS | none | Checked REQ by REQ against the PRD. The 10-second screen bound (REQ-04) and dropping a confirmation (REQ-07) are mk47app-console's by the signed solution. |
| S2 | PASS | none | Agrees with the grounding: no product code, and GRI-01 to GRI-06 are each resolved. No REQ is widened. |
| S3 | PASS | none | Operations, order of answers, request rules, errors and version agree with the contract, including the date format. The sign-in 500 is stated as not listed by the contract. |
| S4 | PASS | none | All nine decisions scored. The ADR's two options both satisfy the PRD and CTR-01 and differ at run time. No spec-only decision passes the ADR test. None is deferred. |
| S5 | FAIL | should-fix | Finding 1. Both test case findings of the last review are fixed. |
| S6 | PASS | none | Same data, holder and lifetime as the PRD's data flows. Refused and failed attempts are not kept. |
| S7 | PASS | none | Wave 1 is provable without the store; wave 2 by `make test`, which needs a person's PostgreSQL 16. TSK-W2-04's live check is a person's and names no command, but `make test` already exercises every REQ of the wave. |
| S8 | FAIL | should-fix | Findings 2 and 3. |
| S9 | FAIL | should-fix | Findings 4 and 5. The five agreement findings of the last review are fixed. |
| S10 | PASS | none | The readings that touch what the operator sees have the owner's recorded answer (decisions.md Q2, Q4, Q5, Q6 and Q7). |

The verbatim quote for each row is in the manifest.

## recommendation

**pass**, to the spec pull request.

Findings, all should-fix:

1. (S5) SDC-03 (spec.md line 172) says the comparison with a kept offer also handles U+0000 and unpaired surrogates. No case sends such a character under an `attempt_id` that is already kept: TCS-041 uses a new attempt, TCS-042 a refused one, and TCS-049 changes parts without one. A service that answers 503, or fails, instead of the contract's 422 `INVALID_REQUEST` passes every case. Add that case.
2. (S8) Two waits are still not decided, and a builder would have to invent them: how long looking up a kept offer may take (behaviour step 3), and how long a commit that gives no answer is waited for before it counts as unclear (SDC-07). Neither breaks a contract promise: nothing false is sent and mk47app-console reports failure at 10 seconds. The spec now says openly that both are open (spec.md line 315). They need the tech lead's answer before TSK-W2-03 (keep_by, once per attempt and the unclear commit) is built. Carried from the last review.
3. (S8) Some task contexts are still short (manifest.yaml). TSK-W2-01 (offer table and trigger) must pass the database URL case of ACT-13, but its spec sections are only data and decisions, not acceptance-tests. TSK-W2-02 (record route) and TSK-W2-03 write store tests, but neither lists `tests/_helpers/database.py`, which TSK-W2-01 creates for them. TSK-W2-03 also does not list `src/models/offer_models.py` or `src/database/postgres/schema/offer_schema.py`, which hold the parts it compares and the trigger's limit and error code. The gaps named in the last review are fixed.
4. (S9) The new wording of BEH-05 (spec.md lines 56-58) says no reply is sent if the service stops once a commit may have kept the offer. SDC-07 (lines 225-227) says that after a successful commit only 200 may leave. So it is unclear whether a 200 may still go out when the commit has succeeded and the service is then told to stop. Either is safe under the contract, since no reply says nothing about keeping. The spec should pick one; test-cases.md line 583 lists it as an open question.
5. (S9) The spec does not say that `part` is absent on AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST and UNAUTHORIZED. The contract does, and TCS-049, TCS-083 and TCS-084 now test it, on the last review's word (test-cases.md line 655). I checked the contract: the cases are right. One sentence in the interfaces section would make the papers agree.

For the owner or tech lead; none was decided here:

- The two waits in finding 2, and whether a 200 may be sent during a stop (finding 4).
- ASM-27 (shop settings and operator username do not change while offers are kept) and ASM-28 (no clock reset between the readings and the commit) were accepted only by someone acting for the tech lead. The spec now shows both as callouts, so signing the spec gate accepts them.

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
    "constitution/architecture.mdc",
    "constitution/python-tooling.mdc",
    "constitution/repository-pattern.mdc",
    "constitution/testing-verify-flows.mdc",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/judge-context.md",
    "prayog-skills/references/escalation.md",
    "prayog-skills/references/assumptions.md"
  ],
  "sources": [
    {
      "artifact": "spec",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/spec.md",
      "commit": "300bec0310f4f396910c6e638303dffc55a812e2",
      "status": "unsigned"
    },
    {
      "artifact": "test-cases",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/test-cases.md",
      "commit": "300bec0310f4f396910c6e638303dffc55a812e2",
      "status": "unsigned"
    },
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "300bec0310f4f396910c6e638303dffc55a812e2",
      "status": "unsigned"
    },
    {
      "artifact": "grounding-report",
      "repo": "mk47app/mk47app-api",
      "path": "docs/grounding/INIT-MK47APP-002/report.md",
      "commit": "300bec0310f4f396910c6e638303dffc55a812e2",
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
      "source": "spec",
      "what": "the run-time checks behind ASM-22, ASM-23, ASM-24 and ASM-30 have no script in the repo and were not repeated here",
      "effect": "they rest on the author's report until TCS-036, TCS-040, TCS-044 and TCS-058 run in the build"
    },
    {
      "source": "judge",
      "what": "the bot team's rules file, the user's global instructions and memory index, and the owner's message to the launching session were in this run's context, outside the read scope; the constitution files listed in read were only searched",
      "effect": "no row rests on them; the owner's answers are taken from decisions.md and the spec"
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
      "quote": "is never dropped or replaced. The comparison with a kept offer also handles these characters. No ADR.",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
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
      "quote": "ACT-13 passes, except its database URL case, which TSK-W2-01 adds",
      "source": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "severity": "none"
    },
    "S8": {
      "verdict": "FAIL",
      "quote": "two things a builder needs are not decided: a time limit for looking up a kept offer (behaviour step 3), and how long a commit that gives no answer is waited for before it counts as unclear (SDC-07)",
      "source": "docs/spec/INIT-MK47APP-002/spec.md",
      "severity": "should-fix"
    },
    "S9": {
      "verdict": "FAIL",
      "quote": "commit may have kept the offer, none is sent if the caller is gone, the service stops or the handler fails or is",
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
        "text": "SDC-03 (spec.md line 172) says the comparison with a kept offer also handles U+0000 and unpaired surrogates. No case sends such a character under an `attempt_id` that is already kept: TCS-041 uses a new attempt, TCS-042 a refused one, and TCS-049 changes parts without one. A service that answers 503, or fails, instead of the contract's 422 `INVALID_REQUEST` passes every case. Add that case.",
        "rows": [
          "S5"
        ]
      },
      {
        "id": "2",
        "text": "Two waits are still not decided, and a builder would have to invent them: how long looking up a kept offer may take (behaviour step 3), and how long a commit that gives no answer is waited for before it counts as unclear (SDC-07). Neither breaks a contract promise: nothing false is sent and mk47app-console reports failure at 10 seconds. The spec now says openly that both are open (spec.md line 315). They need the tech lead's answer before TSK-W2-03 (keep_by, once per attempt and the unclear commit) is built. Carried from the last review.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "3",
        "text": "Some task contexts are still short (manifest.yaml). TSK-W2-01 (offer table and trigger) must pass the database URL case of ACT-13, but its spec sections are only data and decisions, not acceptance-tests. TSK-W2-02 (record route) and TSK-W2-03 write store tests, but neither lists `tests/_helpers/database.py`, which TSK-W2-01 creates for them. TSK-W2-03 also does not list `src/models/offer_models.py` or `src/database/postgres/schema/offer_schema.py`, which hold the parts it compares and the trigger's limit and error code. The gaps named in the last review are fixed.",
        "rows": [
          "S8"
        ]
      },
      {
        "id": "4",
        "text": "The new wording of BEH-05 (spec.md lines 56-58) says no reply is sent if the service stops once a commit may have kept the offer. SDC-07 (lines 225-227) says that after a successful commit only 200 may leave. So it is unclear whether a 200 may still go out when the commit has succeeded and the service is then told to stop. Either is safe under the contract, since no reply says nothing about keeping. The spec should pick one; test-cases.md line 583 lists it as an open question.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "5",
        "text": "The spec does not say that `part` is absent on AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST and UNAUTHORIZED. The contract does, and TCS-049, TCS-083 and TCS-084 now test it, on the last review's word (test-cases.md line 655). I checked the contract: the cases are right. One sentence in the interfaces section would make the papers agree.",
        "rows": [
          "S9"
        ]
      },
      {
        "id": "6",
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
  "round": 2,
  "history": [
    {
      "round": 1,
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
      "quote": "with one exception: the 200 sign-in reply carries the token in its token field."
    },
    {
      "row": "S8",
      "status": "still-open"
    },
    {
      "row": "S9",
      "status": "resolved",
      "quote": "owner has since confirmed those answers. The limits the owner accepted are stated where they apply."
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
