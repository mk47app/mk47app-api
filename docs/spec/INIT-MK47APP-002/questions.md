---
contract-version: "3"
skill: write-spec
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: tech-lead
lane: spec
act: author
actor: claude-code
actor-type: agent
model: claude-sonnet-5-6
on-behalf-of: kmanoj845
---

# Questions — INIT-MK47APP-002

## Q1 — How the sign-in token is signed · round 1, 1 of 6

- question: For spec decision SDC-02 (how this service issues the sign-in token), how should mk47app-api sign and check the token, and is it recorded as an architecture decision record (ADR)?
- scenario: The test operator signs in over contract CTR-01 (recording an offer), and mk47app-api later checks the token sent with each attempt. Solution decision SLD-01 (mk47app-api signs the operator in) settles that the token is signed, but not the method, the key or the lifetime. This repo's rule gives issuing to a separate identity service, so grounding item GRI-02 (this service as token issuer) leaves the departure to this spec. Under every option the token names the configured test operator's username, which is what requirement REQ-09 (who and when are kept) stores as "who", and the key or secret is a set-up value with no default, so the service does not start without it. The 12-hour and 1-hour lifetimes are proposals; no paper states one.
- example: mk47app-api signs the sign-in token with RS256 using a private key file and checks it with the matching public key file, both named by settings with no default. The token names the test operator's configured username and expires after 12 hours. This departs from the rule that only an identity service issues tokens, for this item's one test operator, and is recorded as an ADR on the security model.
- recommendation: A — It departs from the repo's rule in one respect only, who issues, and keeps the check the rule describes. It passes all four parts of the ADR test: two options satisfy the signed papers, the keys needed at run time differ, later work must know this service issues tokens, and it is one concern (security model) with no record yet.
- rests-on: the signed solution has mk47app-api issue a signed token [observed: docs/grounding/INIT-MK47APP-002/solution.md, SLD-01]; the repo's rule has other services check RS256 tokens with a public key file and not issue them [observed: constitution/architecture.mdc]; the console does not read the token's content [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]; the repo holds no decision record yet [observed: docs/grounding/INIT-MK47APP-002/report.md]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | RS256: a private key file signs and its public key file checks, both supplied by path; the token lasts 12 hours; recorded as an ADR | the check is the one the repo's rule already describes, so a later identity service changes the key and not the method | two key files to make and supply for the trial |
| **B** | HS256: one shared secret signs and checks; the token lasts 12 hours; recorded as an ADR | one value to set up | departs from the rule's RS256 check as well as its issuer rule, and whatever can check a token can also make one |
| **C** | As A, but the token lasts 1 hour; recorded as an ADR | a leaked token is usable for a shorter time | the operator sees message MSG-07 (this person cannot record an offer) and signs in again more often |

- raiser: tech-lead
- blocks: true
- kind: adr
- answer: A. mk47app-api signs the sign-in token with RS256, using a private key file, and checks it with the matching public key file. Both files are supplied by path, with no default; the service refuses to start if either is missing or unusable; the private key is never committed. The token names the test operator's configured username, never a real person's name. It lasts 12 hours, after which it is answered 401 and the operator signs in again. Recorded as an ADR, concern security-model, stating that mk47app-api is the issuer for this item, which departs from the repo's rule. Notes of the one acting: the 12 hours is a stated assumption, to be settled again before real shops or staff use the product; confirm the ADR folder from the repo profile.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-01

## Q2 — How a recorded offer is stored · round 1, 2 of 6

