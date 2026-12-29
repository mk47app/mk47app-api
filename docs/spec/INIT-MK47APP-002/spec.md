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
on-behalf-of: kmanoj845
contributors: none
model: claude-sonnet-5-6
---

# Spec: INIT-MK47APP-002, mk47app-api

mk47app-api signs the one test operator in, checks each attempt to record an offer and keeps the offer. It provides
contract CTR-01 (recording an offer), version 1. The repo holds no product code, so the service is built from nothing.
Nothing is deployed, and no operation gives a recorded offer back.

The seven questions of this spec (`questions.md`) were first answered by someone acting for the tech lead, and the
owner has since confirmed those answers. The owner answered four more in person (Q8 to Q11): the two waits, the reply
during a stop, and ASM-27 and ASM-28. The limits the owner accepted are stated where they apply.

## behaviour

"The attempt" is one `POST /api/v1/offers`. Every attempt is handled in this order, and stops at the first step that
answers it:

1. The token. No token, or one that is refused or expired, is answered 401 (`UNAUTHORIZED`).
2. The request rules. A broken rule is answered 422 with `INVALID_REQUEST` alone.
3. A kept offer under the same `attempt_id`. Any different part: 422 with `INVALID_REQUEST` alone. Same parts and
   confirmation true: 200 recorded, nothing written, also after `keep_by` or after the end date. Looking up the kept
   offer waits at most until `keep_by`, or 5 seconds if `keep_by` has passed; then the answer is 503 (SDC-07).
4. The refusals. Every one that applies is returned together, as 422.
5. `keep_by`. A new attempt past it is answered 503.
6. A character the store cannot keep: 503.
7. The write.

- BEH-01 (REQ-01, record a complete offer): a new attempt with all seven parts, the known shop, the confirmation and
  acceptable dates is written as one row and answered 200 recorded. Parts are kept exactly as sent: no trimming, case
  change, Unicode normalisation or length limit. An identical offer under a new `attempt_id` is a separate row.
- BEH-02 (REQ-02, a part is missing): `shop`, `items`, `price_or_discount` or `conditions` that is absent, empty or
  only spaces; `start_date` or `end_date` that is absent or not a real date written `YYYY-MM-DD`; `stock_statements`
  that is absent, empty or holds both values. Each is a `MISSING_PART` with its `part`. Nothing is written.
  "Only spaces" is taken as the contract writes it: the space character. A part holding a tab or a line break is
  stated text and is kept as sent.
- BEH-03 (REQ-11, unknown shop): a stated shop that differs from the configured shop name, ignoring letter case and
  spaces at either end, is `UNKNOWN_SHOP` with part `shop`. Nothing is written.
- BEH-04 (REQ-03, dates that cannot be true): when both dates are real, an end date before the start date is
  `END_BEFORE_START`; a real end date before today in the shop's time zone is `END_DATE_PAST`. Each carries
  `part: end_date`. Both can be returned. An end date of today is accepted.
- BEH-05 (REQ-04, an outcome for every attempt): every `recordOffer` reply, and the 401 of sign-in, carries
  `outcome`, `problems` and `server_time`; a sign-in that succeeds carries `token` and `server_time`. Before a commit,
  the store work of a new attempt gets at most the time left to `keep_by`, except that the lookup of step 3 gets 5
  seconds when `keep_by` has passed; when the time runs out the answer is 503. No reply is sent while an unclear commit
  cannot yet be settled (BEH-06). Once a commit may have kept the offer, none is sent if the caller is gone or the
  handler fails or is cancelled, or if the service stops while the outcome is still unknown; an offer known to be kept
  is answered 200 also during a stop (SDC-07).
  The 10-second bound on the screen is mk47app-console's to keep.
- BEH-06 (REQ-05, all or nothing): the whole offer, confirmation, who and when are written in one transaction, or
  nothing is. A fault known to be before the commit is answered 503 at once. A commit refused by the `keep_by`
  trigger is answered 503. When the commit's outcome is unclear, no reply is sent until the store has said whether
  the offer is there (SDC-07). A character the store cannot keep (U+0000 or an unpaired surrogate) in a part of a new
  attempt that passes every other check is 503 with empty `problems`; the character is never dropped or replaced.
- BEH-07 (REQ-06, one attempt is recorded once): `attempt_id` is unique in the store. Two sendings at once leave one
  row; the one that meets the conflict reads the kept row and is answered as in step 3.
- BEH-08 (REQ-07, agreement): `shop_agreement_confirmed` absent or false is `AGREEMENT_NOT_CONFIRMED`; nothing is
  written. The confirmation is stored with the offer. Dropping it when a part changes is mk47app-console's (solution
  decision SLD-04).
