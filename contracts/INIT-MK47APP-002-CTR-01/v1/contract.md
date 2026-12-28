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
on-behalf-of: kmanoj845
model: claude-sonnet-5-6
---

# Contract INIT-MK47APP-002-CTR-01 v1 — recording an offer

## summary

Version 1 is what mk47app-api promises mk47app-console: sign the test operator in, and make one attempt to record an offer, answered as recorded, refused with each thing wrong, or failed. It serves requirements REQ-01 to REQ-11. The machine-readable spec is `openapi.yaml` beside this file.

No operation lists shops or reads an offer back, and no reply carries an offer's parts, who recorded it or when (requirement REQ-10).

## operations

| Operation | Call | Input | Output | When |
|---|---|---|---|---|
| login | `POST /api/v1/auth/login` | `username`, `password` | 200 with `token` and `server_time`, or 401 | the operator signs in |
| recordOffer | `POST /api/v1/offers`, `Authorization: Bearer <token>` | `attempt_id`, `keep_by`, the offer's parts, `shop_agreement_confirmed` | 200 recorded, 422 refused, 401 token refused or expired, 503 failed; each with `outcome`, `problems`, `server_time` | the operator asks to record |

Bodies are JSON.

Rules of an attempt:

- **Order of answers.** A refused or expired token is answered 401. Next, a request that breaks this contract's rules for what is sent is answered 422 `INVALID_REQUEST`. Next, a repeat of a kept attempt is answered 200. Next, the other refusals are answered 422. A new attempt that passes all of these and is past `keep_by` is answered 503.
- **One attempt, one record.** A repeat of an attempt already kept (same `attempt_id` and parts, confirmation true) is answered 200 recorded and records nothing more (requirement REQ-06), also when it arrives after its own `keep_by` or after the end date has passed. A change to any part, a new confirmation, or another record after a recorded outcome takes a new `attempt_id`.
- **Request rules.** `INVALID_REQUEST` answers: a body that is not a JSON object; `attempt_id` or `keep_by` absent or not in its format; a value of the wrong type, `null` included; a stock statement outside the two, or one of them repeated; and an `attempt_id` under which an offer with any different part is already kept (parts compared exactly as sent). It is the only problem in the reply, with no `part`. A sign-in body that is not JSON, or a `username` or `password` that is not a string, is answered 401 as a wrong or missing value.
- **Latest time.** mk47app-api keeps nothing after `keep_by`. `keep_by` belongs to one sending: a repeat carries a new one. The consumer works it out from `server_time` in the latest reply plus the time it has measured since. In the signed solution it is 8 seconds after the operator asks, and the consumer reports failure when no reply has arrived at 10 seconds.
- **All or nothing.** A reply other than 200 means nothing from that sending was recorded; an offer kept earlier under the same `attempt_id` stays as it was. No reply at all does not say whether the offer was kept (see callouts).
- **Shop.** The name is matched to the known shop ignoring letter case and spaces at either end. The matching only decides which shop is meant; the parts are kept exactly as stated. An identical offer sent as a new attempt is recorded as a separate offer.

## fields