- question: For spec decision SDC-03 (the offer record and how its parts are kept), in what form does mk47app-api store the offer's parts, and is that recorded as an architecture decision record (ADR)?
- scenario: Grounding item GRI-03 (the store: all or nothing, once per attempt, exact text) is open because this repo has no store. In every option it is PostgreSQL with a migration, as the repo's rules lay out, and one table holds one row per recorded offer: the attempt's identity as the unique key, so that one attempt is recorded once (requirement REQ-06), the parts, the shop's agreement confirmation, who and when, all written in one transaction or not at all (requirement REQ-05). Refused and failed attempts get no row, and nothing reads an offer back to any user (requirement REQ-10). The open point is text: contract CTR-01 (recording an offer) sets no upper length and excludes no character, but a PostgreSQL text column cannot hold the character U+0000. This part of the question is about the parts' form only; the latest time to keep is a later question.
- example: One PostgreSQL table holds one row per recorded offer, keyed by the attempt's identity, with the agreement confirmation, who and when, written in one transaction. The shop, items, price or discount and conditions are stored as the bytes of what was sent, so every accepted string is kept exactly; start and end dates are date columns. No row is written for a refused or failed attempt, and no operation reads a row back to a user.
- recommendation: A — It is the only one of the three that keeps every accepted string without an escaping rule each reader must know. It is not an ADR: two options satisfy the signed papers and they differ at run time, but the stored records are test data removed before real shops, so changing the form later is cheap, and it is none of the ADR concerns.
- rests-on: the store's migrations are for PostgreSQL [observed: constitution/database-migrations.mdc]; PostgreSQL text refuses U+0000 [observed: docs/grounding/INIT-MK47APP-002/report.md, § risks]; the contract sets no upper length and excludes no character [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]; the records are test data, removed before real shops are used [observed: the PRD on meta's integration branch, data flows]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | the shop, items, price or discount and conditions are stored as bytes (the UTF-8 encoding of what was sent, including characters UTF-8 normally refuses); dates are date columns; recorded in the spec only | every string the service accepts is kept exactly, so no complete offer fails because of its characters | the parts cannot be read or searched as text directly in the database; a later item that shows them has to decode them |
| **B** | the four parts are ordinary text columns; a part holding a character the column cannot keep is answered 503 failed; recorded in the spec only | the simplest store, readable as it is | such an offer is never recorded although every part was stated, and the operator sees message MSG-05 (not recorded, try again) each time they try |
| **C** | the four parts are text columns holding an escaped ASCII form of what was sent; recorded in the spec only | every string is kept exactly, in an ordinary text column | non-English wording is unreadable in the database, and every reader has to undo the escaping |

- raiser: tech-lead
- blocks: true
- kind: data-model
- answer: B. mk47app-api stores each offer in PostgreSQL as one row, unique on attempt_id. Shop, items, price or discount and conditions are unbounded text columns in a UTF-8 database; dates are date columns; the stock statement is one of the contract's two values; agreement confirmation, who and when are in the same row, written in one transaction, all or nothing. Text is stored exactly as sent: no trimming, case change, Unicode normalisation or length limit; no index on the four text columns. If a new attempt passes every other check but a part holds U+0000 or an unpaired surrogate, it is answered 503 failed with empty problems, nothing recorded, the character never dropped or replaced; the service checks for these explicitly before writing. The contract's order of answers stays, and the comparison with a kept offer also handles these characters. Spec only, no ADR. Notes for the spec: state the known limit (such an offer is never recorded; assumption that operators do not type such characters, settle again before real shops); tests for U+0000 and surrogate giving 503 with no row, and exact storage of non-English, spaced, multi-line and very long text; a parser rejection must not surface as 500 or the framework's default reply.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-02

## Q3 — How the test shop and test operator are set up · round 1, 3 of 6