- BEH-09 (REQ-08, only the operator): sign-in succeeds only for the configured username and a password matching the
  configured hash. Anything else, including an unreadable body or a value that cannot be encoded as UTF-8 (an
  unpaired surrogate), is 401, and the reply does not say which was wrong.
  A record request needs a token that is signed with this service's key, unexpired and names the configured
  operator. While no operator is set up, every sign-in and every token is answered 401.
- BEH-10 (REQ-09, who and when): the row holds the operator's configured username and the service's time of writing.
  Refused and failed attempts are not kept.
- BEH-11 (REQ-10, nothing is given back): there is no operation that reads or lists offers or shops. No reply and no
  log line holds a submitted value, a recorded offer, or who recorded it.

## interfaces

### CTR-01 (recording an offer), version 1, provider

The signed contract `contracts/INIT-MK47APP-002-CTR-01/v1/contract.md` and its `openapi.yaml` govern. Nothing here
changes them. Bodies are JSON. `server_time` is the service's UTC time as RFC 3339 with `Z`. A problem carries `part`
only for `MISSING_PART`, `UNKNOWN_SHOP`, `END_BEFORE_START` and `END_DATE_PAST`; on every other problem, among them
`AGREEMENT_NOT_CONFIRMED`, `INVALID_REQUEST` and `UNAUTHORIZED`, the member is absent.

| Operation | Success | Other replies |
|---|---|---|
| `login`, `POST /api/v1/auth/login` | 200 `token`, `server_time` | 401 `outcome: refused`, `UNAUTHORIZED`; 500 with no contract body on an unexpected fault (not listed by the contract) |
| `recordOffer`, `POST /api/v1/offers` | 200 `outcome: recorded`, `problems: []` | 401 `refused`; 422 `refused`; 503 `failed`, `problems: []`; no reply while a commit is unclear |

How a request is read:

- The token is checked by middleware before the body is judged. `/api/v1/auth/login` is the only public path.
- Each body is one declared Pydantic model in `src/models/` with strict types. Offer parts and the confirmation may be
  absent in the model, so that absence reaches the refusals; an explicit `null` is refused. Only `attempt_id` and
  `keep_by` are refused when absent.
- `attempt_id` is a strict string checked for the UUID form (8-4-4-4-12 hex digits, either case) and compared as a
  UUID. `keep_by` is a string checked as an RFC 3339 date-time with an offset.
- `stock_statements` must be an array of the two contract values with none repeated. The values are taken as strict
  strings: a strict enum field would refuse the plain string.
- The body is parsed by the framework's route through Python's `json` parsing, not Pydantic's JSON parser, so an
  unpaired surrogate reaches step 6 and is not turned into 422.
- Every way a body can be rejected (malformed, invalid UTF-8, deep nesting, not an object, empty, a framework HTTP
  error) is answered 422 `INVALID_REQUEST` on offers and 401 on sign-in. Nothing sent is echoed.
- A field the contract does not name is ignored. The contract's `OfferAttempt` schema allows it (no
  `additionalProperties: false`); ignoring it is this spec's reading.
- A missing or wrong `Content-Type` is treated as a body that is not a JSON object. The contract says only that bodies
  are JSON; this is this spec's reading (ASM-29).
- The framework's default 422 is removed from the generated API description.

The repo had no earlier interface (ASM-19). The service's auth context holds the username only: the rule's
`tenant_id` and `role` claims do not exist in this programme.

## data

One table, `offers`, in PostgreSQL 16 in a database with `UTF8` encoding (the service refuses to start otherwise).
Owner: mk47app-api.

| Column | Type | Rule |
|---|---|---|
| `attempt_id` | `uuid` | primary key |
| `shop`, `items`, `price_or_discount`, `conditions` | `text`, not null | exactly as sent; no index, no length limit |
| `start_date`, `end_date` | `date`, not null | |
| `stock_statement` | `varchar`, not null | `while_stock_lasts` or `held_until_end_date` (check constraint) |
| `shop_agreement_confirmed` | `boolean`, not null | true (check constraint) |
| `recorded_by` | `text`, not null | the configured operator username |
| `recorded_at` | `timestamptz`, not null | the service's time of writing |

- "Same parts" for a kept `attempt_id` compares `shop`, `items`, `price_or_discount`, `conditions`, `start_date`,
  `end_date` and `stock_statements` exactly as sent. A date column gives back the same `YYYY-MM-DD` string, and the
  one stored statement is compared as a one-item array.
- A deferred constraint trigger on insert, `offers_keep_by`, enforces `keep_by` (SDC-05).
- Lifetime: until real shops are to be used (PRD data flows). The product does not remove rows. No row is updated.
- No shop table and no operator table. An offer counts as recorded for the known shop because its stated name matched
  it; the words are kept as stated. The shop settings and the operator username stay the same while test offers are
  kept (ASM-27, accepted by the owner, Q11).
