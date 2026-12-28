---
contract-version: "3"
skill: write-contract
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: tech-lead
lane: contract
act: author
actor: claude-code
actor-type: agent
model: claude-sonnet-5-6
on-behalf-of: kmanoj845
---

# Questions — INIT-MK47APP-002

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
- answer: Contract CTR-01 answers an attempt with 200 (recorded, including a repeat of an attempt already kept), 422 (refused), 401 (token refused or expired) or 503 (failed, including past the latest time, with nothing kept). Each has one JSON body holding `outcome`, `problems` and `server_time`. `problems` lists every thing wrong, each with a code, and the part where one applies. The 401 body uses the code `UNAUTHORIZED`.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: I1

## Q2 — What the test operator signs in with · round 1, 2 of 4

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
- answer: The test operator signs in with a `username` and a `password`, both set up in advance for the one test operator. mk47app-api answers 200 with a signed token and `server_time`. If either value is wrong or missing, it answers 401 with `UNAUTHORIZED` and `server_time`, without saying which value was wrong. The username is a made-up test identity, never a real person's name.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: I1

## Q3 — How the operator states the shop · round 1, 3 of 4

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
- answer: The attempt's `shop` field carries the shop's name as the operator typed it. mk47app-api matches it to the preloaded test shop's name, ignoring letter case and spaces at either end. Any other name is answered 422, with a problem in `problems` that says the shop is unknown and names the part `shop`, alongside any other thing wrong. A `shop` that is absent, empty or only spaces is a missing part, not an unknown shop. The matching only decides which shop is meant: the offer is recorded for that shop, and the parts are kept exactly as stated. Nothing is recorded when the attempt is refused.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: I1

## Q4 — Does version 1 of CTR-01 serve mk47app-console? · round 1, 4 of 4

- question: Does version 1 of contract CTR-01 (recording an offer), as set out below, serve the real use of the consumer, mk47app-console?
- scenario: the consumer team's owner signs off before the contract gate; the contract file is written after this answer, to exactly this shape. Sign-in: `POST /api/v1/auth/login` takes `username` and `password`, and answers 200 with `token` and `server_time`, or 401. Recording: `POST /api/v1/offers`, with the token as a Bearer token, takes `attempt_id` (made by the console), `keep_by` (the latest time to keep, on mk47app-api's clock), `shop`, `items`, `price_or_discount`, `conditions`, `start_date`, `end_date`, `stock_statements` (exactly one of `while_stock_lasts` or `held_until_end_date`) and `shop_agreement_confirmed`. It answers 200 recorded (also for a repeat of a kept attempt), 422 refused, 401 token refused or expired, or 503 failed with nothing kept. Those replies, and a refused sign-in, carry `outcome`, `problems` and `server_time`; `problems` lists every thing wrong: missing part, unknown shop, end date before start date, end date past, agreement not confirmed, or `UNAUTHORIZED`. No operation lists shops or reads an offer back.
- example: mk47app-console, answered by its owner: version 1 of contract CTR-01 fits the console's use.
- recommendation: A — each thing the signed solution has the console send or show has a field or a reply here. No console code exists that could disagree.
- rests-on: the console signs in, sends one attempt at a time and shows the outcome, and shows no recorded offer [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § context and contracts CTR-01]; mk47app-console has no application code yet [observed: origin/develop of mk47app-console at 36763b9]; the reply shape, sign-in values and shop name follow the earlier answers [observed: Q1, Q2, Q3]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Fits: version 1 serves the console's use as set out | The contract can be written and reviewed now | The console has no code yet, so a gap found while building it means changing the contract |
| **B** | Misfits: something the console needs is missing or wrong, named in your words | The gap is fixed before either repo builds | The contract waits for the change and a new sign-off |

- raiser: tech-lead
- blocks: true
- kind: contract-fit
- answer: Fits: version 1 serves the console's use as set out
- answered-by: owner
- round: 1
- applies-to: 1
- targets: I1
- asked-to: mk47app-console

## Q5 — What CTR-01 answers to a request that breaks its rules · round 2, 1 of 2