- question: For spec decision SDC-04 (set-up of the preloaded test shop and the one test operator), where does mk47app-api keep the shop's name and time zone and the operator's username and password?
- scenario: The service refuses an unknown shop (requirement REQ-11), judges "today" by the local date where the shop is (requirement REQ-03) and recognises one test operator (requirement REQ-08). No paper states the shop's name, its time zone or the sign-in values, and grounding item GRI-04 (nothing preloads the shop or sets up the operator) leaves the way of supplying them to this spec. In every option all four are supplied at set-up with no value in code, the service does not start when one is missing, and no password or real person's name is committed. None of this adds a way to add a shop or an operator through the product.
- example: The test shop's name and time zone (an IANA zone name) and the test operator's username and password hash are settings with no default; the service does not start when one is missing or unusable. The password is kept only as a salted scrypt hash, made with a script in this repo. "Today" for requirement REQ-03 is the date in the shop's time zone. There is no shop or operator table.
- recommendation: A — It meets the requirements with the least to build and keeps no readable password in the settings. It is not an ADR: the options differ at run time, but with one test shop and one test operator the choice is cheap to change and is none of the ADR concerns.
- rests-on: no source gives the shop's name, its location or time zone [observed: docs/grounding/INIT-MK47APP-002/report.md, § risks]; one test shop is preloaded and none can be added, and one test operator is set up in advance outside this item [observed: the PRD on meta's integration branch, constraints]; the sign-in values are not set [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md, callouts]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | all four are service settings; the password is supplied only as a salted scrypt hash, made with a small script; no shop or operator table; recorded in the spec only | nothing to seed, and no readable password in the service's settings | whoever sets up has to run the script, and a stored offer names its shop only by the words stated |
| **B** | all four are service settings, the password supplied as written and compared in constant time; recorded in the spec only | the quickest set-up for the trial | the password sits readable in the environment or the local settings file |
| **C** | a shop table and an operator table, filled by a set-up script from supplied values, the password stored as a hash; each offer refers to its shop; recorded in the spec only | each offer is tied to a shop record, and a later item that adds shops has a table to add to | two more tables, a script and a migration for one shop and one operator that this item cannot change |

- raiser: tech-lead
- blocks: true
- kind: data-model
- answer: A. The test shop's name and time zone, the test operator's username and a salted scrypt hash of the password are four required service settings with no default in code. A missing, blank or unusable value is refused at start. The plain password is never stored, logged or committed; a small script makes the hash and does not take the password as a command-line argument. No shop table and no operator table. An offer counts as recorded for the known shop because its stated name matched it under CTR-01's rule; the words are kept as stated. The shop settings and username stay the same while test offers are kept. Spec only, no ADR. Notes: the token check also confirms the token's username is the currently configured one; state the shop-settings-unchanged assumption; test values in tests only, real values stay unknown.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-03

## Q4 — What the service does before a test operator is set up · round 1, 4 of 7