- Settings, none with a default in code: `SHOP_NAME`, `SHOP_TIME_ZONE` (IANA name), `JWT_PRIVATE_KEY_PATH`,
  `JWT_PUBLIC_KEY_PATH`, the database URL, and `OPERATOR_USERNAME` with `OPERATOR_PASSWORD_HASH` (SDC-04, SDC-09).
- Migration: the first revision is made with `./scripts/create_postgres_migration.sh` against an empty throwaway
  database, then edited by review to add the trigger and its function, with a matching downgrade. Only a person, or an
  agent the human asks in that session, applies it with `./scripts/run_postgres_migration.sh`. There is no earlier
  data to move.

## decisions

### SDC-01: service set-up (resolves GRI-01)

module-boundary, spec only. The service follows the repo's layered layout: `src/main.py`, `src/app.py`, `configs`,
`logging`, `di`, `infra_services`, `business_services`, `database/postgres`, `models`, `exceptions`, `api/v1`,
`common`. It includes the base classes the dependency injection rule names for business and infra services. Python 3.12, Poetry with a committed lock, FastAPI, Pydantic 2, Uvicorn with `h11`, SQLAlchemy 2 async with
`asyncpg`, Alembic, PyJWT with `cryptography` (which RS256 needs), loguru, injector. Pinned to what this spec's run checked: FastAPI 0.169.1, Starlette 1.11.2,
Pydantic 2.14.4, Uvicorn 0.58.0. `make setup`, `make check` and `make test` are as the tooling rule lays them out. The two
migration scripts the rule names come from a chassis that is not in this repo, so they are written here to that rule.
Rationale: the constitution already sets these.

### SDC-02: the sign-in token (resolves GRI-02)

adr, ADR required, Q1: `docs/specification/adr/adr-0001-service-issues-sign-in-token.md`. mk47app-api signs the token
with RS256 using a private key file and checks it with the matching public key file. Both are supplied by path with no
default; the service refuses to start if either is missing or unusable (including a pair that does not match); the
private key is never committed. The token names the test operator's configured username, never a real person's name,
and lasts 12 hours, after which it is answered 401. The check also confirms that the username is the configured one.
mk47app-api is the issuer for this item, which departs from the repo's rule. The 12 hours is an assumption (ASM-25).

### SDC-03: the offer store (resolves GRI-03)

data-model, spec only, Q2. Each offer is one PostgreSQL row, unique on `attempt_id`, as in § data. Text columns are
unbounded and hold the parts exactly as sent. The agreement confirmation, who and when are in the same row, written
in one transaction. If a new attempt passes every other check but a part holds U+0000 or an unpaired surrogate, the
service checks for this before writing and answers 503 with empty `problems`; nothing is recorded and the character
is never dropped or replaced. The comparison with a kept offer also handles these characters. No ADR.

Known limit, accepted by the owner (Q2): such an offer is never recorded, though every part was stated. It rests on
operators not typing these characters (ASM-26), to be settled again before real shops.

### SDC-04: the test shop and test operator (resolves GRI-04)

data-model, spec only, Q3, as narrowed by SDC-09. The shop's name and time zone, the operator's username and a salted
scrypt hash of the password are service settings with no default in code. A missing, blank or unusable value is
refused at start, except as SDC-09 says. The plain password is never stored, logged or committed.
`scripts/make_password_hash.py` makes the hash and reads the password from a prompt or standard input, never from a
command-line argument. No shop table and no operator table. Real values are not known; tests use test values only. No
ADR.

### SDC-05: keep_by (resolves GRI-03)

interface, spec only, Q5. A constraint trigger on `offers`, `DEFERRABLE INITIALLY DEFERRED`, checks the time while the
transaction commits: it raises with its own error code when `clock_timestamp()` is past the transaction's limit, the
transaction rolls back, and the attempt is answered 503 with empty `problems`. The constraint is never set immediate
and no deferred work follows it. In the write transaction the service reads the database's `clock_timestamp()`
first and its own clock second, and sets the limit, for that transaction only, to the database time plus the time
left to `keep_by`; delay between the two readings only makes the limit earlier. If nothing is left, the answer is
503 and nothing is written. `attempt_id` stays the unique key, and a repeat of a kept attempt is answered 200 even
after its `keep_by`. It is assumed that neither clock is reset between the readings and the commit (ASM-28, accepted
by the owner, Q11). No ADR.

Known limit: a late keep is not impossible. A stall after the trigger has run and before the commit completes can
keep an offer slightly after `keep_by`. It is not covered by the accepted clock risk (ASM-18) or the accepted
lost-reply miss; the owner accepted it as a limit of its own (Q5).

### SDC-06: reading and answering (resolves GRI-05)