| Field | In | Type | Required | Example | Constraint | Values |
|---|---|---|---|---|---|---|
| `login.username` | request | string | required | `test-operator` | a made-up test identity, never a real person's name |  |
| `login.password` | request | string | required | `example-password` | set up in advance for the one test operator |  |
| `login.token` | response | string | required | `example-token` | signed; sent back as a Bearer token; the consumer does not read its content |  |
| `login.server_time` | response | string | required | `2027-01-04T10:00:00Z` | RFC 3339 date-time |  |
| `login.outcome` | response | string | required | `refused` | in the 401 reply only | `refused` (closed) |
| `login.problems` | response | array | required | `[{"code": "UNAUTHORIZED"}]` | in the 401 reply only |  |
| `login.problems.code` | response | string | required | `UNAUTHORIZED` | in the 401 reply only | `UNAUTHORIZED` (closed) |
| `recordOffer.authorization` | request | string | required | `Bearer example-token` | HTTP Authorization header: Bearer followed by the sign-in token |  |
| `recordOffer.attempt_id` | request | string | required | `3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d` | UUID, created by the consumer; absent or not a UUID is INVALID_REQUEST |  |
| `recordOffer.keep_by` | request | string | required | `2027-01-04T10:00:38Z` | RFC 3339 date-time on mk47app-api's clock; absent or not one is INVALID_REQUEST |  |
| `recordOffer.shop` | request | string | required | `Test Shop` | the shop's name; matched ignoring letter case and spaces at either end; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST |  |
| `recordOffer.items` | request | string | required | `Basmati rice, 5 kg bag` | kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length |  |
| `recordOffer.price_or_discount` | request | string | required | `10% off` | kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length |  |
| `recordOffer.conditions` | request | string | required | `No other conditions` | kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length |  |
| `recordOffer.start_date` | request | string | required | `2027-01-05` | a real date, YYYY-MM-DD; absent or any other string counts as not stated; not a string is INVALID_REQUEST |  |
| `recordOffer.end_date` | request | string | required | `2027-01-12` | a real date, YYYY-MM-DD; absent or any other string counts as not stated; not a string is INVALID_REQUEST; not before start_date and not before today where the shop is |  |
| `recordOffer.stock_statements` | request | array | required | `["while_stock_lasts"]` | exactly one value; absent, none or both is a missing part; not an array, another value or a repeated value is INVALID_REQUEST | `while_stock_lasts`, `held_until_end_date` (closed) |
| `recordOffer.shop_agreement_confirmed` | request | boolean | required | `true` | must be true to record; absent or false is AGREEMENT_NOT_CONFIRMED; not a boolean is INVALID_REQUEST |  |
| `recordOffer.outcome` | response | string | required | `recorded` |  | `recorded`, `refused`, `failed` (closed) |
| `recordOffer.problems` | response | array | required | `[]` | every thing wrong; empty when recorded or failed |  |
| `recordOffer.problems.code` | response | string | required | `MISSING_PART` | present on each problem | `MISSING_PART`, `UNKNOWN_SHOP`, `END_BEFORE_START`, `END_DATE_PAST`, `AGREEMENT_NOT_CONFIRMED`, `INVALID_REQUEST`, `UNAUTHORIZED` (closed) |
| `recordOffer.problems.part` | response | string | optional | `conditions` | present for MISSING_PART, UNKNOWN_SHOP, END_BEFORE_START and END_DATE_PAST; absent otherwise | `shop`, `items`, `price_or_discount`, `conditions`, `start_date`, `end_date`, `stock_statements` (closed) |
| `recordOffer.server_time` | response | string | required | `2027-01-04T10:00:31Z` | RFC 3339 date-time |  |

## errors

| Operation | Status | Code | When | Body | What the consumer does |
|---|---|---|---|---|---|
| login | 401 | UNAUTHORIZED | the username or password is wrong or missing; the reply does not say which | `outcome`, `problems`, `server_time` | show that this person cannot record an offer (MSG-07) |
| recordOffer | 401 | UNAUTHORIZED | the token is refused or expired; nothing recorded | `outcome`, `problems`, `server_time` | show MSG-07 and have the operator sign in again |
| recordOffer | 422 | MISSING_PART | a required part is absent, empty or only spaces, a date is not a real date, or neither or both stock statements are sent | `outcome`, `problems`, `server_time` | show MSG-02 naming each part in `part` |
| recordOffer | 422 | UNKNOWN_SHOP | the stated shop is not the known shop | `outcome`, `problems`, `server_time` | show MSG-08 |
| recordOffer | 422 | END_BEFORE_START | the end date is before the start date | `outcome`, `problems`, `server_time` | show MSG-03, saying the end date is before the start date |
| recordOffer | 422 | END_DATE_PAST | the end date is already past by the local date where the shop is | `outcome`, `problems`, `server_time` | show MSG-03, saying the end date is already past |
| recordOffer | 422 | AGREEMENT_NOT_CONFIRMED | shop_agreement_confirmed is absent or false | `outcome`, `problems`, `server_time` | show MSG-06 |
| recordOffer | 422 | INVALID_REQUEST | the request breaks this contract's rules for what is sent (see Request rules); nothing from that sending is recorded | `outcome`, `problems`, `server_time` | show MSG-05; the fault is in the request, so do not send it again unchanged |
| recordOffer | 503 | failed (no code) | the attempt cannot be completed, including a new attempt past keep_by; nothing from that sending is recorded, and an offer kept earlier stays | `outcome`, `problems`, `server_time` | show MSG-05; a repeat with nothing changed keeps attempt_id and carries a new keep_by |

Several problems can come in one 422 reply; the consumer shows a message for each.

## examples

