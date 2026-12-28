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
model: claude-opus-5-6
on-behalf-of: kmanoj845
---

# Decisions — INIT-MK47APP-002

- status: resolved
- cycle: 1
- checked-at: 2026-12-28T15:50:58Z

## Q1 — How contract CTR-01 reports an outcome · round 1, 1 of 4

- question: How does mk47app-api tell mk47app-console the outcome of an attempt to record an offer (contract CTR-01): recorded, refused with each thing wrong, or failed?
- scenario: the operator asks to record an offer and mk47app-console has to pick the message to show. The signed solution names the three outcomes and says every reply carries mk47app-api's current time, but not the HTTP status or body that carries them.
- example: Contract CTR-01 answers an attempt with 200 (recorded), 422 (refused), 401 (token refused or expired) or 503 (failed), each with one JSON body holding `outcome`, `problems` and `server_time`.
- recommendation: A — it lets mk47app-console pick every message from one body while the status still tells the truth to logs and generic handling. B saves nothing to build and hides failures.
- rests-on: the outcomes are recorded, refused with each thing wrong, or failed, and every reply carries mk47app-api's time [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § contracts CTR-01]; neither repo has application code yet, so no existing format has to be kept [observed: origin/develop of mk47app-api at 5c5c842 and of mk47app-console at 36763b9]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The HTTP status gives the kind (200 recorded, including a repeat; 422 refused; 401 token refused or expired; 503 failed, including past the latest time), and every body is one JSON shape with `outcome`, `problems` (each a code, and a part where one applies) and `server_time` | Status and body agree; all things wrong come in one reply; the console reads one shape | mk47app-api has to replace the framework's default validation and error bodies |
| **B** | Every outcome for a signed-in operator is HTTP 200 with the same body, and only a refused or expired token is 401 | The console branches on one field only | Refusals and failures look successful in logs and to generic error handling |
| **C** | Refusals and failures use the standard problem-details body (RFC 9457, `application/problem+json`) with added members for the problems and the time, and success has its own body | A published error format | Two body shapes to specify and read; nothing in either repo's rules asks for it |

- raiser: tech-lead
- blocks: true
- kind: contract-scope
- answer: A. Contract CTR-01 answers an attempt with 200 (recorded, including a repeat of an attempt already kept), 422 (refused), 401 (token refused or expired) or 503 (failed, including past the latest time, with nothing kept). Each has one JSON body holding `outcome`, `problems` and `server_time`. `problems` lists every thing wrong, each with a code, and the part where one applies. The 401 body uses the code `UNAUTHORIZED`. (The owner confirmed all four in one message: "I confirm all four contract choices: the reply format, refusing broken requests including null values as invalid request, sign-in with a username and password, and stating the shop by name.")
- answered-by: owner
- round: 1
- applies-to: 1
- targets: I1
- from: contract-questions Q1
- provisional: Contract CTR-01 answers an attempt with 200 (recorded, including a repeat of an attempt already kept), 422 (refused), 401 (token refused or expired) or 503 (failed, including past the latest time, with nothing kept). Each has one JSON body holding `outcome`, `problems` and `server_time`. `problems` lists every thing wrong, each with a code, and the part where one applies. The 401 body uses the code `UNAUTHORIZED`.

## Q2 — What CTR-01 answers to a request that breaks its rules · round 1, 2 of 4