interface, spec only, Q6. The token is checked in middleware before the body is judged. The body is one declared
Pydantic model in `src/models/` with strict types. The framework's validation and parsing errors are replaced by
CTR-01's replies, as § interfaces says, in the order § behaviour gives. No submitted value is put in a reply or a
log. ASM-23 (middleware runs before the body is read) was checked; if a test shows otherwise, the question goes back
to the tech lead and the design is not switched silently. No ADR.

### SDC-07: unstated replies and an unclear commit (resolves GRI-06)

interface, spec only, Q7, with the waits and the reply during a stop from Q8, Q9 and Q10.

- A record request with no token is 401. A new attempt both late and wrong is 422.
- A sign-in that cannot complete (an unexpected fault) is answered 500 with no contract body and no internal detail,
  and no password or token is logged. Wrong, missing or unreadable values and an unset operator stay 401. The
  contract does not list the 500.
- Looking up whether an offer is already kept (behaviour step 3, also after a conflict at the write) waits at most
  until `keep_by`, or 5 seconds if `keep_by` has passed. Then the answer is 503 with empty `problems`; nothing from
  that sending is recorded. This limit does not settle an unclear commit (Q8).
- The commit's outcome is unclear when the commit was sent and neither success nor the trigger's own error came back,
  including when no answer at all has come after 5 seconds (Q9). No paper states either 5-second figure.
  The service then asks the store on a new connection: it inserts the same row and never commits it. A uniqueness
  conflict on `attempt_id` means a row is kept: its parts are compared, the same parts give 200, different parts give
  422 `INVALID_REQUEST`. A successful insert, which is rolled back, means nothing was kept: 503 with empty
  `problems`. A timeout or any other error settles nothing.
- Asking is repeated, 1 second apart, with no fixed limit. It stops when the caller is gone or the service is
  stopping, and then, the outcome being unknown, nothing is sent.
- An offer known to be kept (the commit succeeded, or the asking found it) is answered 200 also when the service has
  been told to stop before replying (Q10).
- The caller is gone when the connection's transport reports it is closing;
  Starlette's `request.is_disconnected()` did not report it behind the token middleware.
- Once a commit has been sent and has not been refused, no status may leave the record route that says nothing was
  recorded unless that has been established: after an unclear commit only 200, or 422 or 503 once settled; after a
  successful commit only 200. Otherwise the connection is closed without a status by aborting its transport, taken
  from Uvicorn's request cycle by an outermost ASGI wrapper; this also covers an unexpected exception and
  cancellation. The Uvicorn server class sets a stop signal as shutdown begins, and no graceful-shutdown timeout is
  configured. This relies on Uvicorn's internals (ASM-30), so the version is pinned and ACT-06 proves it.

Known limit, accepted by the owner (Q7): if the store is away for more than 10 seconds, the console reports failure
although the offer may be kept. No ADR.

### SDC-08: how the store is tested (resolves GRI-01)

test-policy, spec only. Tests of the store, the trigger and concurrency run against a real PostgreSQL 16 named by
`TEST_DATABASE_URL`; `make test` fails, and does not skip, without it. Each run builds its schema in a throwaway
database from the ORM metadata, where the trigger's statements are attached to the table, so no migration is applied
by an agent. That does not prove the revision itself: a test reads the revision for the trigger and its downgrade,
and the revision is applied only by a person, or with the human's permission in that session, who then runs the same
tests against the migrated database before the trial of the two repos. Rationale: stays within the repo's migration
rule.

### SDC-09: before a test operator is set up (resolves GRI-04)

interface, spec only, Q4. The operator counts as not set up only when both the username and the password hash are
absent or blank. Then the service starts, every sign-in and every token is answered 401, nothing is recorded, and a
WARNING names the two settings, never a value. Only one of the two supplied, or a hash that cannot be read, is refused
at start with an error naming the setting, never its value. The shop's name, time zone and the key files stay
required at start. A well-formed hash of another password answers 401 at sign-in.

The PRD says every attempt is refused with MSG-07 (this person cannot record an offer) until the operator is set up.
This is read as covering attempts that reach a running service: a service that refuses to start records nothing and
sends no MSG-07. The owner confirmed this and accepted that limit (Q4).

## acceptance-tests