- question: For spec decision SDC-04 (set-up of the preloaded test shop and the one test operator), what counts as "not set up" for the operator, now that the service must start and refuse in that state?
- scenario: The signed PRD (product requirements document) requires message MSG-07 (this person cannot record an offer) in this state; under constraints it says: "Until the test operator is set up, every attempt to record an offer is refused with MSG-07". The answer to Q3 refuses at start a missing, blank or unusable value, and a service that has not started cannot send the refusal that leads to that message. The signed PRD governs, so that rule changes for the two operator settings; every option in Q3 carried it, which was my mistake. This adds one question, so the round now has 7. In both options below, when the operator is not set up the service starts, every sign-in is answered 401 and every token is refused with 401, and nothing is recorded. The shop's name and time zone and the two key files stay required at start, and the rest of the Q3 answer stands.
- example: Until the test operator is set up, mk47app-api starts, answers every sign-in 401 and refuses every token with 401, so nothing is recorded and the console shows message MSG-07. The operator is set up only when both the username and a readable password hash are supplied; in any other state the service logs an error naming the setting and never its value. The shop's name and time zone and the key files are required at start.
- recommendation: A — A half-supplied or unreadable set-up is still an operator who is not set up, so only A keeps the PRD's line in every such state. The logged error keeps the fault visible, which is the concern behind the repo's fail-fast rule.
- rests-on: every attempt is refused with MSG-07 until the test operator is set up [observed: the PRD on meta's integration branch, constraints]; a refused sign-in or token is shown as MSG-07 [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md, § errors]; the repo's rule asks for explicit approval of a fallback that could hide a misconfiguration [observed: constitution/fail-fast.mdc]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | anything short of a usable username and hash counts as not set up (absent, blank, only one of the two, or a hash that cannot be read); the service starts and logs an error naming the setting, never its value | the PRD line holds in every state of the operator's set-up | a mistyped hash does not stop the service; it shows up in the log and as a refused sign-in |
| **B** | only both settings absent or blank counts as not set up; only one of the two, or an unreadable hash, is refused at start | a half-done or mistyped set-up stops the service at once, as the repo's fail-fast rule prefers | in those states no attempt gets the MSG-07 refusal, though the operator is not set up |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: B. The test operator counts as not set up only when both the username and the password hash are absent or blank. Then the service starts, every sign-in and every token is answered 401, nothing is recorded, and a WARNING names the two settings, never a value. Only one of the two supplied, or a hash that cannot be read, is refused at start with an error naming the setting, never its value. Shop name, time zone and key files stay required at start. This replaces Q3's refuse-at-start rule only for the case where both operator values are absent or blank; the rest of Q3 stands. Spec notes: document and test the not-set-up path (both absent, both blank, an earlier-issued token) and refusal at start for one value and for an unreadable hash; state the reading that the PRD line covers attempts reaching a running service (a service refusing to start records nothing and sends no MSG-07); a well-formed hash of a wrong password answers 401 at sign-in. The human should confirm that literal reading; carry it as a callout for owner review.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-01

## Q5 — How the latest time to keep is enforced · round 1, 5 of 7

- question: For spec decision SDC-05 (how mk47app-api keeps nothing after keep_by, the latest time the offer may be kept), where in the write is that time checked?
- scenario: Contract CTR-01 (recording an offer) says mk47app-api keeps nothing after keep_by, a time on this service's own clock. Grounding item GRI-03 (the store: all or nothing, once per attempt) leaves the check to this spec, because a check made before the store commits can pass and the commit still finish late. In every option the attempt's identity is the table's unique key, so two sendings that arrive together leave one row and the second is answered from that row; an attempt found late is answered 503 failed with nothing recorded. No option closes the last instant while the store writes the commit to disk. Option A rests on assumption ASM-22 (PostgreSQL runs a deferred constraint trigger at commit); a test in the build proves it or fails.
- example: The offer is written in one transaction keyed by the attempt's identity. A deferred constraint trigger refuses the commit once the limit has passed; the service sets the limit for that transaction on the database's clock, from the time left to keep_by by its own clock. A refused commit is answered 503 failed with nothing recorded.
- recommendation: A — It is the only option that makes the check part of the commit, which is what the contract's promise needs. It is not an ADR: the options differ at run time, but the choice is local to this one write and later work does not depend on it.
- rests-on: mk47app-api keeps nothing after keep_by, a time on its own clock [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md, § operations]; the store is PostgreSQL with one row unique on the attempt's identity [observed: Q2]; a deferred constraint trigger runs at commit [assumed: ASM-22]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | a deferred constraint trigger checks the time as the transaction commits; the service turns keep_by into a time on the database's clock by reading that clock first and then its own, so any delay only makes the limit earlier | a stall anywhere before the commit cannot keep a late offer, and the two clocks need not agree | a trigger to add to the migration by hand and to test against a real PostgreSQL |
| **B** | the service checks its own clock as the last step before it asks for the commit, with the time left set as the transaction's lock and statement limits | the least to build, all in the service's code | a commit that stalls after the check can keep an offer after keep_by, against the contract's promise |
| **C** | as B, and an attempt with less than 1 second left is refused | a stall shorter than 1 second keeps nothing late | an attempt still in time can be answered as failed, and a longer stall still keeps a late offer |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: A. A PostgreSQL deferred constraint trigger on the offer table checks the time while the transaction is committing. Past the limit it raises, the whole transaction rolls back, and the attempt is answered 503 failed with empty problems and nothing recorded. The service turns keep_by into a time on the database's clock by reading the database clock first and then its own, so delay only makes the limit earlier. attempt_id stays the unique key. The contract's order of answers stays: a repeat of a kept attempt is answered 200 even after its keep_by. Spec only, no ADR. Spec notes: (1) do not claim a late keep is impossible: a stall after the trigger and before the commit completes could still keep slightly late; state it as a known limit and an open callout for the owner to accept or reject (not covered by ASM-18 or the lost-reply miss). (2) use clock_timestamp(), not now(). (3) trigger initially deferred, never set immediate, no deferred work after it. (4) assumption that neither clock is reset between readings and commit; do not cite ASM-18 for the database clock. (5) connection lost during commit: never answer 503 unless it is established nothing was kept; say what happens if it cannot be. (6) the migration revision is made by ./scripts/create_postgres_migration.sh, trigger added as a reviewed edit with matching downgrade. (7) the repo's rule forbids agents applying migrations unless the human asked in that session: say how the real-PostgreSQL tests get their schema within that rule; if the only way needs an agent to apply one, state that as needing the human's permission. (8) tests: late-held commit gives 503 and no row; in-time kept; repeat after keep_by gives 200 and one row; simultaneous sendings give one row; clocks set apart do not keep a late attempt.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-05

## Q6 — How a request is read and answered · round 1, 6 of 7

- question: For spec decision SDC-06 (how mk47app-api reads a request and builds its reply), does the service declare the request as a typed body and replace the framework's error replies, or read and check the body itself?
- scenario: Contract CTR-01 (recording an offer) fixes the order of answers: a refused token is 401 before anything about the body, then a request that breaks the contract's rules is 422 INVALID_REQUEST alone, then a repeat, the other refusals, and the latest time. Grounding item GRI-05 (the reply shape and order of answers) records that the framework's default error reply is not that shape and returns what was sent, and that its default type conversion accepts values the contract refuses. In both options every reply the contract lists has outcome, problems and server_time, nothing sent is echoed, types are strict, an explicit null is refused, a field the contract does not name is ignored, a body the parser rejects never ends as a 500 or a framework reply, a part with an unpaired surrogate still reaches the 503 answer, and a sign-in body that cannot be read is answered 401. Option A rests on assumption ASM-23 (the framework runs middleware before it reads the body), which a test proves or fails.
- example: The token is checked before the body is read. The body is a strict model that refuses null and wrong types and ignores fields the contract does not name; every validation or parsing error becomes the contract's reply, 422 INVALID_REQUEST for an offer and 401 for sign-in, with server_time and nothing echoed. The later steps run in the contract's order.
- recommendation: A — It meets the contract's replies and order while following the repo's two rules on the token and the body. It is not an ADR: the options differ at run time only in faults that tests cover, and the choice is local and easy to reverse.
- rests-on: the order of answers and the request rules are the contract's [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md, § operations]; the framework's default reply differs and returns what was sent [observed: docs/grounding/INIT-MK47APP-002/report.md, § risks]; the repo's rules check the token in middleware and declare a body as a model [observed: constitution/architecture.mdc and constitution/http-api-conventions.mdc]; middleware runs before the body is read [assumed: ASM-23]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | the token is checked in middleware, the body is a declared strict model, and the framework's validation and body-parsing errors are replaced by the contract's replies | follows the repo's rules for where the token is checked and how a body is declared | every way the framework can reject a body has to be caught and tested, or its own reply gets out |
| **B** | the route takes the raw body; the service checks the token, then parses and checks the body itself | one code path decides the order and every reply, with no framework error to replace | departs from the repo's rule that a body is a declared model, and the request shape is missing from the generated API description |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: A. The token is checked in middleware before the body is judged. The body is one declared Pydantic model in src/models/ with strict types. The framework's validation and parsing errors are replaced by CTR-01's replies. Spec only, no ADR. Spec notes: (1) an absent offer part or a string that is not a real date is MISSING_PART, an absent or false agreement is AGREEMENT_NOT_CONFIRMED, so those may be absent in the model but explicit null is refused; only attempt_id and keep_by are refused when absent. (2) an attempt_id already kept with a different part is checked after the model, before repeat and other refusals, and is the only problem in its reply. (3) pydantic strict UUID refuses a valid string once JSON is parsed: take attempt_id as a strict string with a format check, test valid values. (4) the body must go through Python's json parsing, not pydantic's JSON parser, or an unpaired surrogate gives 422 instead of 503; pin versions and prove over HTTP. (5) catch every rejection (malformed, invalid UTF-8, deep nesting, non-object, empty, framework HTTP errors): 422 INVALID_REQUEST on offers, 401 on sign-in. (6) no submitted values in replies or logs. (7) test the middleware assumption: refused token + bad body 401, valid token + same body 422. (8) remove the framework's default 422 from the generated description; the contract's openapi.yaml governs. No contract line was found saying unnamed fields are ignored, nor about a wrong or missing Content-Type: cite one or state each as an assumption. If assumption ASM-23 fails, bring the question back; do not switch silently.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-03

## Q7 — Replies the contract does not state · round 1, 7 of 7

- question: For spec decision SDC-07 (replies in cases contract CTR-01 does not state), what does mk47app-api answer when sign-in cannot complete, and when it cannot tell whether an offer was kept?
- scenario: Grounding item GRI-06 (cases with no stated reply) leaves these to this spec, without changing what contract CTR-01 (recording an offer) promises. The contract lists 200 and 401 for sign-in, and says that any reply other than 200 means nothing from that sending was recorded, while no reply at all does not say. So if the connection to the store is lost during a commit, a 503 is allowed only once it is established that nothing was kept. In every option a record request with no token is answered as a refused token (401), and a new attempt that is both late and wrong is answered 422, as the contract's order says. Options A and B rest on assumption ASM-24 (a second insert of the same attempt's identity waits until the unfinished one ends), which a test proves or fails: the service asks the store that way, rolls its own insert back, and then answers 200 if the offer is there or 503 if it is not.
- example: A record request with no token is answered 401. A sign-in that cannot complete is answered 500 with no contract body and nothing from the request in it. When a commit's outcome is unclear, mk47app-api asks the store again and answers 200 or 503 only once it knows; until then it sends no reply, which the contract says leaves the outcome unknown.
- recommendation: A — It keeps every reply that is sent true to the contract and adds nothing to the contract. It is not an ADR: the choice is local to two fault cases and easy to reverse.
- rests-on: sign-in lists only 200 and 401, and a reply other than 200 means nothing was recorded while no reply does not say [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]; sign-in reads only settings, so only an unexpected fault can stop it [observed: Q3]; a second insert waits for the unfinished one [assumed: ASM-24]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | a sign-in that cannot complete is answered 500 with no contract body; after an unclear commit the service asks the store again until it knows, and sends nothing before that | adds no reply that looks like a promise the contract does not make, and never says something untrue | the request stays open while the store is away, and the console reports failure at 10 seconds even if the offer was kept |
| **B** | as A, but a sign-in that cannot complete is answered 503 with outcome failed, no problems and server_time | the sign-in failure has the same shape as other failures | a status and body for sign-in that the contract does not list, which the console was not built to expect |
| **C** | as A for sign-in, but after an unclear commit the service does not ask again and sends nothing | the least to build, and never untrue | even when nothing was kept and that could be learnt at once, the operator waits the full 10 seconds |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: A. A sign-in that cannot complete is answered 500 with no contract body; wrong, missing or unreadable values and an unset operator stay 401. After a connection lost during commit, the service sends nothing until it knows whether the offer was kept: it asks the store with a second insert of the same attempt_id, rolls it back, and answers 200 if the offer is there or 503 failed with empty problems if not. No token on a record request is 401; a new attempt both late and wrong is 422. Spec only, no ADR. Spec notes: (1) assumption about the waiting insert proved on real PostgreSQL, commit and rollback runs; if it fails bring the question back, never switch silently. (2) only a uniqueness conflict on attempt_id or a successful insert then rolled back settles it; timeouts and other errors leave it unknown. (3) the asking insert uses a new connection, is never committed, test it leaves no row. (4) on conflict compare the parts: different parts are 422 INVALID_REQUEST. (5) no non-200 status, including the framework catch-all, shutdown or cancellation, may leave the record route after an unclear commit; say how the connection closes without a status and test it. (6) bound the asking: stop when the caller is gone or the service stops, send nothing, space retries; any fixed limit is a stated assumption. (7) failures known to be before commit are 503 at once. (8) sign-in 500 carries no internal detail, logs no password or token, noted as not listed by the contract. (9) known limit and owner callout: store away past 10 seconds means the console reports failure though the offer may be kept; reading it as within the accepted lost-reply miss is the decider's reading, not the owner's.
- answered-by: acting
- round: 1
- applies-to: 1
- targets: SLD-02