- question: What does mk47app-api answer, under contract CTR-01 (recording an offer), to an attempt that breaks the contract's own rules for what is sent?
- scenario: a signed-in attempt arrives with a body that is not JSON, with no usable `attempt_id` or `keep_by`, with a value of the wrong type or a stock statement outside the two, or with an `attempt_id` under which a different offer is already kept. The review of version 1 found no reply for any of these, and no paper gives one.
- example: A signed-in attempt that is not JSON, lacks a usable `attempt_id` or `keep_by`, has a value of the wrong type or a stock statement outside the two, or reuses the `attempt_id` of a kept offer with any part or the confirmation changed (compared exactly as sent), is answered 422 with `outcome` `refused` and the single problem `INVALID_REQUEST`. Nothing from that sending is recorded and an offer already kept is unchanged. The console shows message MSG-05 (not recorded, try again) and uses a new `attempt_id` next time. A null value counts as absent, and absent parts and unreal dates are answered as before.
- recommendation: B — the console's developer can act on it, where A invites repeating a request that can never succeed. It costs one code, added before version 1 is signed, so it breaks nothing.
- rests-on: the earlier answer names 200, 422, 401 and 503 and gives no reply for a faulty request [observed: Q1]; no console code exists yet that depends on the set of codes [observed: origin/develop of mk47app-console at 36763b9]; a changed part or a new confirmation makes a new attempt [observed: mk47app-design docs/solution/INIT-MK47APP-002.md § decisions SLD-02]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | 503, `outcome` `failed`, `problems` empty; nothing from that sending is recorded | No new code; the console shows message MSG-05 (not recorded, try again) as for any failure | A fault in the request looks like a passing failure, so the same request may be repeated and fail again |
| **B** | 422, `outcome` `refused`, one problem with the new code `INVALID_REQUEST` and no part; nothing from that sending is recorded | The console and the logs can tell a faulty request from a passing failure | One code more than the consumer's fit answer listed; the console has to map it to message MSG-05 |
| **C** | A wrong type or unknown stock statement counts as that part not stated (422 with the existing codes); a bad body, `attempt_id`, `keep_by` or reused `attempt_id` is answered as in A | No new code, and a faulty part is named | Two rules to build and test; the operator may be told a part is missing when the fault is the console's |

- raiser: tech-lead
- blocks: true
- kind: contract-scope
- answer: A signed-in attempt that breaks the contract's own rules for what is sent is answered 422, outcome `refused`, with exactly one problem, code `INVALID_REQUEST`, no `part`, and `server_time`. Nothing from that sending is recorded, and an offer already kept under the same `attempt_id` stays as it was. This covers a body that is not JSON, an `attempt_id` or `keep_by` that is absent or malformed, a value of the wrong type, a stock statement outside the two, and an `attempt_id` under which a different offer is already kept. mk47app-console shows message MSG-05 (not recorded, try again). Cases that already have an answer keep it: an absent, empty or only-spaces part, neither or both stock statements, and a start or end date that is not a real date stay `MISSING_PART`; an absent or false confirmation stays `AGREEMENT_NOT_CONFIRMED`; a refused or expired token stays 401; a valid attempt past `keep_by` stays 503.
- answered-by: acting
- round: 2
- applies-to: 1
- targets: I2

## Q6 — Does version 1 of CTR-01, as now changed, still serve mk47app-console? · round 2, 2 of 2

- question: Does version 1 of contract CTR-01 (recording an offer) still serve mk47app-console, now that it has one more reply than when you said it fits?
- scenario: you said "Fits" (question Q4) to a list of problems mk47app-api can report. The contract's review found requests with no reply, so one was added: if the console itself sends something broken (unreadable data, a missing attempt identity or time limit, a value of the wrong kind, or an already used attempt identity with a different offer), mk47app-api refuses it with the new problem `INVALID_REQUEST`, records nothing from that sending, and the operator sees message MSG-05 (the offer was not recorded, try again). Also made explicit: sending an already recorded attempt again is answered "recorded", even if it arrives late. Only the consumer's owner can say this still fits.
- example: mk47app-console, answered by its owner: version 1 of contract CTR-01, with the `INVALID_REQUEST` refusal shown as message MSG-05 (not recorded, try again), fits the console's use.
- recommendation: A — a correctly built console never receives the new refusal, and when one does the operator sees a message that already exists. Nothing the operator does or states changes.
- rests-on: the new reply and the late repeat are written in this version [observed: Q5 and mk47app-design docs/solution/INIT-MK47APP-002.md § contracts CTR-01]; mk47app-console has no application code yet [observed: origin/develop of mk47app-console at 36763b9]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Fits: the changed version 1 serves the console's use | The contract can go back to review now | The console has no code yet, so a gap found while building it means changing the contract |
| **B** | Misfits: something the console needs is missing or wrong, named in your words | The gap is fixed before either repo builds | The contract waits for the change and a new sign-off |

- raiser: tech-lead
- blocks: true
- kind: contract-fit
- answer: A. Fits: the changed version 1 serves the console's use
- answered-by: owner
- round: 2
- applies-to: 1
- targets: I1
- asked-to: mk47app-console