| Id | REQ | Given / when / then | Proof |
|---|---|---|---|
| ACT-01 | REQ-01 | Given a signed-in operator / when a complete attempt is sent, with non-English, spaced, multi-line and very long parts / then 200 recorded and the row holds each part exactly | integration |
| ACT-02 | REQ-02 | Given each part absent, empty, only spaces, a date that is not real, no or both statements / when sent / then 422 `MISSING_PART` naming each, no row; a `null` or wrong type is `INVALID_REQUEST` alone | unit |
| ACT-03 | REQ-11 | Given a configured shop / when another name is sent / then `UNKNOWN_SHOP`; the same name in other case and with end spaces is accepted | unit |
| ACT-04 | REQ-03 | Given a shop time zone and a fixed clock around midnight there / when the end date is before the start, yesterday, or today / then `END_BEFORE_START`, `END_DATE_PAST`, accepted | unit |
| ACT-05 | REQ-04 | Given malformed, invalid UTF-8, deeply nested, non-object and empty bodies, and a missing or wrong Content-Type, sent over HTTP / when the token is good / then 422 `INVALID_REQUEST` (401 on sign-in) in the contract's shape, never 500 or a framework reply, nothing echoed; a write held past `keep_by` before commit ends as 503; a lookup of a kept offer held past `keep_by`, or for 5 seconds when `keep_by` has passed, ends as 503 | integration |
| ACT-06 | REQ-05 | Given a real PostgreSQL / when the commit is held past the limit, when the connection is lost around a commit that did and did not keep, when the store stays away, when the handler raises or is cancelled, before and after a successful commit, when a commit gives no answer, when the caller goes away, when the service stops before and after the offer is known to be kept, and when the database encoding is not UTF8 at start / then the service refuses to start; 503 and no row; 200 or 503 as settled; no bytes at all while unsettled; asking starts after 5 seconds without an answer to the commit; a kept offer is answered 200 during a stop; the asking insert leaves no row; U+0000 and a surrogate give 503 and no row | integration |
| ACT-07 | REQ-06 | Given a kept attempt / when it is repeated after its `keep_by` and after its end date, and when two sendings arrive together / then 200 and one row; a different part, also one holding U+0000 or an unpaired surrogate, is `INVALID_REQUEST` | integration |
| ACT-08 | REQ-08 | Given no token, a bad, expired or other-operator token, wrong sign-in values, and no operator set up (both absent, both blank, an earlier token), and a sign-in value with an unpaired surrogate / when asked / then 401 and no row; a refused token with a bad body is 401 and a good token with the same body is 422 | integration |
| ACT-09 | REQ-09 | Given a recorded offer / then the row has the configured username and the time; refused and failed attempts leave no row | integration |
| ACT-10 | REQ-10 | Given the running app / when its routes, replies and captured logs are inspected / then only the two operations exist, the generated description has no default 422, and no submitted value, password or token appears, except the `token` that the 200 sign-in reply carries | unit |
| ACT-11 | REQ-07 | Given the confirmation absent or false / when sent / then `AGREEMENT_NOT_CONFIRMED`, no row; `null` or a non-boolean is `INVALID_REQUEST` | unit |
| ACT-12 | REQ-05 | Given clocks of service and database set apart, and an attempt held past its `keep_by` / when it commits / then it is not kept, and an attempt in time is kept | integration |
| ACT-13 | REQ-08 | Given a missing, blank or unusable shop setting or key file, a missing or blank database URL, only one operator value, or an unreadable hash / when the service starts / then it refuses, naming the setting and never its value | unit |

## waves

**Wave 1, the service and sign-in.** TSK-W1-01 sets the service up. TSK-W1-02 adds the settings, the start-up
refusals and the password hash script. TSK-W1-03 adds sign-in, the token and its check. It proves who may call
(REQ-08) before anything can be written.

**Wave 2, recording.** TSK-W2-01 adds the table, trigger, repository and migration revision. TSK-W2-02 adds the
record route, the request rules and the refusals. TSK-W2-03 adds `keep_by`, once per attempt and the unclear commit.
TSK-W2-04 adds the live verify script and the documents. The wave provides CTR-01 version 1.

Needs from a person: a PostgreSQL 16 image and a throwaway database for tests; applying the migration before the
trial; the shop's name and time zone, the operator's values and the key files for the trial.

## manifest