## Q8 — How long the lookup of a kept offer may take · round 3, 1 of 4

- question: For spec decision SDC-07 (replies in cases contract CTR-01, recording an offer, does not state), how long does mk47app-api wait when the database is slow while it looks up whether an offer is already saved?
- scenario: The test operator asks to record an offer and the database is slow at the lookup, which comes before anything is written. No paper gives this wait, and the spec review found that a builder would have to invent it. keep_by is the offer's time limit. The 5 seconds is not taken from any paper, and the owner was told so (said with the table). Context in this spec: requirement REQ-04 (an outcome for every attempt), behaviour step 3 of docs/spec/INIT-MK47APP-002/spec.md. The owner was shown, in one table of four questions, only this: "The database is slow when the API looks up whether an offer is already saved. How long does it wait?" with the suggested answer "Until the offer's time limit, or 5 seconds if that has passed. Then reply 'failed'", and replied "yes. accept all". Nothing else written in this record was shown to them.
- example: mk47app-api waits for the lookup until keep_by, or for 5 seconds if keep_by has passed, and then answers 503 with outcome failed.
- recommendation: A — It bounds the wait and keeps a late repeat answerable. A 503 is true here, because nothing from this sending has been written.
- rests-on: a reply other than 200 means nothing from that sending was recorded [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]; a repeat of a kept attempt is answered 200 also after its keep_by [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | wait until keep_by, or 5 seconds if keep_by has passed, then answer 503 failed | every lookup ends, and a repeat that arrives after its keep_by still has time to be answered 200 | 5 seconds is a figure no paper states |
| **B** | no limit: wait until the database answers | no figure to choose | the request can stay open with no end while the database is slow |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: "yes. accept all", replying to the suggested answer: "Until the offer's time limit, or 5 seconds if that has passed. Then reply 'failed'"
- answered-by: owner
- round: 3
- applies-to: 1
- targets: SDC-07

## Q9 — When the check starts after a silent save · round 3, 2 of 4

- question: For spec decision SDC-07 (an unclear commit), when a save gets no answer from the database, when does mk47app-api start checking what happened?
- scenario: The service has asked the database to commit the offer and neither success nor an error comes back, so it cannot yet tell whether the offer is saved. No paper gives this wait. The 5 seconds is not taken from any paper, and the owner was told so (said with the table). Context in this spec: requirement REQ-05 (all or nothing), SDC-07 of docs/spec/INIT-MK47APP-002/spec.md. The owner was shown, in one table of four questions, only this: "A save gets no answer from the database. When does the API start checking what happened?" with the suggested answer "After 5 seconds", and replied "yes. accept all". Nothing else written in this record was shown to them.
- example: A commit with no answer after 5 seconds counts as unclear, and mk47app-api starts asking the store whether the offer is kept.
- recommendation: A — It gives the check a definite start. The check waits for the unfinished save, so starting it early cannot produce a false reply.
- rests-on: after an unclear commit nothing is sent until the store has said whether the offer is there [observed: Q7]; a second insert of the same attempt_id waits for the unfinished one [observed: docs/spec/INIT-MK47APP-002/manifest.yaml, ASM-24]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | after 5 seconds with no answer | a silent save is checked while the request is still open | 5 seconds is a figure no paper states, and a save slower than that is checked although it may still finish |
| **B** | only when the connection to the database is reported lost | no figure to choose | a connection that stays open and silent is never checked |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: "yes. accept all", replying to the suggested answer: "After 5 seconds"
- answered-by: owner
- round: 3
- applies-to: 1
- targets: SDC-07

## Q10 — Saved, then told to stop · round 3, 3 of 4

- question: For spec decision SDC-07 (replies and an unclear commit), when the offer is saved and the service is told to stop before replying, does mk47app-api send recorded?
- scenario: The commit has succeeded and the service is then told to stop. Behaviour BEH-05 of the spec says no reply is sent when the service stops, while SDC-07 says only 200 may leave after a successful commit, so the two read differently. Contract CTR-01 allows either. Context in this spec: requirement REQ-04 (an outcome for every attempt), BEH-05 and SDC-07 of docs/spec/INIT-MK47APP-002/spec.md. The owner was shown, in one table of four questions, only this: "The offer is saved, and the service is told to stop before replying. Send 'recorded'?" with the suggested answer "Yes", and replied "yes. accept all". Nothing else written in this record was shown to them.
- example: When the offer is saved and the service is told to stop before replying, mk47app-api still sends 200 recorded.
- recommendation: A — The service knows the offer is saved, so the reply is true and tells the operator so.
- rests-on: a reply of 200 means the offer is recorded, and no reply does not say [observed: contracts/INIT-MK47APP-002-CTR-01/v1/contract.md]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | yes: send 200 recorded | the operator learns that the offer was saved | the service sends a reply while it is stopping |
| **B** | no: close the connection with no reply | nothing is sent during a stop | the operator is not told of an offer that was saved |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: "yes. accept all", replying to the suggested answer: "Yes"
- answered-by: owner
- round: 3
- applies-to: 1
- targets: SDC-07

## Q11 — Unchanged settings and clocks · round 3, 4 of 4

- question: Do you accept assumption ASM-27 (the shop settings and operator name don't change while offers are stored) and assumption ASM-28 (neither clock is reset mid-save)?
- scenario: Both were accepted only by someone acting for the tech lead. Neither can be checked before real use, so each is an assumption to be settled again before release. Context in this spec: requirement REQ-09 (who and when are kept) and spec decision SDC-05 of docs/spec/INIT-MK47APP-002/spec.md. The owner was shown, in one table of four questions, only this: "Do you accept that the shop settings and operator name don't change while offers are stored, and that neither clock is reset mid-save?" with the suggested answer "Yes", and replied "yes. accept all". Nothing else written in this record was shown to them.
- example: The owner accepts that the shop settings and the operator username stay the same while test offers are kept, and that neither clock is reset between the two readings and the commit.
- recommendation: A — Both rest only on how the trial is run. Each has a sign that would show it false, and each is settled again before real shops.
- rests-on: both are bets accepted by someone acting for the tech lead and not by the owner [observed: docs/spec/INIT-MK47APP-002/manifest.yaml]
- options:

| option | text | pros | cons | closes |
|---|---|---|---|---|
| **A** | accept both as risks until release | the spec gate has no assumption left that the owner has not accepted | a stored offer is not tied to a shop record, and a clock reset could keep a late offer | accepted-risk |
| **B** | accept ASM-27 only | the clock risk is looked at again | the way the time limit is taken has to be decided before the build | open |
| **C** | accept ASM-28 only | the settings risk is looked at again | how a stored offer names its shop and operator has to be decided before the build | open |

- raiser: tech-lead
- blocks: true
- kind: assumption
- answer: "yes. accept all", replying to the suggested answer: "Yes"
- answered-by: owner
- round: 3
- applies-to: 1
- targets: ASM-27, ASM-28
- evidence: ASM-27=assumed, ASM-28=assumed
- item-closes: ASM-27=accepted-risk, ASM-28=accepted-risk