- question: What does mk47app-api answer, under contract CTR-01 (recording an offer), to an attempt that breaks the contract's own rules for what is sent?
- scenario: a signed-in attempt arrives with a body that is not JSON, with no usable `attempt_id` or `keep_by`, with a value of the wrong type or a stock statement outside the two, or with an `attempt_id` under which a different offer is already kept. The review of version 1 found no reply for any of these, and no paper gives one. The answer given for you is option B. One detail needs your eye: the answer says nothing about a null value. The contract refuses it with INVALID_REQUEST, as a value of the wrong type, while the example first shown with this question counted null as an absent part. Confirming keeps the contract as written.
- example: A signed-in attempt that breaks the contract's own rules for what is sent is answered 422, outcome `refused`, with exactly one problem, code `INVALID_REQUEST`, no `part`, and `server_time`. Nothing from that sending is recorded, and an offer already kept under the same `attempt_id` stays as it was. This covers a body that is not JSON, an `attempt_id` or `keep_by` that is absent or malformed, a value of the wrong type, a stock statement outside the two, and an `attempt_id` under which a different offer is already kept. mk47app-console shows message MSG-05 (not recorded, try again). Cases that already have an answer keep it: an absent, empty or only-spaces part, neither or both stock statements, and a start or end date that is not a real date stay `MISSING_PART`; an absent or false confirmation stays `AGREEMENT_NOT_CONFIRMED`; a refused or expired token stays 401; a valid attempt past `keep_by` stays 503. A null value is a value of the wrong type.
- recommendation: B — the console's developer can act on it, where A invites repeating a request that can never succeed. It costs one code, added before version 1 is signed, so it breaks nothing.
- rests-on: the earlier answer names 200, 422, 401 and 503 and gives no reply for a faulty request [observed: contract-questions Q1]; no console code exists yet that depends on the set of codes [observed: origin/develop of mk47app-console at 36763b9]; a changed part or a new confirmation makes a new attempt [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § decisions SLD-02]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | 503, `outcome` `failed`, `problems` empty; nothing from that sending is recorded | No new code; the console shows message MSG-05 (not recorded, try again) as for any failure | A fault in the request looks like a passing failure, so the same request may be repeated and fail again |
| **B** | 422, `outcome` `refused`, one problem with the new code `INVALID_REQUEST` and no part; nothing from that sending is recorded | The console and the logs can tell a faulty request from a passing failure | One code more than the consumer's fit answer listed; the console has to map it to message MSG-05 |
| **C** | A wrong type or unknown stock statement counts as that part not stated (422 with the existing codes); a bad body, `attempt_id`, `keep_by` or reused `attempt_id` is answered as in A | No new code, and a faulty part is named | Two rules to build and test; the operator may be told a part is missing when the fault is the console's |

- raiser: tech-lead
- blocks: true
- kind: contract-scope
- answer: B. A signed-in attempt that breaks the contract's own rules for what is sent is answered 422, outcome `refused`, with exactly one problem, code `INVALID_REQUEST`, no `part`, and `server_time`. Nothing from that sending is recorded, and an offer already kept under the same `attempt_id` stays as it was. This covers a body that is not JSON, an `attempt_id` or `keep_by` that is absent or malformed, a value of the wrong type, a stock statement outside the two, and an `attempt_id` under which a different offer is already kept. mk47app-console shows message MSG-05 (not recorded, try again). Cases that already have an answer keep it: an absent, empty or only-spaces part, neither or both stock statements, and a start or end date that is not a real date stay `MISSING_PART`; an absent or false confirmation stays `AGREEMENT_NOT_CONFIRMED`; a refused or expired token stays 401; a valid attempt past `keep_by` stays 503. (The owner confirmed all four in one message: "I confirm all four contract choices: the reply format, refusing broken requests including null values as invalid request, sign-in with a username and password, and stating the shop by name.")
- answered-by: owner
- round: 1
- applies-to: 1
- targets: I2
- from: contract-questions Q5
- provisional: A signed-in attempt that breaks the contract's own rules for what is sent is answered 422, outcome `refused`, with exactly one problem, code `INVALID_REQUEST`, no `part`, and `server_time`. Nothing from that sending is recorded, and an offer already kept under the same `attempt_id` stays as it was. This covers a body that is not JSON, an `attempt_id` or `keep_by` that is absent or malformed, a value of the wrong type, a stock statement outside the two, and an `attempt_id` under which a different offer is already kept. mk47app-console shows message MSG-05 (not recorded, try again). Cases that already have an answer keep it: an absent, empty or only-spaces part, neither or both stock statements, and a start or end date that is not a real date stay `MISSING_PART`; an absent or false confirmation stays `AGREEMENT_NOT_CONFIRMED`; a refused or expired token stays 401; a valid attempt past `keep_by` stays 503.

## Q3 — What the test operator signs in with · round 1, 3 of 4

- question: What does mk47app-console send mk47app-api to sign the test operator in under contract CTR-01 (recording an offer)?
- scenario: the test operator opens the console's sign-in screen. The signed solution says mk47app-api signs the operator in and issues a signed token, or refuses, but not what the operator types, so the sign-in operation has no request fields yet.
- example: The test operator signs in with a `username` and a `password` set up in advance; mk47app-api answers 200 with a signed token and `server_time`, or 401 with `UNAUTHORIZED` without saying which value was wrong.
- recommendation: A — it costs little more than a single code and keeps the sign-in request usable when there is more than one operator.
- rests-on: mk47app-api signs the operator in and issues a signed token [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § decisions]; one test operator is set up in advance and is the only one recognised [observed: mk47app-meta docs/prd/INIT-MK47APP-002.md § actors]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | A username and a password, both set up for the one test operator in advance; a wrong or missing one is answered 401 with `UNAUTHORIZED` and does not say which was wrong | A familiar sign-in screen; it still fits if more operators are added later | Two values to set up and keep; mk47app-api has to check a password |
| **B** | One secret access code set up in advance; a wrong or missing code is answered 401 with `UNAUTHORIZED` | One field and the least to build | It names no person, so adding a second operator later would need a new contract version |