```json
{
  "prd": "INIT-MK47APP-002",
  "grounding": "docs/grounding/INIT-MK47APP-002/report.md",
  "round": 3,
  "sources": [
    {"artifact": "grounding-report", "repo": "mk47app/mk47app-api", "path": "docs/grounding/INIT-MK47APP-002/report.md", "commit": "14ee87b353eeb330293e5cfb2cd14b59d849b445", "status": "unsigned"},
    {"artifact": "solution", "repo": "mk47app/mk47app-design", "path": "docs/solution/INIT-MK47APP-002.md", "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d", "status": "signed"},
    {"artifact": "contract", "repo": "mk47app/mk47app-api", "path": "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md", "commit": "c0a2b9c33ef387439ce8fc8766657e41c33c1664", "status": "signed"}
  ],
  "callouts": [
    {"source": "grounding-report", "what": "the grounding report is on this lane's branch, not the integration branch", "effect": "it is signed with this spec"},
    {"source": "spec-decisions", "what": "a stall after the keep_by trigger and before the commit completes can keep an offer slightly late (SDC-05)", "effect": "a limit the owner accepted (question Q5); it is not covered by ASM-18 or the lost-reply miss"},
    {"source": "spec-decisions", "what": "if the store is away past 10 seconds the console reports failure though the offer may be kept (SDC-07)", "effect": "a limit the owner accepted (question Q7)"},
    {"source": "prd", "what": "the PRD line on MSG-07 before an operator is set up is read as covering attempts that reach a running service (SDC-09)", "effect": "the owner confirmed it (question Q4): a service that refuses to start sends no MSG-07"},
    {"source": "spec-decisions", "what": "a complete offer holding U+0000 or an unpaired surrogate is never recorded (SDC-03)", "effect": "a limit the owner accepted (question Q2); settle before real shops (ASM-26)"},
    {"source": "assumption", "ref": "ASM-27", "what": "the shop settings and the operator username are assumed to stay the same while test offers are kept; accepted by the owner (question Q11)", "effect": "if false, a stored offer has to be tied to a shop and operator record"},
    {"source": "assumption", "ref": "ASM-28", "what": "neither clock is assumed to be reset between the two readings and the commit; accepted by the owner (question Q11)", "effect": "if false, the time limit has to be taken another way"},
    {"source": "assumption", "ref": "ASM-29", "what": "nobody has checked that mk47app-console sends Content-Type application/json and no field CTR-01 does not name; handed to the plan", "effect": "if false, a request from the console is refused as invalid, or a field it sends is silently ignored"},
    {"source": "spec-decisions", "what": "the migration revision is not applied by an agent (SDC-08)", "effect": "a person applies it, or gives permission, before the trial"},
    {"source": "spec-decisions", "what": "a part holding only tabs or line breaks is not a missing part: the contract's 'only spaces' is taken as written", "effect": "a limit the owner accepted (question Q6): such a part is kept as sent"},
    {"source": "author", "what": "the round 1 run checked ASM-22, ASM-23, ASM-24 and ASM-30 itself in throwaway local set-ups (PostgreSQL 16.16 in a container it started and removed; FastAPI 0.169.1, Starlette 1.11.2, Pydantic 2.14.4, Uvicorn 0.58.0 with h11), with the scripts not kept in the repo", "effect": "tests ACT-05, ACT-06 and ACT-08 repeat the checks in the repo"},
    {"source": "author", "what": "the round 1 run revised an uncommitted draft of the spec, work-manifest and ADR by an earlier writer, whose own run had read a file outside the read scope; it read its inputs itself, did not open that file, and took the integration branch from .github/prayog/policy.json and the source commits from prayog upstream", "effect": "the read list is that of the round 1 and round 2 runs, not of the earlier writer"},
    {"source": "author", "what": "the runs of all three rounds had the bot team's rules file (CLAUDE.md above the repos), the user's global instructions and memory index, and the launching session's task message in context; they are outside the read scope and so are not in the read list", "effect": "no content of this paper rests on them beyond what the recorded answers say"},
    {"source": "author", "what": "round 2 corrected the findings of the first spec review; the last sentence of the review record below dates from before the revised test cases", "effect": "the owner's date comment is applied: BEH-02 refuses any date not written YYYY-MM-DD, and TCS-012, TCS-072 and TCS-073 test it"},
    {"source": "spec-decisions", "what": "the lookup of a kept offer and a commit with no answer are each bounded by 5 seconds, as SDC-07 says; no paper states either figure", "effect": "the owner accepted them (questions Q8 and Q9) after being told so"},
    {"source": "author", "what": "round 3 records the owner's answers Q8 to Q11 and applies the second spec review; the owner's reply, 'yes. accept all', to a table of four questions with a suggested answer each, reached this run in the launching session's task message and the owner's words copied to it", "effect": "the other options written in questions.md for Q8 to Q11 were not shown to the owner"},
    {"source": "author", "what": "test-cases.md is not changed by this step and does not yet test the two waits, the 200 during a stop or a kept attempt_id sent with U+0000 or an unpaired surrogate", "effect": "/write-tests revises it next"}
  ],
  "read": [
    "docs/grounding/INIT-MK47APP-002/report.md",
    "docs/grounding/INIT-MK47APP-002/solution.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/contract.md",
    "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
    "docs/spec/INIT-MK47APP-002/questions.md",
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/specification/adr/adr-0001-service-issues-sign-in-token.md",
    ".harness/profile.yaml",
    ".github/workflows/prayog.yml",
    ".github/prayog/policy.json",
    ".gitmodules",
    "constitution/architecture.mdc",
    "constitution/python-tooling.mdc",
    "constitution/database-migrations.mdc",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/repository-pattern.mdc",
    "constitution/logging-loguru.mdc",
    "constitution/infra-services.mdc",
    "constitution/dependency-injection.mdc",
    "constitution/testing-verify-flows.mdc",
    "constitution/pydantic-schemas.mdc",
    "constitution/strong-typing.mdc",
    "constitution/spec-driven-development.mdc",
    "constitution/python-imports.mdc",
    "constitution/code-guidelines-index.mdc",
    ".claude/skills/write-spec/SKILL.md",
    ".claude/skills/write-spec/references/adr.md",
    ".claude/skills/write-spec/references/spec-schema.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/manifest-core.md",
    "prayog-skills/references/ids.md",
    "prayog-skills/delivery-contract.yaml",
    "prayog-skills/delivery-contract.lock.json",
    "prayog-skills/references/escalation.md",
    "docs/spec/INIT-MK47APP-002/review.md",
    "docs/spec/INIT-MK47APP-002/decisions.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md"
  ],
  "behaviour": [
    {"id": "BEH-01", "req": "REQ-01"},
    {"id": "BEH-02", "req": "REQ-02"},
    {"id": "BEH-03", "req": "REQ-11"},
    {"id": "BEH-04", "req": "REQ-03"},
    {"id": "BEH-05", "req": "REQ-04"},
    {"id": "BEH-06", "req": "REQ-05"},
    {"id": "BEH-07", "req": "REQ-06"},
    {"id": "BEH-08", "req": "REQ-07"},
    {"id": "BEH-09", "req": "REQ-08"},
    {"id": "BEH-10", "req": "REQ-09"},
    {"id": "BEH-11", "req": "REQ-10"}
  ],
  "acceptance": [
    {"id": "ACT-01", "req": "REQ-01", "proof": "integration"},
    {"id": "ACT-02", "req": "REQ-02", "proof": "unit"},
    {"id": "ACT-03", "req": "REQ-11", "proof": "unit"},
    {"id": "ACT-04", "req": "REQ-03", "proof": "unit"},
    {"id": "ACT-05", "req": "REQ-04", "proof": "integration"},
    {"id": "ACT-06", "req": "REQ-05", "proof": "integration"},
    {"id": "ACT-07", "req": "REQ-06", "proof": "integration"},
    {"id": "ACT-08", "req": "REQ-08", "proof": "integration"},
    {"id": "ACT-09", "req": "REQ-09", "proof": "integration"},
    {"id": "ACT-10", "req": "REQ-10", "proof": "unit"},
    {"id": "ACT-11", "req": "REQ-07", "proof": "unit"},
    {"id": "ACT-12", "req": "REQ-05", "proof": "integration"},
    {"id": "ACT-13", "req": "REQ-08", "proof": "unit"}
  ],
  "interfaces": [
    {"ctr": "CTR-01", "role": "provider", "operation": "login"},
    {"ctr": "CTR-01", "role": "provider", "operation": "recordOffer"}
  ],
  "decisions": [
    {"id": "SDC-01", "kind": "module-boundary", "disposition": "spec-only", "refs": ["REQ-01"], "resolves": ["GRI-01"], "decision": "Set the service up in the repo's layered layout with Python 3.12, Poetry, FastAPI, SQLAlchemy async with asyncpg, Alembic, make setup, check and test, and the two migration scripts written here", "rationale": "the constitution sets these"},
    {"id": "SDC-02", "kind": "adr", "disposition": "adr-required", "refs": ["CTR-01", "REQ-08", "REQ-09"], "resolves": ["GRI-02"], "decision": "RS256 token signed with a private key file and checked with the public key file, both by path with no default; names the configured operator username; lasts 12 hours; this service is the issuer", "adr": "docs/specification/adr/adr-0001-service-issues-sign-in-token.md", "q": "Q1"},
    {"id": "SDC-03", "kind": "data-model", "disposition": "spec-only", "refs": ["CTR-01", "REQ-01", "REQ-05", "REQ-06", "REQ-09"], "resolves": ["GRI-03"], "decision": "One PostgreSQL row per offer, unique on attempt_id, unbounded text parts kept exactly, date columns, one transaction; a part with U+0000 or an unpaired surrogate on an otherwise good new attempt is 503 with nothing recorded", "rationale": "answer to Q2: the plainest store, readable as it is", "q": "Q2"},
    {"id": "SDC-04", "kind": "data-model", "disposition": "spec-only", "refs": ["CTR-01", "REQ-03", "REQ-08", "REQ-11"], "resolves": ["GRI-04"], "decision": "Shop name, time zone, operator username and salted scrypt password hash are settings with no default; missing, blank or unusable is refused at start except as SDC-09 says; no shop or operator table", "rationale": "answer to Q3: nothing to seed and no readable password", "q": "Q3"},
    {"id": "SDC-05", "kind": "interface", "disposition": "spec-only", "refs": ["CTR-01", "REQ-05", "REQ-06"], "resolves": ["GRI-03"], "decision": "An initially deferred constraint trigger rolls the commit back when clock_timestamp() is past a limit set on the database clock from the time left to keep_by; answered 503", "rationale": "answer to Q5: the check is part of the commit", "q": "Q5"},
    {"id": "SDC-06", "kind": "interface", "disposition": "spec-only", "refs": ["CTR-01", "REQ-02", "REQ-07", "REQ-10"], "resolves": ["GRI-05"], "decision": "Token checked in middleware before the body is judged; one strict declared Pydantic model per body; framework errors replaced by the contract's replies", "rationale": "answer to Q6: the contract's order and the repo's rules", "q": "Q6"},
    {"id": "SDC-07", "kind": "interface", "disposition": "spec-only", "refs": ["CTR-01", "REQ-05", "REQ-08"], "resolves": ["GRI-06"], "decision": "Sign-in fault is 500 with no contract body; after an unclear commit nothing is sent until a never-committed second insert settles whether the offer is kept; a lookup of a kept offer waits until keep_by, or 5 seconds if it has passed, then 503; a commit with no answer after 5 seconds is unclear; an offer known to be kept is answered 200 also during a stop; once a commit may have kept the offer, no status saying otherwise is sent, and the connection is aborted without a status when the caller is gone, the handler fails, or the service stops while the outcome is unknown", "rationale": "answers to Q7, Q8, Q9 and Q10: every reply sent stays true to the contract", "q": "Q7"},
    {"id": "SDC-08", "kind": "test-policy", "disposition": "spec-only", "refs": ["REQ-05", "REQ-06"], "resolves": ["GRI-01"], "decision": "Store tests run on a real throwaway PostgreSQL with schema built from ORM metadata, failing without it; no agent applies a migration", "rationale": "stays within the repo's migration rule"},
    {"id": "SDC-09", "kind": "interface", "disposition": "spec-only", "refs": ["CTR-01", "REQ-08"], "resolves": ["GRI-04"], "decision": "The operator is not set up only when username and hash are both absent or blank: the service starts, answers 401 and warns; one value alone or an unreadable hash is refused at start", "rationale": "answer to Q4: meets the PRD's refusal while a half-done set-up fails fast", "q": "Q4"}
  ],
  "traces": [
    {"req": "REQ-01", "behaviour": ["BEH-01"], "tasks": ["TSK-W1-01", "TSK-W2-01", "TSK-W2-02"], "acceptance": ["ACT-01"]},
    {"req": "REQ-02", "behaviour": ["BEH-02"], "tasks": ["TSK-W2-02"], "acceptance": ["ACT-02"]},
    {"req": "REQ-11", "behaviour": ["BEH-03"], "tasks": ["TSK-W1-02", "TSK-W2-02"], "acceptance": ["ACT-03"]},
    {"req": "REQ-03", "behaviour": ["BEH-04"], "tasks": ["TSK-W2-02"], "acceptance": ["ACT-04"]},
    {"req": "REQ-04", "behaviour": ["BEH-05"], "tasks": ["TSK-W2-02", "TSK-W2-03"], "acceptance": ["ACT-05"]},
    {"req": "REQ-05", "behaviour": ["BEH-06"], "tasks": ["TSK-W2-01", "TSK-W2-03"], "acceptance": ["ACT-06", "ACT-12"]},
    {"req": "REQ-06", "behaviour": ["BEH-07"], "tasks": ["TSK-W2-03"], "acceptance": ["ACT-07"]},
    {"req": "REQ-07", "behaviour": ["BEH-08"], "tasks": ["TSK-W2-02"], "acceptance": ["ACT-11"]},
    {"req": "REQ-08", "behaviour": ["BEH-09"], "tasks": ["TSK-W1-02", "TSK-W1-03", "TSK-W2-03"], "acceptance": ["ACT-08", "ACT-13"]},
    {"req": "REQ-09", "behaviour": ["BEH-10"], "tasks": ["TSK-W2-01", "TSK-W2-02"], "acceptance": ["ACT-09"]},
    {"req": "REQ-10", "behaviour": ["BEH-11"], "tasks": ["TSK-W2-02", "TSK-W2-04"], "acceptance": ["ACT-10"]}
  ],
  "review": {"cycle": 1, "status": "resolved", "entries": [], "comments": "The sweep found nothing open. The owner's words: 'I confirm the seven API answers and accept the listed limits. I have reviewed the API spec; comment: refuse dates not in the contract's format, and test it.' The comment is not yet applied to the spec or the test cases."},
  "handoff": {"stage": "write-spec", "outcome": "pass"}
}
```