Each pair is in `openapi.yaml` under the same name. A replay needs the set-up username, password and shop name, a token from `login`, and `keep_by` and dates that are current on mk47app-api's clock.

### Signed in (`signed_in`)

`POST /api/v1/auth/login` -> `200`

```json
{"username": "test-operator", "password": "example-password"}
```

```json
{"token": "example-token", "server_time": "2027-01-04T10:00:00Z"}
```

### Sign-in refused (`refused`)

`POST /api/v1/auth/login` -> `401`

```json
{"username": "test-operator", "password": "wrong-password"}
```

```json
{"outcome": "refused", "problems": [{"code": "UNAUTHORIZED"}], "server_time": "2027-01-04T10:00:00Z"}
```

### Recorded (`recorded`)

`POST /api/v1/offers` -> `200`

```json
{"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "recorded", "problems": [], "server_time": "2027-01-04T10:00:31Z"}
```

### Repeat of a kept attempt (`repeat`)

`POST /api/v1/offers` -> `200`

```json
{"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d", "keep_by": "2027-01-04T10:01:08Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "recorded", "problems": [], "server_time": "2027-01-04T10:01:01Z"}
```

### Late repeat of a kept attempt (`late_repeat`)

The first sending of `recorded`, sent again after its `keep_by`.

`POST /api/v1/offers` -> `200`

```json
{"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "recorded", "problems": [], "server_time": "2027-01-04T10:01:01Z"}
```

### Broken rule: a different offer under a kept attempt_id (`invalid_request`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d", "keep_by": "2027-01-04T10:01:08Z", "shop": "Test Shop", "items": "Basmati rice, 10 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "INVALID_REQUEST"}], "server_time": "2027-01-04T10:01:01Z"}
```

### Missing parts (`missing_part`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "0a1b2c3d-1111-4222-8333-444455556666", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": [], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "MISSING_PART", "part": "conditions"}, {"code": "MISSING_PART", "part": "stock_statements"}], "server_time": "2027-01-04T10:00:31Z"}
```

### Unknown shop (`unknown_shop`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "1b2c3d4e-2222-4333-8444-555566667777", "keep_by": "2027-01-04T10:00:38Z", "shop": "Another Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "UNKNOWN_SHOP", "part": "shop"}], "server_time": "2027-01-04T10:00:31Z"}
```

### End date before start date (`end_before_start`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "2c3d4e5f-3333-4444-8555-666677778888", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-12", "end_date": "2027-01-05", "stock_statements": ["held_until_end_date"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "END_BEFORE_START", "part": "end_date"}], "server_time": "2027-01-04T10:00:31Z"}
```