- raiser: tech-lead
- blocks: true
- kind: contract-scope
- answer: A. The test operator signs in with a `username` and a `password`, both set up in advance for the one test operator. mk47app-api answers 200 with a signed token and `server_time`. If either value is wrong or missing, it answers 401 with `UNAUTHORIZED` and `server_time`, without saying which value was wrong. The username is a made-up test identity, never a real person's name. (The owner confirmed all four in one message: "I confirm all four contract choices: the reply format, refusing broken requests including null values as invalid request, sign-in with a username and password, and stating the shop by name.")
- answered-by: owner
- round: 1
- applies-to: 1
- targets: I1
- from: contract-questions Q2
- provisional: The test operator signs in with a `username` and a `password`, both set up in advance for the one test operator. mk47app-api answers 200 with a signed token and `server_time`. If either value is wrong or missing, it answers 401 with `UNAUTHORIZED` and `server_time`, without saying which value was wrong. The username is a made-up test identity, never a real person's name.

## Q4 — How the operator states the shop · round 1, 4 of 4

- question: What does mk47app-console send as the shop in an attempt under contract CTR-01 (recording an offer), for mk47app-api to match against the shop it knows?
- scenario: the operator states the shop and asks to record. An unknown shop must be refused, and CTR-01 has no operation that lists shops, so the console cannot offer a choice taken from mk47app-api.
- example: The attempt's `shop` field carries the shop's name as typed; mk47app-api matches it to the test shop's name, ignoring letter case and surrounding spaces, and answers 422 naming an unknown shop for any other name.
- recommendation: A — it lets the operator state the shop in the words the offer is agreed in, with one known shop in this item. A code would have to be handed out for a gain that only comes with more shops.
- rests-on: the shop is a required part stated by the operator, and an unknown shop is refused [observed: mk47app-meta docs/prd/INIT-MK47APP-002.md § requirements REQ-11]; the only known shop is the preloaded test shop [observed: mk47app-meta docs/prd/INIT-MK47APP-002.md § constraints]; CTR-01 covers signing in and one attempt to record, with no operation that lists shops [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § contracts CTR-01]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The shop's name as the operator types it; mk47app-api matches it to the preloaded test shop's name, ignoring letter case and spaces at either end, and refuses any other name as an unknown shop | The operator states what they already know; nothing extra to hand out | A misspelt name is refused; a later item with several shops may need a firmer identifier and a new contract version |
| **B** | A short shop code set up with the preloaded test shop, typed by the operator and matched exactly | One unambiguous value that still works with many shops | The operator has to be given the code and can mistype it; the offer's shop reads as a code |

- raiser: tech-lead
- blocks: true
- kind: contract-scope
- answer: A. The attempt's `shop` field carries the shop's name as the operator typed it. mk47app-api matches it to the preloaded test shop's name, ignoring letter case and spaces at either end. Any other name is answered 422, with a problem in `problems` that says the shop is unknown and names the part `shop`, alongside any other thing wrong. A `shop` that is absent, empty or only spaces is a missing part, not an unknown shop. The matching only decides which shop is meant: the offer is recorded for that shop, and the parts are kept exactly as stated. Nothing is recorded when the attempt is refused. (The owner confirmed all four in one message: "I confirm all four contract choices: the reply format, refusing broken requests including null values as invalid request, sign-in with a username and password, and stating the shop by name.")
- answered-by: owner
- round: 1
- applies-to: 1
- targets: I1
- from: contract-questions Q3
- provisional: The attempt's `shop` field carries the shop's name as the operator typed it. mk47app-api matches it to the preloaded test shop's name, ignoring letter case and spaces at either end. Any other name is answered 422, with a problem in `problems` that says the shop is unknown and names the part `shop`, alongside any other thing wrong. A `shop` that is absent, empty or only spaces is a missing part, not an unknown shop. The matching only decides which shop is meant: the offer is recorded for that shop, and the parts are kept exactly as stated. Nothing is recorded when the attempt is refused.