### End date past (`end_date_past`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "3d4e5f60-4444-4555-8666-777788889999", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2026-12-01", "end_date": "2026-12-10", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "END_DATE_PAST", "part": "end_date"}], "server_time": "2027-01-04T10:00:31Z"}
```

### Agreement not confirmed (`agreement_not_confirmed`)

`POST /api/v1/offers` -> `422`

```json
{"attempt_id": "4e5f6071-5555-4666-8777-88889999aaaa", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": false}
```

```json
{"outcome": "refused", "problems": [{"code": "AGREEMENT_NOT_CONFIRMED"}], "server_time": "2027-01-04T10:00:31Z"}
```

### Token refused or expired (the request carries a token that is no longer accepted) (`token_refused`)

`POST /api/v1/offers` -> `401`

```json
{"attempt_id": "5f607182-6666-4777-8888-9999aaaabbbb", "keep_by": "2027-01-04T10:00:38Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "refused", "problems": [{"code": "UNAUTHORIZED"}], "server_time": "2027-01-04T10:00:31Z"}
```

### Failed: arrived past keep_by (`failed`)

`POST /api/v1/offers` -> `503`

```json
{"attempt_id": "60718293-7777-4888-8999-aaaabbbbcccc", "keep_by": "2027-01-04T09:59:00Z", "shop": "Test Shop", "items": "Basmati rice, 5 kg bag", "price_or_discount": "10% off", "conditions": "No other conditions", "start_date": "2027-01-05", "end_date": "2027-01-12", "stock_statements": ["while_stock_lasts"], "shop_agreement_confirmed": true}
```

```json
{"outcome": "failed", "problems": [], "server_time": "2027-01-04T10:00:31Z"}
```

## compatibility

Version 1 is the first version of this interface: there is no previous version to compare with. It is an extension and not breaking, as the signed solution says.

## callouts

- the solution and questions Q1 to Q4 do not name the problem codes other than UNAUTHORIZED (INVALID_REQUEST comes from question Q5), the values of part, the outcome of a 401 reply (written as refused), or the format of attempt_id (written as UUID), dates and times: these are the author's wire choices; the consumer's fit answer (Q4) listed the things wrong in words, not as codes.
- the consumer's first fit answer (Q4) was given on a list of problems without INVALID_REQUEST; the owner answered the renewed fit question (Q6) with 'A' (fits), relayed by the coordinator, after being shown a shorter plain-language version of the question, not the recorded body: the fit sign-off covers the INVALID_REQUEST refusal and the late repeat as that shorter version described them, not the author's readings listed below.
- read from the solution's sentence that a repeat of a kept attempt is answered as recorded: it also comes before the date refusals: a repeat after the end date has passed is answered recorded.
- details of question Q5's answer are the author's reading: a repeated stock statement is outside the rules, parts are compared exactly as sent, and INVALID_REQUEST comes before the other 422 problems and before a repeat: for the review to check. That null is a value of the wrong type is no longer a reading: the owner confirmed it (decision packet Q2).
- a sign-in body that is not JSON, or a value that is not a string, is read as the wrong or missing value of question Q2: answered 401; for the review to check.
- Q3 settles that a shop of only spaces is a missing part; this version reads items, price_or_discount and conditions the same way: an author's reading of requirement REQ-02, for the review to check.
- the preloaded test shop has no stated name: the shop name in the examples (Test Shop) is illustrative; a replay needs the name that is preloaded.
- no one is named to set up the test operator, and its username and password are not set: the sign-in values in the examples are made up; a replay needs the values that are set up.
- requirement REQ-05 is not met when an offer is kept in time and the reply does not reach the operator's screen; the owner accepted this miss for this item (solution question log Q5): a consumer that reports failure for a missing reply can be wrong; a repeat with nothing changed is answered as recorded.
- nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this for this item only until release: if false, an offer can be refused in time or kept after the operator was told it failed.
- the consumer mk47app-console has no application code yet: no call site could be read; the fields rest on the solution and on the consumer's fit answers (Q4, Q6).
- this run had the bot team's rules file, CLAUDE.md in the folder above the repos, and messages from the coordinator session in context; they are outside the read scope and so are not in the read list: the content rests on them only through the recorded answers to questions Q5 and Q6.

## manifest

```json
{
  "item": "INIT-MK47APP-002",
  "contract": "CTR-01",
  "api": "mk47app-api",
  "version": 1,
  "type": "api",
  "provider": "mk47app-api",
  "consumers": [
    "mk47app-console"
  ],
  "sources": [
    {
      "artifact": "solution",
      "repo": "mk47app/mk47app-design",
      "path": "docs/solution/INIT-MK47APP-002.md",
      "commit": "650a00a72bcbde59b85066c8a7cf5f96b482742d",
      "status": "signed"
    },
    {
      "artifact": "prd",
      "repo": "mk47app/mk47app-meta",
      "path": "docs/prd/INIT-MK47APP-002.md",
      "commit": "fafcc55302955ca25a6f3ae30084f20f0962225c",
      "status": "signed"
    }
  ],
  "callouts": [
    {
      "source": "author",
      "what": "the solution and questions Q1 to Q4 do not name the problem codes other than UNAUTHORIZED (INVALID_REQUEST comes from question Q5), the values of part, the outcome of a 401 reply (written as refused), or the format of attempt_id (written as UUID), dates and times",
      "effect": "these are the author's wire choices; the consumer's fit answers (Q4, Q6) listed the things wrong in words, not as codes"
    },
    {
      "source": "contract-questions",
      "what": "the consumer's first fit answer (Q4) was given on a list of problems without INVALID_REQUEST; the owner answered the renewed fit question (Q6) with 'A' (fits), relayed by the coordinator, after being shown a shorter plain-language version of the question, not the recorded body",
      "effect": "the fit sign-off covers the INVALID_REQUEST refusal and the late repeat as that shorter version described them, not the author's readings listed below"
    },
    {
      "source": "author",
      "what": "read from the solution's sentence that a repeat of a kept attempt is answered as recorded: it also comes before the date refusals",
      "effect": "a repeat after the end date has passed is answered recorded"
    },
    {
      "source": "author",
      "what": "details of question Q5's answer are the author's reading: a repeated stock statement is outside the rules, parts are compared exactly as sent, and INVALID_REQUEST comes before the other 422 problems and before a repeat",
      "effect": "for the review to check; that null is a value of the wrong type is no longer a reading: the owner confirmed it (decision packet Q2)"
    },
    {
      "source": "author",
      "what": "a sign-in body that is not JSON, or a value that is not a string, is read as the wrong or missing value of question Q2",
      "effect": "answered 401; for the review to check"
    },
    {
      "source": "author",
      "what": "Q3 settles that a shop of only spaces is a missing part; this version reads items, price_or_discount and conditions the same way",
      "effect": "an author's reading of requirement REQ-02, for the review to check"
    },
    {
      "source": "prd",
      "what": "the preloaded test shop has no stated name",
      "effect": "the shop name in the examples (Test Shop) is illustrative; a replay needs the name that is preloaded"
    },
    {
      "source": "prd",
      "what": "no one is named to set up the test operator, and its username and password are not set",
      "effect": "the sign-in values in the examples are made up; a replay needs the values that are set up"
    },
    {
      "source": "solution",
      "what": "requirement REQ-05 is not met when an offer is kept in time and the reply does not reach the operator's screen; the owner accepted this miss for this item (solution question log Q5)",
      "effect": "a consumer that reports failure for a missing reply can be wrong; a repeat with nothing changed is answered as recorded"
    },
    {
      "source": "assumption",
      "ref": "ASM-18",
      "what": "nobody has checked that mk47app-api's clock is not reset between a reply and the next attempt; the owner accepted this for this item only until release",
      "effect": "if false, an offer can be refused in time or kept after the operator was told it failed",
      "accepted_by": "owner"
    },
    {
      "source": "author",
      "what": "the consumer mk47app-console has no application code yet",
      "effect": "no call site could be read; the fields rest on the solution and on the consumer's fit answers (Q4, Q6)"
    },
    {
      "source": "author",
      "what": "this run had the bot team's rules file, CLAUDE.md in the folder above the repos, and messages from the coordinator session in context; they are outside the read scope and so are not in the read list",
      "effect": "the content rests on them only through the recorded answers to questions Q5 and Q6"
    }
  ],
  "read": [
    "../mk47app-design/docs/solution/INIT-MK47APP-002.md",
    "../mk47app-meta/docs/prd/INIT-MK47APP-002.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-questions.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-review.md",
    "docs/contracts/INIT-MK47APP-002/CTR-01-decisions.md",
    ".claude/skills/write-contract/SKILL.md",
    ".claude/skills/write-contract/references/contract-schema.md",
    "constitution/http-api-conventions.mdc",
    "constitution/fail-fast.mdc",
    "constitution/pydantic-schemas.mdc",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/sources.md",
    "prayog-skills/references/code-access.md",
    "prayog-skills/references/question-message.md",
    "prayog-skills/references/assumptions.md",
    "prayog-skills/references/manifest-core.md",
    "prayog-skills/references/decision-packet.md"
  ],
  "code_access": [
    "workspace"
  ],
  "fields": [
    {
      "name": "login.username",
      "type": "string",
      "required": true,
      "example": "test-operator",
      "in": "request",
      "constraint": "a made-up test identity, never a real person's name"
    },
    {
      "name": "login.password",
      "type": "string",
      "required": true,
      "example": "example-password",
      "in": "request",
      "constraint": "set up in advance for the one test operator"
    },
    {
      "name": "login.token",
      "type": "string",
      "required": true,
      "example": "example-token",
      "in": "response",
      "constraint": "signed; sent back as a Bearer token; the consumer does not read its content"
    },
    {
      "name": "login.server_time",
      "type": "string",
      "required": true,
      "example": "2027-01-04T10:00:00Z",
      "in": "response",
      "constraint": "RFC 3339 date-time"
    },
    {
      "name": "login.outcome",
      "type": "string",
      "required": true,
      "example": "refused",
      "in": "response",
      "constraint": "in the 401 reply only",
      "values": [
        "refused"
      ],
      "extensible": false
    },
    {
      "name": "login.problems",
      "type": "array",
      "required": true,
      "example": [
        {
          "code": "UNAUTHORIZED"
        }
      ],
      "in": "response",
      "constraint": "in the 401 reply only"
    },
    {
      "name": "login.problems.code",
      "type": "string",
      "required": true,
      "example": "UNAUTHORIZED",
      "in": "response",
      "constraint": "in the 401 reply only",
      "values": [
        "UNAUTHORIZED"
      ],
      "extensible": false
    },
    {
      "name": "recordOffer.authorization",
      "type": "string",
      "required": true,
      "example": "Bearer example-token",
      "in": "request",
      "constraint": "HTTP Authorization header: Bearer followed by the sign-in token"
    },
    {
      "name": "recordOffer.attempt_id",
      "type": "string",
      "required": true,
      "example": "3f2b8c1a-9d4e-4b7a-8c21-5e6f7a8b9c0d",
      "in": "request",
      "constraint": "UUID, created by the consumer; absent or not a UUID is INVALID_REQUEST"
    },
    {
      "name": "recordOffer.keep_by",
      "type": "string",
      "required": true,
      "example": "2027-01-04T10:00:38Z",
      "in": "request",
      "constraint": "RFC 3339 date-time on mk47app-api's clock; absent or not one is INVALID_REQUEST"
    },
    {
      "name": "recordOffer.shop",
      "type": "string",
      "required": true,
      "example": "Test Shop",
      "in": "request",
      "constraint": "the shop's name; matched ignoring letter case and spaces at either end; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST"
    },
    {
      "name": "recordOffer.items",
      "type": "string",
      "required": true,
      "example": "Basmati rice, 5 kg bag",
      "in": "request",
      "constraint": "kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length"
    },
    {
      "name": "recordOffer.price_or_discount",
      "type": "string",
      "required": true,
      "example": "10% off",
      "in": "request",
      "constraint": "kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length"
    },
    {
      "name": "recordOffer.conditions",
      "type": "string",
      "required": true,
      "example": "No other conditions",
      "in": "request",
      "constraint": "kept exactly as stated, as plain text; absent, empty or only spaces is a missing part; not a string is INVALID_REQUEST; no upper length"
    },
    {
      "name": "recordOffer.start_date",
      "type": "string",
      "required": true,
      "example": "2027-01-05",
      "in": "request",
      "constraint": "a real date, YYYY-MM-DD; absent or any other string counts as not stated; not a string is INVALID_REQUEST"
    },
    {
      "name": "recordOffer.end_date",
      "type": "string",
      "required": true,
      "example": "2027-01-12",
      "in": "request",
      "constraint": "a real date, YYYY-MM-DD; absent or any other string counts as not stated; not a string is INVALID_REQUEST; not before start_date and not before today where the shop is"
    },
    {
      "name": "recordOffer.stock_statements",
      "type": "array",
      "required": true,
      "example": [
        "while_stock_lasts"
      ],
      "in": "request",
      "constraint": "exactly one value; absent, none or both is a missing part; not an array, another value or a repeated value is INVALID_REQUEST",
      "values": [
        "while_stock_lasts",
        "held_until_end_date"
      ],
      "extensible": false
    },
    {
      "name": "recordOffer.shop_agreement_confirmed",
      "type": "boolean",
      "required": true,
      "example": true,
      "in": "request",
      "constraint": "must be true to record; absent or false is AGREEMENT_NOT_CONFIRMED; not a boolean is INVALID_REQUEST"
    },
    {
      "name": "recordOffer.outcome",
      "type": "string",
      "required": true,
      "example": "recorded",
      "in": "response",
      "values": [
        "recorded",
        "refused",
        "failed"
      ],
      "extensible": false
    },
    {
      "name": "recordOffer.problems",
      "type": "array",
      "required": true,
      "example": [],
      "in": "response",
      "constraint": "every thing wrong; empty when recorded or failed"
    },
    {
      "name": "recordOffer.problems.code",
      "type": "string",
      "required": true,
      "example": "MISSING_PART",
      "in": "response",
      "constraint": "present on each problem",
      "values": [
        "MISSING_PART",
        "UNKNOWN_SHOP",
        "END_BEFORE_START",
        "END_DATE_PAST",
        "AGREEMENT_NOT_CONFIRMED",
        "INVALID_REQUEST",
        "UNAUTHORIZED"
      ],
      "extensible": false
    },
    {
      "name": "recordOffer.problems.part",
      "type": "string",
      "required": false,
      "example": "conditions",
      "in": "response",
      "constraint": "present for MISSING_PART, UNKNOWN_SHOP, END_BEFORE_START and END_DATE_PAST; absent otherwise",
      "values": [
        "shop",
        "items",
        "price_or_discount",
        "conditions",
        "start_date",
        "end_date",
        "stock_statements"
      ],
      "extensible": false
    },
    {
      "name": "recordOffer.server_time",
      "type": "string",
      "required": true,
      "example": "2027-01-04T10:00:31Z",
      "in": "response",
      "constraint": "RFC 3339 date-time"
    }
  ],
  "errors": [
    "401 UNAUTHORIZED (login): the username or password is wrong or missing; the reply does not say which — show that this person cannot record an offer (MSG-07)",
    "401 UNAUTHORIZED (recordOffer): the token is refused or expired; nothing recorded — show MSG-07 and have the operator sign in again",
    "422 MISSING_PART (recordOffer): a required part is absent, empty or only spaces, a date is not a real date, or neither or both stock statements are sent — show MSG-02 naming each part in part",
    "422 UNKNOWN_SHOP (recordOffer): the stated shop is not the known shop — show MSG-08",
    "422 END_BEFORE_START (recordOffer): the end date is before the start date — show MSG-03, saying the end date is before the start date",
    "422 END_DATE_PAST (recordOffer): the end date is already past by the local date where the shop is — show MSG-03, saying the end date is already past",
    "422 AGREEMENT_NOT_CONFIRMED (recordOffer): shop_agreement_confirmed is absent or false — show MSG-06",
    "422 INVALID_REQUEST (recordOffer): the request breaks this contract's rules for what is sent; nothing from that sending is recorded — show MSG-05; the fault is in the request, so do not send it again unchanged",
    "503 failed (no code) (recordOffer): the attempt cannot be completed, including a new attempt past keep_by; nothing from that sending is recorded, and an offer kept earlier stays — show MSG-05; a repeat with nothing changed keeps attempt_id and carries a new keep_by"
  ],
  "examples": [
    "POST /api/v1/auth/login (signed_in) → 200 token, server_time",
    "POST /api/v1/auth/login (refused) → 401 outcome refused, UNAUTHORIZED",
    "POST /api/v1/offers (recorded) → 200 outcome recorded",
    "POST /api/v1/offers (repeat) → 200 outcome recorded",
    "POST /api/v1/offers (late_repeat) → 200 outcome recorded",
    "POST /api/v1/offers (invalid_request) → 422 outcome refused, INVALID_REQUEST",
    "POST /api/v1/offers (missing_part) → 422 outcome refused, MISSING_PART conditions, MISSING_PART stock_statements",
    "POST /api/v1/offers (unknown_shop) → 422 outcome refused, UNKNOWN_SHOP shop",
    "POST /api/v1/offers (end_before_start) → 422 outcome refused, END_BEFORE_START end_date",
    "POST /api/v1/offers (end_date_past) → 422 outcome refused, END_DATE_PAST end_date",
    "POST /api/v1/offers (agreement_not_confirmed) → 422 outcome refused, AGREEMENT_NOT_CONFIRMED",
    "POST /api/v1/offers (token_refused) → 401 outcome refused, UNAUTHORIZED",
    "POST /api/v1/offers (failed) → 503 outcome failed"
  ],
  "spec": "contracts/INIT-MK47APP-002-CTR-01/v1/openapi.yaml",
  "breaking": false,
  "folded": ["Q1", "Q2", "Q3", "Q4"],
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
      "status_note": "Accepted by the owner for this item only until release (solution decision packet Q5); nobody has checked it",
      "if_false": "the time limit is measured another way, such as holding the offer until a second call",
      "shown_false_by": "an offer is kept after the console reported failure for lateness, or an attempt sent in time is refused as late"
    }
  ],
  "review": {
    "cycle": 1,
    "status": "resolved",
    "entries": [],
    "comments": [
      "The sweep (prayog lint contract_gaps) found nothing. The coordinator asked the owner to confirm the review and listed three gaps that do not block, given below; the owner replied, relayed by the coordinator: 'I have nothing further on contract CTR-01. Open the pull request once the review passes.'",
      "A request to record with no token at all has no stated answer.",
      "The contract lists no reply for a sign-in that mk47app-api cannot complete.",
      "A new attempt that is both past keep_by and refused for another reason is answered 422: only contract.md gives that order, and openapi.yaml is silent."
    ]
  },
  "handoff": {
    "stage": "write-contract",
    "outcome": "pass"
  }
}
```
