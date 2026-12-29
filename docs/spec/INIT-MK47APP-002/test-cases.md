---
contract-version: "3"
skill: write-tests
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: mk47app/mk47app-api
role: quality-engineer
lane: spec
act: author
actor: claude-code
actor-type: agent
on-behalf-of: kmanoj845
contributors: none
model: claude-sonnet-5-6
---

# Test cases: INIT-MK47APP-002, mk47app-api

## cases

Offer O (the complete offer): `shop` the configured test shop name, `items` "2 kg rice", `price_or_discount` "10% off",
`conditions` "one per customer", `start_date` today and `end_date` today plus 7 days in the shop's time zone,
`stock_statements` [`while_stock_lasts`], `shop_agreement_confirmed` true, a new `attempt_id`, and `keep_by` ahead of the
service's `server_time`. A case changes only what it names. All values are test values.

A lookup or commit "held" or "delayed" means the test keeps the store from answering, with the connection open. Times marked
"about" are measured with a tolerance of under 1 second.

"Row" and "store" mean the `offers` table of the spec's data section, read directly by the test: no operation returns it.
Store, trigger and concurrency cases run against a real PostgreSQL 16 named by `TEST_DATABASE_URL` and do not skip
without it (SDC-08). "No row" means the store is unchanged.
A problem carries `part` only with MISSING_PART, UNKNOWN_SHOP, END_BEFORE_START and END_DATE_PAST; on every other
problem the member is absent, never null.

### TCS-001 (happy, CTR-01; covers ACT-01, TSK-W2-02, TSK-W2-04)

- Given: A running service with a migrated store and test values for the shop and operator; no offer kept.
- When: The operator signs in, then sends the complete offer O with keep_by taken from the server_time of the sign-in reply.
- Then: Sign-in is 200 with token and server_time; recordOffer is 200 with outcome recorded, problems [] and server_time as RFC 3339 UTC with Z; the store holds exactly one row with each part as sent and the confirmation true.

### TCS-002 (happy, BEH-01; covers ACT-01, TSK-W2-02)

- Given: A signed-in test operator and the test shop.
- When: A complete offer is sent whose parts hold non-English text and emoji, leading and trailing spaces, tabs and line breaks, a decomposed accent sequence, mixed case, and 1,000,000 characters in items.
- Then: 200 recorded; each of shop, items, price_or_discount and conditions in the row equals what was sent code point for code point, with no trimming, case change, normalisation or cut; start_date, end_date and the stock statement equal what was sent.

### TCS-003 (happy, BEH-01; covers ACT-01)

- Given: A signed-in test operator and the test shop; one offer already kept.
- When: The same parts are sent under a new attempt_id.
- Then: 200 recorded and the store holds two rows.

### TCS-004 (happy, BEH-01; covers ACT-01)

- Given: A signed-in test operator and the test shop.
- When: A complete offer is sent with stock_statements [held_until_end_date], end_date equal to start_date, and a start_date before today.
- Then: 200 recorded and the row holds held_until_end_date and both dates.

### TCS-005 (negative, BEH-02; covers ACT-02, TSK-W2-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent four times for each of shop, items, price_or_discount and conditions: that part absent, empty, a single space, several spaces.
- Then: Each is 422 refused with exactly one problem, MISSING_PART with that part (no UNKNOWN_SHOP for a shop that is not stated); no row.

### TCS-006 (happy, BEH-02; covers ACT-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with items being only a tab, and again under a new attempt_id with conditions being only a line break.
- Then: Each is 200 recorded and the row holds the character as sent.

### TCS-007 (negative, BEH-02; covers ACT-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with start_date, then end_date, as each of: absent, empty, spaces, 2027-02-30, 2027-13-01, 10-03-2027, 2027-3-1, a date with a time, a date with a space before it, and the word tomorrow.
- Then: Each is 422 refused with MISSING_PART naming that date part, and no date-order problem that would need the unreadable date; no row.

### TCS-008 (negative, BEH-02; covers ACT-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with stock_statements absent, an empty array, and both contract values.
- Then: Each is 422 with one problem, MISSING_PART with part stock_statements; no row.

### TCS-009 (negative, BEH-02; covers ACT-02, ACT-11)

- Given: A signed-in test operator and the test shop.
- When: One attempt is sent with no offer part, no stock statement and no confirmation, holding only attempt_id and keep_by.
- Then: 422 refused listing together MISSING_PART for each of shop, items, price_or_discount, conditions, start_date, end_date and stock_statements, and AGREEMENT_NOT_CONFIRMED; no row.

### TCS-010 (negative, BEH-02; covers ACT-02, ACT-11)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with, in turn, each offer part, each date, stock_statements and shop_agreement_confirmed set to null; then with a number, boolean, object or array where a string belongs, and a string where the array belongs.
- Then: Each is 422 with INVALID_REQUEST alone, even when other parts are also missing; nothing sent is echoed; no row.

### TCS-011 (negative, BEH-02; covers ACT-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with stock_statements holding one value twice, a value the contract does not name, a number, or null as an item.
- Then: Each is 422 with INVALID_REQUEST alone; no row.

### TCS-012 (negative, CTR-01; covers ACT-05)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with attempt_id absent, null, a number, empty, without hyphens, in braces, one digit short or not hexadecimal; and with keep_by absent, null, a number, without an offset, a date only or not a date-time; and with keep_by naming a time still ahead but not written as RFC 3339: without hyphens and colons, as a week date, or without seconds.
- Then: Each is 422 with INVALID_REQUEST alone; no row.

### TCS-013 (happy, CTR-01; covers ACT-05)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with an upper-case attempt_id and a keep_by written with a non-zero offset naming a time still ahead.
- Then: 200 recorded and one row.

### TCS-014 (happy, CTR-01; covers ACT-05, ACT-09)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with extra fields the contract does not name, among them recorded_by and recorded_at with other values.
- Then: 200 recorded; the extra fields are ignored; the row holds the configured username and the service's own time of writing.

### TCS-015 (happy, BEH-03; covers ACT-03, TSK-W2-02)

- Given: A signed-in test operator and the test shop, shop name configured with non-English letters.
- When: Offer O is sent with the shop name in another letter case (including the accented letters) and with spaces before and after.
- Then: 200 recorded and the row holds the shop words exactly as sent.

### TCS-016 (negative, BEH-03; covers ACT-03)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with another shop name, the known name with a word added, with one letter removed, and with an inner space doubled.
- Then: Each is 422 with one problem, UNKNOWN_SHOP with part shop; no row.

### TCS-017 (negative, BEH-04; covers ACT-04)

- Given: Shop time zone Asia/Kolkata; the service clock fixed at 2027-03-10T18:31:00Z, which is 2027-03-11 in the shop.
- When: Offer O is sent with end_date 2027-03-10 and start_date 2027-03-01.
- Then: 422 with END_DATE_PAST with part end_date; no row (the date is judged in the shop's zone, not UTC).

### TCS-018 (happy, BEH-04; covers ACT-04)

- Given: Shop time zone Asia/Kolkata; clock fixed at 2027-03-10T18:29:00Z, which is 2027-03-10 in the shop.
- When: Offer O is sent with end_date 2027-03-10 and start_date 2027-03-10.
- Then: 200 recorded: an end date of today is accepted.

### TCS-019 (happy, BEH-04; covers ACT-04)

- Given: Shop time zone behind UTC (America/Los_Angeles); clock fixed at 2027-03-11T01:00:00Z, which is 2027-03-10 in the shop.
- When: Offer O is sent with start_date and end_date 2027-03-10.
- Then: 200 recorded.

### TCS-020 (negative, BEH-04; covers ACT-04)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with start_date after end_date, both in the future.
- Then: 422 with one problem, END_BEFORE_START with part end_date; no row.

### TCS-021 (negative, BEH-04; covers ACT-04)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with end_date yesterday in the shop and start_date today.
- Then: 422 listing both END_BEFORE_START and END_DATE_PAST, each with part end_date; no row.

### TCS-022 (negative, BEH-04; covers ACT-04, ACT-02)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with start_date not a real date and end_date yesterday in the shop.
- Then: 422 listing MISSING_PART with part start_date and END_DATE_PAST with part end_date; no row.

### TCS-023 (negative, BEH-08; covers ACT-11)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with shop_agreement_confirmed absent, and with it false.
- Then: Each is 422 with AGREEMENT_NOT_CONFIRMED; no row.

### TCS-024 (negative, BEH-08; covers ACT-11)

- Given: A signed-in test operator and the test shop.
- When: Offer O is sent with shop_agreement_confirmed as the string true, the number 1, the number 0 and null.
- Then: Each is 422 with INVALID_REQUEST alone; no row.

### TCS-025 (negative, BEH-08; covers ACT-03, ACT-11, ACT-02)

- Given: A signed-in test operator and the test shop.
- When: One attempt has another shop name, empty items, an end date before the start date and in the past, and confirmation false.
- Then: 422 listing together UNKNOWN_SHOP with part shop, MISSING_PART with part items, END_BEFORE_START and END_DATE_PAST each with part end_date, and AGREEMENT_NOT_CONFIRMED; no row.

### TCS-026 (negative, CTR-01; covers ACT-05, TSK-W2-02)

- Given: A signed-in test operator and the test shop; the service reached over HTTP.
- When: A good token is sent to recordOffer with: broken JSON, bytes that are not UTF-8, very deeply nested JSON, an array, a string, a number, null, and an empty body.
- Then: Each is 422 with outcome refused, INVALID_REQUEST alone and server_time; never 500 or the framework's own error shape; nothing sent is echoed; no row.

### TCS-027 (negative, CTR-01; covers ACT-05)

- Given: A signed-in test operator and the test shop; the service reached over HTTP.
- When: The complete offer O is sent as bytes with no Content-Type, with text/plain and with a form Content-Type.
- Then: Each is 422 with INVALID_REQUEST alone; no row.

### TCS-028 (negative, CTR-01; covers ACT-05, ACT-08)

- Given: No operator signed in; the service reached over HTTP.
- When: Sign-in is sent with broken JSON, non-UTF-8 bytes, deep nesting, a non-object, an empty body, a missing or wrong Content-Type, username or password absent, null or not a string.
- Then: Each is 401 with outcome refused, UNAUTHORIZED and server_time; no token; nothing sent is echoed.

### TCS-029 (negative, BEH-05; covers ACT-05)

- Given: A signed-in test operator and the test shop; the store write held before its commit.
- When: A new attempt is sent whose keep_by passes while the write is held.
- Then: 503 with outcome failed, problems [] and server_time, sent once the time left to keep_by has run out, while the write is still being held; no row.

### TCS-030 (negative, BEH-05; covers ACT-05, ACT-12)

- Given: A signed-in test operator and the test shop.
- When: A new, otherwise good attempt is sent with keep_by already past.
- Then: 503 failed with problems []; no row.

### TCS-031 (negative, BEH-05; covers ACT-05)

- Given: A signed-in test operator and the test shop.
- When: A new attempt with a missing part and a keep_by already past is sent; then one breaking a request rule with a keep_by past.
- Then: The first is 422 naming the missing part and the second 422 with INVALID_REQUEST alone; neither is 503; no row.

### TCS-032 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; the store cannot be reached or fails before any commit is sent.
- When: A new good attempt is sent.
- Then: 503 failed with problems [] at once; no internal detail in the reply; no row.

### TCS-033 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; the connection is lost around a commit that did keep the offer.
- When: The attempt is sent.
- Then: No non-200 status is sent; once the store answers, 200 recorded; exactly one row.

### TCS-034 (negative, BEH-06; covers ACT-06)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; the connection is lost around a commit that did not keep the offer.
- When: The attempt is sent.
- Then: 503 failed with problems [] only after the store has been asked; no row, including none left by the asking.

### TCS-035 (negative, BEH-06; covers ACT-06)

- Given: A signed-in test operator and the test shop; an unclear commit, and the store stays away, or answers the asking with a timeout or an error other than a uniqueness conflict, for longer than 10 seconds, then returns.
- When: The caller keeps the connection open while keep_by passes.
- Then: No bytes reach the caller while unsettled, also after 5 seconds and after keep_by (the limit on looking up a kept offer does not settle an unclear commit); the asking repeats about 1 second apart with no fixed limit; after the store returns the reply is 200 or 503 as the row shows.

### TCS-036 (negative, BEH-06; covers ACT-06)

- Given: A signed-in test operator and the test shop; an unclear commit still unfinished in the store.
- When: The service asks whether the offer is kept.
- Then: No reply is sent while the first transaction is unfinished; after it commits the reply is 200, after it rolls back 503.

### TCS-037 (negative, BEH-06; covers ACT-06, ACT-07)

- Given: A signed-in test operator and the test shop; an unclear commit that did not keep, and a row with the same attempt_id and different parts kept before the store is asked.
- When: The asking meets the conflict.
- Then: 422 with INVALID_REQUEST alone; the kept row is unchanged.

### TCS-038 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real server process; an unclear commit not yet settled.
- When: The caller closes the connection.
- Then: Nothing is sent and the asking of the store stops; no extra row is left.

### TCS-039 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real server process; an unclear commit not yet settled, the caller still connected.
- When: The service is told to stop.
- Then: The connection closes with zero bytes of reply and the service finishes stopping.

### TCS-040 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real server process; a commit sent and not refused.
- When: An unexpected fault is raised, and separately the request is cancelled, once before the outcome is known and once after a successful commit.
- Then: The caller receives no status and no bytes, never 500 or 503; the connection is closed.

### TCS-041 (negative, BEH-06; covers ACT-06)

- Given: A signed-in test operator and the test shop.
- When: An attempt passing every other check is sent with U+0000, and with an unpaired surrogate, in each of items, price_or_discount and conditions.
- Then: Each is 503 failed with problems []; no row; the character is never dropped or replaced.

### TCS-042 (negative, BEH-06; covers ACT-06, ACT-03)

- Given: A signed-in test operator and the test shop.
- When: A shop value holding U+0000 is sent; and an attempt with U+0000 in items and confirmation false.
- Then: The first is 422 UNKNOWN_SHOP and the second 422 AGREEMENT_NOT_CONFIRMED; the refusals come before the unkeepable character; no row.

### TCS-043 (negative, BEH-06; covers ACT-06, TSK-W2-01)

- Given: A test database whose encoding is not UTF8.
- When: The service is started against it.
- Then: It refuses to start and records nothing.

### TCS-044 (negative, BEH-06; covers ACT-06, ACT-12, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; a new attempt held after its write and before its commit is run.
- When: The commit runs after keep_by has passed.
- Then: 503 failed with problems []; no row.

### TCS-045 (happy, BEH-06; covers ACT-12, TSK-W2-03)

- Given: A signed-in test operator and the test shop; the database clock set hours ahead of, and separately hours behind, the service clock.
- When: A new attempt is sent in time by the service clock and committed within it.
- Then: 200 recorded and one row.

### TCS-046 (negative, BEH-06; covers ACT-12, TSK-W2-03)

- Given: A signed-in test operator and the test shop; the database clock set hours behind, and separately ahead of, the service clock.
- When: A new attempt is held past its keep_by (service clock) and then committed.
- Then: 503 failed and no row.

### TCS-047 (happy, BEH-07; covers ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept under an attempt_id.
- When: The same parts and confirmation true are sent again with the same attempt_id, its keep_by now past, and also with the attempt_id in the other letter case.
- Then: 200 recorded each time; still one row, with recorded_at and recorded_by unchanged.

### TCS-048 (happy, BEH-07; covers ACT-07)

- Given: A signed-in test operator and the test shop; an offer kept whose end_date is now past in the shop's zone.
- When: It is sent again unchanged.
- Then: 200 recorded; one row, nothing written.

### TCS-049 (negative, BEH-07; covers ACT-07)

- Given: A signed-in test operator and the test shop; offer O kept.
- When: The same attempt_id is sent with each part changed in turn: shop (only its letter case), items (only a trailing space), price_or_discount, conditions, start_date, end_date, the stock statement, and with a part absent.
- Then: Each is 422 with INVALID_REQUEST alone, a problem with no part member; the row is unchanged; no second row.

### TCS-050 (negative, BEH-07; covers ACT-07, ACT-11)

- Given: A signed-in test operator and the test shop; offer O kept.
- When: The same parts are sent under the same attempt_id with confirmation false, and with it absent.
- Then: Each is 422 with AGREEMENT_NOT_CONFIRMED; the row is unchanged.

### TCS-051 (happy, BEH-07; covers ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16.
- When: Two identical sendings of one attempt arrive together, repeated many times with new attempt_ids.
- Then: Both get 200 recorded and each attempt_id has exactly one row.

### TCS-052 (negative, BEH-07; covers ACT-07)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16.
- When: Two sendings with one attempt_id and different items arrive together.
- Then: One is 200 recorded and the other 422 with INVALID_REQUEST alone; one row, holding the parts of the one answered 200.

### TCS-053 (happy, BEH-09; covers ACT-08, TSK-W1-03)

- Given: The configured operator.
- When: The configured username and password are sent to sign-in, and the returned token is used on recordOffer.
- Then: 200 with token and server_time; the record request is not answered 401; the token is signed RS256 with the configured key, names the configured username and expires 12 hours after issue.

### TCS-054 (negative, BEH-09; covers ACT-08, TSK-W1-03)

- Given: The configured operator.
- When: Sign-in is sent with a wrong password, a wrong username, both wrong, the username in another letter case, the password with a space added, and empty values.
- Then: Each is 401 with outcome refused, UNAUTHORIZED and server_time; the replies do not differ in a way that says which value was wrong; no token.

### TCS-055 (negative, BEH-09; covers ACT-08)

- Given: The configured operator.
- When: Sign-in is sent with an unpaired surrogate in the username, and in the password.
- Then: Each is 401 in the same shape; no 500.

### TCS-056 (negative, BEH-09; covers ACT-08, TSK-W1-03)

- Given: The test shop; no offer kept.
- When: recordOffer is sent with offer O and: no token, an empty or garbled token, a token signed with another key, an unsigned token (alg none), a token signed HS256 with the public key, a token with altered content, and a validly signed token naming another operator.
- Then: Each is 401 refused with UNAUTHORIZED and server_time; no row.

### TCS-057 (negative, BEH-09; covers ACT-08)

- Given: A token issued to the operator; the service clock under test control.
- When: It is used just before and just after 12 hours from issue.
- Then: Before, the request is accepted; after, it is 401 UNAUTHORIZED and no row.

### TCS-058 (negative, CTR-01; covers ACT-08, ACT-05, TSK-W2-02, TSK-W2-03)

- Given: The service reached over a real server.
- When: A broken body and an offer with every part missing are sent with a refused token, then the same bodies with a good token.
- Then: With the refused token each is 401; with the good token each is 422; no row.

### TCS-059 (negative, BEH-09; covers ACT-08, ACT-07)

- Given: An offer kept.
- When: It is repeated with the same attempt_id and no token.
- Then: 401; nothing says the offer is kept.

### TCS-060 (negative, BEH-09; covers ACT-08, TSK-W1-03)

- Given: Operator username and password hash both absent, and separately both blank; a token issued earlier with the same keys.
- When: The service is started; sign-in is tried and recordOffer is sent with the earlier token.
- Then: It starts; every sign-in and token is 401; no row; one WARNING names both settings and holds no value.

### TCS-061 (negative, CTR-01; covers TSK-W1-03)

- Given: A forced unexpected fault during sign-in.
- When: The configured values are sent.
- Then: 500 with no contract body and no internal detail; no password or token in the reply or logs.

### TCS-062 (happy, BEH-10; covers ACT-09, TSK-W2-02)

- Given: A signed-in test operator and the test shop; the service clock under test control.
- When: Offer O is recorded.
- Then: The row's recorded_by is the configured username and recorded_at is the service's time of writing, with time zone.

### TCS-063 (negative, BEH-10; covers ACT-09)

- Given: A signed-in test operator and the test shop; an empty store.
- When: Attempts answered 401, 422 (each kind) and 503 are made.
- Then: The store holds no row and keeps no other record of them.

### TCS-064 (negative, BEH-11; covers ACT-10, TSK-W2-02)

- Given: The running application, an offer kept.
- When: Its routes and generated API description are inspected, and reads and lists of offers and shops are tried with a good token and without.
- Then: Only sign-in and recordOffer exist; the description has no default 422; no attempt returns an offer, a shop or who recorded it.

### TCS-065 (negative, BEH-11; covers ACT-10, TSK-W2-02, TSK-W2-04)

- Given: A signed-in test operator and the test shop; all log output captured at the most detailed level.
- When: Distinctive values are sent through sign-in success and failure, a recorded offer, every refusal and a malformed body.
- Then: No reply and no log line, including tracebacks, holds any submitted value, the recorded offer, the username, the password, its hash, a token or a key, with one exception: the 200 sign-in reply carries the token in its token field. No log line holds that token and no other reply does.

### TCS-066 (negative, BEH-03; covers ACT-13, TSK-W1-02)

- Given: Valid test values except one of shop name or shop time zone: absent, blank, or (time zone) not an IANA name.
- When: The service is started.
- Then: It refuses to start with an error that names that setting and not its value.

### TCS-067 (negative, BEH-09; covers ACT-13, TSK-W1-02)

- Given: Valid test values except a key: either path absent, blank, pointing to no file, to an unreadable file, to content that is not a key, or a public key that does not match the private key.
- When: The service is started.
- Then: It refuses to start, naming the setting and never its value or key content.

### TCS-068 (negative, BEH-09; covers ACT-13, TSK-W1-02)

- Given: Only the operator username supplied, only the password hash supplied, or a hash that cannot be read.
- When: The service is started.
- Then: It refuses to start, naming the setting and never its value.

### TCS-069 (negative, BEH-09; covers ACT-13, TSK-W1-03)

- Given: A well-formed hash of a different password is configured.
- When: The service is started and the intended password is used to sign in.
- Then: It starts and sign-in is 401.

### TCS-070 (happy, BEH-09; covers ACT-08, TSK-W1-03)

- Given: A test password given on standard input to the repo's password hash script, run twice.
- When: Each hash is configured and the operator signs in with the password.
- Then: The two hashes differ (salted), neither holds the password, and sign-in is 200 with each.

### TCS-071 (negative, BEH-09; covers TSK-W1-02, ACT-08)

- Given: The repo's password hash script.
- When: It is run with a password as a command-line argument, with nothing that matches it on standard input.
- Then: No hash that matches the argument is produced, and the argument is not printed.

### TCS-072 (negative, BEH-02; covers ACT-02, TSK-W2-02)

- Given: A signed-in test operator and the test shop; shop time zone Asia/Kolkata; the service clock fixed at 2027-03-01T06:00:00Z.
- When: Offer O with start_date 2027-03-01 and end_date 2027-03-20 is sent with start_date, then end_date, replaced by 10 March 2027 written in each of these ways, each under a new attempt_id: 20270310, 2027-W10-3, 2027W103, 2027-069, 2027/03/10, 2027.03.10, 10/03/2027, March 10 2027, 27-03-10, +2027-03-10, 2027-3-10, 2027-03-10T00:00:00Z, 2027-03-10Z, 2027-03-10+05:30, 2027-03-10 followed by a space, 2027-03-10 followed by a line break, and 2027-03-10 with its digits in full-width and in Arabic-Indic characters.
- Then: Each is 422 refused with exactly one problem, MISSING_PART with the date part that was replaced; no row; no such value is read as the date it looks like (the same day written 2027-03-10 is accepted in either part).

### TCS-073 (negative, BEH-07; covers ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept.
- When: The same attempt_id is sent with start_date, then end_date, naming the same day in the eight-digit form without hyphens and in the week-date form.
- Then: Each is 422 with INVALID_REQUEST alone, never 200 recorded; the row is unchanged; no second row.

### TCS-074 (negative, BEH-06; covers ACT-13, TSK-W2-01)

- Given: Valid test values except the database URL: absent or blank.
- When: The service is started.
- Then: It refuses to start with an error that names that setting and not its value.

### TCS-075 (happy, BEH-01; covers ACT-01, TSK-W2-01)

- Given: A throwaway PostgreSQL 16 database holding the store's schema.
- When: A complete row is written straight to the store with non-English text, emoji, leading and trailing spaces, line breaks and 1,000,000 characters in its text parts, and the store's definition is read.
- Then: The row is kept with each value exactly as written; the columns, their types and not-null rules and the attempt_id primary key are as the spec's data section states; no text part has a length limit or an index.

### TCS-076 (negative, BEH-06; covers ACT-06, ACT-07, TSK-W2-01)

- Given: A throwaway PostgreSQL 16 database holding the store's schema and one row.
- When: Rows are written straight to the store, one at a time: with each column null, with the confirmation false, with a stock statement other than the two contract values, and with the attempt_id of the kept row.
- Then: The store refuses each; it still holds only the first row, unchanged.

### TCS-077 (negative, BEH-06; covers ACT-12, TSK-W2-01)

- Given: A throwaway PostgreSQL 16 database holding the store's schema; a write transaction whose time limit for keep_by, set on the database clock, has already passed, and another whose limit is ahead.
- When: A complete row is inserted in each and each is committed.
- Then: Both inserts are accepted before the commit; the commit past its limit fails with the trigger's own error and leaves no row; the commit within its limit keeps its row.

### TCS-078 (negative, BEH-09; covers ACT-08, TSK-W1-03)

- Given: The configured operator.
- When: A broken body and an offer with every part missing are sent to recordOffer with, in turn, a token signed with another key, an expired token and a validly signed token naming another operator, then with a good token.
- Then: With each of the first three tokens each body is 401 refused with UNAUTHORIZED; with the good token neither is answered 401.

### TCS-079 (happy, BEH-09; covers ACT-08, TSK-W1-02)

- Given: Operator username and password hash both absent, both blank, and one absent with the other blank; every other setting valid.
- When: The service is started.
- Then: It starts; one WARNING names both settings and holds no value.

### TCS-080 (happy, BEH-09; covers ACT-08, TSK-W1-02)

- Given: A test password given on standard input to the repo's password hash script, run twice.
- When: The service is started with each hash in turn and the operator username.
- Then: The two hashes differ (salted), neither holds the password, and the service starts with each.

### TCS-081 (negative, BEH-11; covers ACT-10, TSK-W1-01)

- Given: The service's logging set up as at start; all log output captured at the most detailed level.
- When: An unexpected fault carrying no submitted text in its message is logged with its traceback while distinctive values are held by the code that failed.
- Then: No log line, including the traceback, holds any of those values.

### TCS-082 (negative, BEH-11; covers ACT-10, TSK-W2-03)

- Given: A signed-in test operator and the test shop; all log output captured at the most detailed level.
- When: Distinctive values are sent through a repeat with the same parts, a repeat with different parts, a repeat holding U+0000, a lookup of a kept offer that runs out of time, a store failure before the commit, an unclear commit, a commit with no answer and an unexpected fault forced after the commit was sent.
- Then: No reply and no log line, including tracebacks, holds any submitted value, the recorded offer, the username, the password, its hash, a token or a key.

### TCS-083 (negative, CTR-01; covers ACT-02, ACT-08, ACT-11, TSK-W2-02)

- Given: A signed-in test operator and the test shop.
- When: These are sent: offer O with the confirmation false, and with it absent; offer O with a malformed attempt_id, with items null, and a broken JSON body; offer O with no token; and one attempt with another shop name, empty items and the confirmation false.
- Then: The problem for AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST and UNAUTHORIZED has no part member at all, neither null nor empty; in the last reply MISSING_PART carries part items and UNKNOWN_SHOP part shop while AGREEMENT_NOT_CONFIRMED beside them has no part member; no row.

### TCS-084 (negative, CTR-01; covers ACT-08, TSK-W1-03)

- Given: The configured operator.
- When: Sign-in is sent with a wrong password, and with a body that cannot be read.
- Then: Each is 401 whose UNAUTHORIZED problem has no part member at all, neither null nor empty.

### TCS-085 (negative, BEH-07; covers ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept.
- When: The same attempt_id is sent with U+0000, and then with an unpaired surrogate, in each of shop, items, price_or_discount and conditions, each with keep_by ahead and again with keep_by past.
- Then: Each is 422 refused with INVALID_REQUEST alone, never 200, 500 or 503, and not UNKNOWN_SHOP for the shop; the row is unchanged; no second row.

### TCS-086 (negative, BEH-05; covers ACT-05, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held.
- When: With keep_by 2 seconds ahead, and again 8 seconds ahead, these are sent: offer O unchanged under its kept attempt_id, the same attempt_id with items changed, and offer O under a new attempt_id.
- Then: Each is 503 failed with problems [] and server_time, sent at about its own keep_by (about 2 seconds, and about 8 seconds, not at 5), while the lookup is still held; the kept row is unchanged and no row is added, also after the store is let go.

### TCS-087 (negative, BEH-05; covers ACT-05, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held.
- When: With keep_by already past, these are sent: offer O unchanged under its kept attempt_id, the same attempt_id with items changed, and an attempt with a new attempt_id and empty items.
- Then: Each is 503 failed with problems [] (not 200 and not 422), sent at about 5 seconds of waiting and not before, while the lookup is still held; the kept row is unchanged and no row is added.

### TCS-088 (happy, BEH-07; covers ACT-05, ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held.
- When: Offer O is sent unchanged with keep_by past and the store is let answer after about 4 seconds; and again with keep_by 20 seconds ahead and the store let answer after about 8 seconds.
- Then: Each is 200 recorded once the store answers; one row, unchanged.

### TCS-089 (negative, BEH-07; covers ACT-05, ACT-07, TSK-W2-03)

- Given: A signed-in test operator and the test shop; two sendings of one attempt with keep_by a few seconds ahead, ordered so that the second finds nothing kept, the first then keeps the offer, and the second meets the uniqueness conflict at its write.
- When: The store's answer is held when the second sending looks up the kept offer after the conflict.
- Then: The second is 503 failed with problems [] at about its keep_by, while the lookup is still held; the first is 200 recorded; exactly one row, the first one's.

### TCS-090 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; the store keeps the offer at commit but its answer never reaches the service, the connection staying open and silent.
- When: A new good attempt is sent with keep_by 60 seconds ahead.
- Then: The store is not asked and no reply is sent before 5 seconds without an answer; the asking starts on a new connection at about 5 seconds, well before keep_by; the reply is 200 recorded; exactly one row.

### TCS-091 (negative, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; the commit gets no answer, the connection stays open and the first transaction stays unfinished.
- When: A new good attempt is sent with keep_by 60 seconds ahead, the caller stays connected, and after more than 10 seconds the first transaction is, in one run, committed and, in another, rolled back.
- Then: No bytes reach the caller while the transaction is unfinished, also after 5 seconds; then the reply is 200 recorded with one row when committed, and 503 failed with problems [] with no row when rolled back.

### TCS-092 (happy, BEH-06; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real PostgreSQL 16; the answer to the commit delayed by about 4 seconds.
- When: A new good attempt is sent with keep_by 60 seconds ahead.
- Then: 200 recorded once the answer arrives; the store is never asked on a new connection (no second insert); exactly one row.

### TCS-093 (happy, BEH-05; covers ACT-06, TSK-W2-03)

- Given: A signed-in test operator and the test shop; a real server process; the offer known to be kept and its reply not yet sent, reached once by a commit that succeeded and once by an unclear commit that the asking found kept.
- When: The service is told to stop before it replies, the caller still connected.
- Then: The caller receives 200 recorded with problems [] and server_time, complete; the connection is not dropped without a status; exactly one row; the service finishes stopping.

## coverage

| Id | Cases |
|---|---|
| ACT-01 | TCS-001, TCS-002, TCS-003, TCS-004, TCS-075 |
| ACT-02 | TCS-005, TCS-006, TCS-007, TCS-008, TCS-009, TCS-010, TCS-011, TCS-022, TCS-025, TCS-072, TCS-083 |
| ACT-03 | TCS-015, TCS-016, TCS-025, TCS-042 |
| ACT-04 | TCS-017, TCS-018, TCS-019, TCS-020, TCS-021, TCS-022 |
| ACT-05 | TCS-012, TCS-013, TCS-014, TCS-026, TCS-027, TCS-028, TCS-029, TCS-030, TCS-031, TCS-058, TCS-086, TCS-087, TCS-088, TCS-089 |
| ACT-06 | TCS-032, TCS-033, TCS-034, TCS-035, TCS-036, TCS-037, TCS-038, TCS-039, TCS-040, TCS-041, TCS-042, TCS-043, TCS-044, TCS-076, TCS-090, TCS-091, TCS-092, TCS-093 |
| ACT-07 | TCS-037, TCS-047, TCS-048, TCS-049, TCS-050, TCS-051, TCS-052, TCS-059, TCS-073, TCS-076, TCS-085, TCS-088, TCS-089 |
| ACT-08 | TCS-028, TCS-053, TCS-054, TCS-055, TCS-056, TCS-057, TCS-058, TCS-059, TCS-060, TCS-070, TCS-071, TCS-078, TCS-079, TCS-080, TCS-083, TCS-084 |
| ACT-09 | TCS-014, TCS-062, TCS-063 |
| ACT-10 | TCS-064, TCS-065, TCS-081, TCS-082 |
| ACT-11 | TCS-009, TCS-010, TCS-023, TCS-024, TCS-025, TCS-050, TCS-083 |
| ACT-12 | TCS-030, TCS-044, TCS-045, TCS-046, TCS-077 |
| ACT-13 | TCS-066, TCS-067, TCS-068, TCS-069, TCS-074 |
| TSK-W1-01 | TCS-081 |
| TSK-W1-02 | TCS-066, TCS-067, TCS-068, TCS-071, TCS-079, TCS-080 |
| TSK-W1-03 | TCS-053, TCS-054, TCS-056, TCS-060, TCS-061, TCS-069, TCS-070, TCS-078, TCS-084 |
| TSK-W2-01 | TCS-043, TCS-074, TCS-075, TCS-076, TCS-077 |
| TSK-W2-02 | TCS-001, TCS-002, TCS-005, TCS-015, TCS-026, TCS-058, TCS-062, TCS-064, TCS-065, TCS-072, TCS-083 |
| TSK-W2-03 | TCS-032, TCS-033, TCS-038, TCS-039, TCS-040, TCS-044, TCS-045, TCS-046, TCS-047, TCS-051, TCS-058, TCS-073, TCS-082, TCS-085, TCS-086, TCS-087, TCS-088, TCS-089, TCS-090, TCS-091, TCS-092, TCS-093 |
| TSK-W2-04 | TCS-001, TCS-065 |

Every `ACT-nn` and task has at least one case. These parts of task exit criteria are not observable at this repo's boundary
and have no case here; the task's own proof and `/review-change` have to show them:

- TSK-W1-01: `make setup`, `make check` and `make test` run; pinned versions and committed lock; key files and `.env`
  ignored by git; loguru diagnose and backtrace settings (only their effect on logs is cased); import layers; strict pyright.
- TSK-W2-01: the migration revision's content and downgrade (SDC-08 has a test read it); `make test` failing without
  `TEST_DATABASE_URL`; no agent applying a migration. The store cases run on a schema built from the ORM metadata, so they
  do not prove the revision until a person applies it and runs them against that database. That the wave 1 tests still
  pass with the new required setting and start-up check is shown by running them, not by a case of its own.
- TSK-W2-04: what the README says. The live verify run is by a person on the trial service.

Not this repo's to prove: the 10-second bound on the screen (REQ-04) and dropping a confirmation when a part changes
(REQ-07) are mk47app-console's.

Stated as known limits by the spec, so no case claims them: a stall after the keep_by trigger and before the commit
completes can keep an offer late (SDC-05); a clock reset between readings (ASM-18, ASM-28).

## manifest

```json
{
  "spec": "docs/spec/INIT-MK47APP-002/spec.md",
  "round": 3,
  "read": [
    "docs/spec/INIT-MK47APP-002/spec.md",
    "docs/spec/INIT-MK47APP-002/manifest.yaml",
    "docs/spec/INIT-MK47APP-002/review.md",
    "docs/spec/INIT-MK47APP-002/decisions.md",
    "docs/spec/INIT-MK47APP-002/questions.md",
    "docs/spec/INIT-MK47APP-002/test-cases.md",
    "docs/grounding/INIT-MK47APP-002/report.md",
    ".claude/skills/write-tests/SKILL.md",
    "prayog-skills/references/next-step.md",
    "prayog-skills/references/sources.md"
  ],
  "sources": [
    {
      "artifact": "spec",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/spec.md",
      "commit": "05686a7f57b3355de905d2bb573556ac151106ac",
      "status": "unsigned"
    },
    {
      "artifact": "work-manifest",
      "repo": "mk47app/mk47app-api",
      "path": "docs/spec/INIT-MK47APP-002/manifest.yaml",
      "commit": "05686a7f57b3355de905d2bb573556ac151106ac",
      "status": "unsigned"
    },
    {
      "artifact": "grounding-report",
      "repo": "mk47app/mk47app-api",
      "path": "docs/grounding/INIT-MK47APP-002/report.md",
      "commit": "14ee87b353eeb330293e5cfb2cd14b59d849b445",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "spec",
      "what": "it is on this lane's branch, not the integration branch",
      "effect": "it is signed with the spec gate; a change to it means revising these cases"
    },
    {
      "source": "work-manifest",
      "what": "it is on this lane's branch, not the integration branch",
      "effect": "it is signed with the spec gate; a change to it means revising these cases"
    },
    {
      "source": "grounding-report",
      "what": "it is on this lane's branch, not the integration branch",
      "effect": "it is signed with the spec gate; a change to it means revising these cases"
    },
    {
      "source": "prd",
      "what": "the PRD and contract CTR-01 are outside this step's read scope and were not read",
      "effect": "the cases rest on the spec's statement of them; reply fields, the token's presentation and message wording are not checked against the contract, except as the other callouts say"
    },
    {
      "source": "spec-review",
      "what": "the owner's comment, to refuse dates not in the contract's format and test it, is read as covering start_date, end_date and keep_by",
      "effect": "TCS-012, TCS-072 and TCS-073 test it with the replies the spec already gives (MISSING_PART, or INVALID_REQUEST for keep_by and for a repeat)"
    },
    {
      "source": "spec",
      "what": "the two 5-second waits are the spec's figures, accepted by the owner (questions Q8 and Q9); the spec says no paper states them",
      "effect": "TCS-086 to TCS-092 test them; a change to either figure means revising those cases"
    },
    {
      "source": "author",
      "what": "this run had the bot team's rules file, the user's global instructions and memory index, the owner's words as copied to it and the launching session's task message in context; they are outside the read scope",
      "effect": "no case rests on them beyond the owner's comment recorded in the spec"
    }
  ],
  "cases": [
    {
      "id": "TCS-001",
      "covers": [
        "ACT-01",
        "TSK-W2-02",
        "TSK-W2-04"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "A running service with a migrated store and test values for the shop and operator; no offer kept",
      "when": "The operator signs in, then sends the complete offer O with keep_by taken from the server_time of the sign-in reply",
      "then": "Sign-in is 200 with token and server_time; recordOffer is 200 with outcome recorded, problems [] and server_time as RFC 3339 UTC with Z; the store holds exactly one row with each part as sent and the confirmation true"
    },
    {
      "id": "TCS-002",
      "covers": [
        "ACT-01",
        "TSK-W2-02"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "A signed-in test operator and the test shop",
      "when": "A complete offer is sent whose parts hold non-English text and emoji, leading and trailing spaces, tabs and line breaks, a decomposed accent sequence, mixed case, and 1,000,000 characters in items",
      "then": "200 recorded; each of shop, items, price_or_discount and conditions in the row equals what was sent code point for code point, with no trimming, case change, normalisation or cut; start_date, end_date and the stock statement equal what was sent"
    },
    {
      "id": "TCS-003",
      "covers": [
        "ACT-01"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; one offer already kept",
      "when": "The same parts are sent under a new attempt_id",
      "then": "200 recorded and the store holds two rows"
    },
    {
      "id": "TCS-004",
      "covers": [
        "ACT-01"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "A signed-in test operator and the test shop",
      "when": "A complete offer is sent with stock_statements [held_until_end_date], end_date equal to start_date, and a start_date before today",
      "then": "200 recorded and the row holds held_until_end_date and both dates"
    },
    {
      "id": "TCS-005",
      "covers": [
        "ACT-02",
        "TSK-W2-02"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent four times for each of shop, items, price_or_discount and conditions: that part absent, empty, a single space, several spaces",
      "then": "Each is 422 refused with exactly one problem, MISSING_PART with that part (no UNKNOWN_SHOP for a shop that is not stated); no row"
    },
    {
      "id": "TCS-006",
      "covers": [
        "ACT-02"
      ],
      "boundary": "BEH-02",
      "path": "happy",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with items being only a tab, and again under a new attempt_id with conditions being only a line break",
      "then": "Each is 200 recorded and the row holds the character as sent"
    },
    {
      "id": "TCS-007",
      "covers": [
        "ACT-02"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with start_date, then end_date, as each of: absent, empty, spaces, 2027-02-30, 2027-13-01, 10-03-2027, 2027-3-1, a date with a time, a date with a space before it, and the word tomorrow",
      "then": "Each is 422 refused with MISSING_PART naming that date part, and no date-order problem that would need the unreadable date; no row"
    },
    {
      "id": "TCS-008",
      "covers": [
        "ACT-02"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with stock_statements absent, an empty array, and both contract values",
      "then": "Each is 422 with one problem, MISSING_PART with part stock_statements; no row"
    },
    {
      "id": "TCS-009",
      "covers": [
        "ACT-02",
        "ACT-11"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "One attempt is sent with no offer part, no stock statement and no confirmation, holding only attempt_id and keep_by",
      "then": "422 refused listing together MISSING_PART for each of shop, items, price_or_discount, conditions, start_date, end_date and stock_statements, and AGREEMENT_NOT_CONFIRMED; no row"
    },
    {
      "id": "TCS-010",
      "covers": [
        "ACT-02",
        "ACT-11"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with, in turn, each offer part, each date, stock_statements and shop_agreement_confirmed set to null; then with a number, boolean, object or array where a string belongs, and a string where the array belongs",
      "then": "Each is 422 with INVALID_REQUEST alone, even when other parts are also missing; nothing sent is echoed; no row"
    },
    {
      "id": "TCS-011",
      "covers": [
        "ACT-02"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with stock_statements holding one value twice, a value the contract does not name, a number, or null as an item",
      "then": "Each is 422 with INVALID_REQUEST alone; no row"
    },
    {
      "id": "TCS-012",
      "covers": [
        "ACT-05"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with attempt_id absent, null, a number, empty, without hyphens, in braces, one digit short or not hexadecimal; and with keep_by absent, null, a number, without an offset, a date only or not a date-time; and with keep_by naming a time still ahead but not written as RFC 3339: without hyphens and colons, as a week date, or without seconds",
      "then": "Each is 422 with INVALID_REQUEST alone; no row"
    },
    {
      "id": "TCS-013",
      "covers": [
        "ACT-05"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with an upper-case attempt_id and a keep_by written with a non-zero offset naming a time still ahead",
      "then": "200 recorded and one row"
    },
    {
      "id": "TCS-014",
      "covers": [
        "ACT-05",
        "ACT-09"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with extra fields the contract does not name, among them recorded_by and recorded_at with other values",
      "then": "200 recorded; the extra fields are ignored; the row holds the configured username and the service's own time of writing"
    },
    {
      "id": "TCS-015",
      "covers": [
        "ACT-03",
        "TSK-W2-02"
      ],
      "boundary": "BEH-03",
      "path": "happy",
      "given": "A signed-in test operator and the test shop, shop name configured with non-English letters",
      "when": "Offer O is sent with the shop name in another letter case (including the accented letters) and with spaces before and after",
      "then": "200 recorded and the row holds the shop words exactly as sent"
    },
    {
      "id": "TCS-016",
      "covers": [
        "ACT-03"
      ],
      "boundary": "BEH-03",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with another shop name, the known name with a word added, with one letter removed, and with an inner space doubled",
      "then": "Each is 422 with one problem, UNKNOWN_SHOP with part shop; no row"
    },
    {
      "id": "TCS-017",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "Shop time zone Asia/Kolkata; the service clock fixed at 2027-03-10T18:31:00Z, which is 2027-03-11 in the shop",
      "when": "Offer O is sent with end_date 2027-03-10 and start_date 2027-03-01",
      "then": "422 with END_DATE_PAST with part end_date; no row (the date is judged in the shop's zone, not UTC)"
    },
    {
      "id": "TCS-018",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "happy",
      "given": "Shop time zone Asia/Kolkata; clock fixed at 2027-03-10T18:29:00Z, which is 2027-03-10 in the shop",
      "when": "Offer O is sent with end_date 2027-03-10 and start_date 2027-03-10",
      "then": "200 recorded: an end date of today is accepted"
    },
    {
      "id": "TCS-019",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "happy",
      "given": "Shop time zone behind UTC (America/Los_Angeles); clock fixed at 2027-03-11T01:00:00Z, which is 2027-03-10 in the shop",
      "when": "Offer O is sent with start_date and end_date 2027-03-10",
      "then": "200 recorded"
    },
    {
      "id": "TCS-020",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with start_date after end_date, both in the future",
      "then": "422 with one problem, END_BEFORE_START with part end_date; no row"
    },
    {
      "id": "TCS-021",
      "covers": [
        "ACT-04"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with end_date yesterday in the shop and start_date today",
      "then": "422 listing both END_BEFORE_START and END_DATE_PAST, each with part end_date; no row"
    },
    {
      "id": "TCS-022",
      "covers": [
        "ACT-04",
        "ACT-02"
      ],
      "boundary": "BEH-04",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with start_date not a real date and end_date yesterday in the shop",
      "then": "422 listing MISSING_PART with part start_date and END_DATE_PAST with part end_date; no row"
    },
    {
      "id": "TCS-023",
      "covers": [
        "ACT-11"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with shop_agreement_confirmed absent, and with it false",
      "then": "Each is 422 with AGREEMENT_NOT_CONFIRMED; no row"
    },
    {
      "id": "TCS-024",
      "covers": [
        "ACT-11"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "Offer O is sent with shop_agreement_confirmed as the string true, the number 1, the number 0 and null",
      "then": "Each is 422 with INVALID_REQUEST alone; no row"
    },
    {
      "id": "TCS-025",
      "covers": [
        "ACT-03",
        "ACT-11",
        "ACT-02"
      ],
      "boundary": "BEH-08",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "One attempt has another shop name, empty items, an end date before the start date and in the past, and confirmation false",
      "then": "422 listing together UNKNOWN_SHOP with part shop, MISSING_PART with part items, END_BEFORE_START and END_DATE_PAST each with part end_date, and AGREEMENT_NOT_CONFIRMED; no row"
    },
    {
      "id": "TCS-026",
      "covers": [
        "ACT-05",
        "TSK-W2-02"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; the service reached over HTTP",
      "when": "A good token is sent to recordOffer with: broken JSON, bytes that are not UTF-8, very deeply nested JSON, an array, a string, a number, null, and an empty body",
      "then": "Each is 422 with outcome refused, INVALID_REQUEST alone and server_time; never 500 or the framework's own error shape; nothing sent is echoed; no row"
    },
    {
      "id": "TCS-027",
      "covers": [
        "ACT-05"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; the service reached over HTTP",
      "when": "The complete offer O is sent as bytes with no Content-Type, with text/plain and with a form Content-Type",
      "then": "Each is 422 with INVALID_REQUEST alone; no row"
    },
    {
      "id": "TCS-028",
      "covers": [
        "ACT-05",
        "ACT-08"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "No operator signed in; the service reached over HTTP",
      "when": "Sign-in is sent with broken JSON, non-UTF-8 bytes, deep nesting, a non-object, an empty body, a missing or wrong Content-Type, username or password absent, null or not a string",
      "then": "Each is 401 with outcome refused, UNAUTHORIZED and server_time; no token; nothing sent is echoed"
    },
    {
      "id": "TCS-029",
      "covers": [
        "ACT-05"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; the store write held before its commit",
      "when": "A new attempt is sent whose keep_by passes while the write is held",
      "then": "503 with outcome failed, problems [] and server_time, sent once the time left to keep_by has run out, while the write is still being held; no row"
    },
    {
      "id": "TCS-030",
      "covers": [
        "ACT-05",
        "ACT-12"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "A new, otherwise good attempt is sent with keep_by already past",
      "then": "503 failed with problems []; no row"
    },
    {
      "id": "TCS-031",
      "covers": [
        "ACT-05"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "A new attempt with a missing part and a keep_by already past is sent; then one breaking a request rule with a keep_by past",
      "then": "The first is 422 naming the missing part and the second 422 with INVALID_REQUEST alone; neither is 503; no row"
    },
    {
      "id": "TCS-032",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; the store cannot be reached or fails before any commit is sent",
      "when": "A new good attempt is sent",
      "then": "503 failed with problems [] at once; no internal detail in the reply; no row"
    },
    {
      "id": "TCS-033",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; the connection is lost around a commit that did keep the offer",
      "when": "The attempt is sent",
      "then": "No non-200 status is sent; once the store answers, 200 recorded; exactly one row"
    },
    {
      "id": "TCS-034",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; the connection is lost around a commit that did not keep the offer",
      "when": "The attempt is sent",
      "then": "503 failed with problems [] only after the store has been asked; no row, including none left by the asking"
    },
    {
      "id": "TCS-035",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; an unclear commit, and the store stays away, or answers the asking with a timeout or an error other than a uniqueness conflict, for longer than 10 seconds, then returns",
      "when": "The caller keeps the connection open while keep_by passes",
      "then": "No bytes reach the caller while unsettled, also after 5 seconds and after keep_by (the limit on looking up a kept offer does not settle an unclear commit); the asking repeats about 1 second apart with no fixed limit; after the store returns the reply is 200 or 503 as the row shows"
    },
    {
      "id": "TCS-036",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; an unclear commit still unfinished in the store",
      "when": "The service asks whether the offer is kept",
      "then": "No reply is sent while the first transaction is unfinished; after it commits the reply is 200, after it rolls back 503"
    },
    {
      "id": "TCS-037",
      "covers": [
        "ACT-06",
        "ACT-07"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; an unclear commit that did not keep, and a row with the same attempt_id and different parts kept before the store is asked",
      "when": "The asking meets the conflict",
      "then": "422 with INVALID_REQUEST alone; the kept row is unchanged"
    },
    {
      "id": "TCS-038",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real server process; an unclear commit not yet settled",
      "when": "The caller closes the connection",
      "then": "Nothing is sent and the asking of the store stops; no extra row is left"
    },
    {
      "id": "TCS-039",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real server process; an unclear commit not yet settled, the caller still connected",
      "when": "The service is told to stop",
      "then": "The connection closes with zero bytes of reply and the service finishes stopping"
    },
    {
      "id": "TCS-040",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real server process; a commit sent and not refused",
      "when": "An unexpected fault is raised, and separately the request is cancelled, once before the outcome is known and once after a successful commit",
      "then": "The caller receives no status and no bytes, never 500 or 503; the connection is closed"
    },
    {
      "id": "TCS-041",
      "covers": [
        "ACT-06"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "An attempt passing every other check is sent with U+0000, and with an unpaired surrogate, in each of items, price_or_discount and conditions",
      "then": "Each is 503 failed with problems []; no row; the character is never dropped or replaced"
    },
    {
      "id": "TCS-042",
      "covers": [
        "ACT-06",
        "ACT-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "A shop value holding U+0000 is sent; and an attempt with U+0000 in items and confirmation false",
      "then": "The first is 422 UNKNOWN_SHOP and the second 422 AGREEMENT_NOT_CONFIRMED; the refusals come before the unkeepable character; no row"
    },
    {
      "id": "TCS-043",
      "covers": [
        "ACT-06",
        "TSK-W2-01"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A test database whose encoding is not UTF8",
      "when": "The service is started against it",
      "then": "It refuses to start and records nothing"
    },
    {
      "id": "TCS-044",
      "covers": [
        "ACT-06",
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; a new attempt held after its write and before its commit is run",
      "when": "The commit runs after keep_by has passed",
      "then": "503 failed with problems []; no row"
    },
    {
      "id": "TCS-045",
      "covers": [
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; the database clock set hours ahead of, and separately hours behind, the service clock",
      "when": "A new attempt is sent in time by the service clock and committed within it",
      "then": "200 recorded and one row"
    },
    {
      "id": "TCS-046",
      "covers": [
        "ACT-12",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; the database clock set hours behind, and separately ahead of, the service clock",
      "when": "A new attempt is held past its keep_by (service clock) and then committed",
      "then": "503 failed and no row"
    },
    {
      "id": "TCS-047",
      "covers": [
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; offer O kept under an attempt_id",
      "when": "The same parts and confirmation true are sent again with the same attempt_id, its keep_by now past, and also with the attempt_id in the other letter case",
      "then": "200 recorded each time; still one row, with recorded_at and recorded_by unchanged"
    },
    {
      "id": "TCS-048",
      "covers": [
        "ACT-07"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; an offer kept whose end_date is now past in the shop's zone",
      "when": "It is sent again unchanged",
      "then": "200 recorded; one row, nothing written"
    },
    {
      "id": "TCS-049",
      "covers": [
        "ACT-07"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept",
      "when": "The same attempt_id is sent with each part changed in turn: shop (only its letter case), items (only a trailing space), price_or_discount, conditions, start_date, end_date, the stock statement, and with a part absent",
      "then": "Each is 422 with INVALID_REQUEST alone, a problem with no part member; the row is unchanged; no second row"
    },
    {
      "id": "TCS-050",
      "covers": [
        "ACT-07",
        "ACT-11"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept",
      "when": "The same parts are sent under the same attempt_id with confirmation false, and with it absent",
      "then": "Each is 422 with AGREEMENT_NOT_CONFIRMED; the row is unchanged"
    },
    {
      "id": "TCS-051",
      "covers": [
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16",
      "when": "Two identical sendings of one attempt arrive together, repeated many times with new attempt_ids",
      "then": "Both get 200 recorded and each attempt_id has exactly one row"
    },
    {
      "id": "TCS-052",
      "covers": [
        "ACT-07"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16",
      "when": "Two sendings with one attempt_id and different items arrive together",
      "then": "One is 200 recorded and the other 422 with INVALID_REQUEST alone; one row, holding the parts of the one answered 200"
    },
    {
      "id": "TCS-053",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "happy",
      "given": "The configured operator",
      "when": "The configured username and password are sent to sign-in, and the returned token is used on recordOffer",
      "then": "200 with token and server_time; the record request is not answered 401; the token is signed RS256 with the configured key, names the configured username and expires 12 hours after issue"
    },
    {
      "id": "TCS-054",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "The configured operator",
      "when": "Sign-in is sent with a wrong password, a wrong username, both wrong, the username in another letter case, the password with a space added, and empty values",
      "then": "Each is 401 with outcome refused, UNAUTHORIZED and server_time; the replies do not differ in a way that says which value was wrong; no token"
    },
    {
      "id": "TCS-055",
      "covers": [
        "ACT-08"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "The configured operator",
      "when": "Sign-in is sent with an unpaired surrogate in the username, and in the password",
      "then": "Each is 401 in the same shape; no 500"
    },
    {
      "id": "TCS-056",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "The test shop; no offer kept",
      "when": "recordOffer is sent with offer O and: no token, an empty or garbled token, a token signed with another key, an unsigned token (alg none), a token signed HS256 with the public key, a token with altered content, and a validly signed token naming another operator",
      "then": "Each is 401 refused with UNAUTHORIZED and server_time; no row"
    },
    {
      "id": "TCS-057",
      "covers": [
        "ACT-08"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "A token issued to the operator; the service clock under test control",
      "when": "It is used just before and just after 12 hours from issue",
      "then": "Before, the request is accepted; after, it is 401 UNAUTHORIZED and no row"
    },
    {
      "id": "TCS-058",
      "covers": [
        "ACT-08",
        "ACT-05",
        "TSK-W2-02",
        "TSK-W2-03"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "The service reached over a real server",
      "when": "A broken body and an offer with every part missing are sent with a refused token, then the same bodies with a good token",
      "then": "With the refused token each is 401; with the good token each is 422; no row"
    },
    {
      "id": "TCS-059",
      "covers": [
        "ACT-08",
        "ACT-07"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "An offer kept",
      "when": "It is repeated with the same attempt_id and no token",
      "then": "401; nothing says the offer is kept"
    },
    {
      "id": "TCS-060",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "Operator username and password hash both absent, and separately both blank; a token issued earlier with the same keys",
      "when": "The service is started; sign-in is tried and recordOffer is sent with the earlier token",
      "then": "It starts; every sign-in and token is 401; no row; one WARNING names both settings and holds no value"
    },
    {
      "id": "TCS-061",
      "covers": [
        "TSK-W1-03"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "A forced unexpected fault during sign-in",
      "when": "The configured values are sent",
      "then": "500 with no contract body and no internal detail; no password or token in the reply or logs"
    },
    {
      "id": "TCS-062",
      "covers": [
        "ACT-09",
        "TSK-W2-02"
      ],
      "boundary": "BEH-10",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; the service clock under test control",
      "when": "Offer O is recorded",
      "then": "The row's recorded_by is the configured username and recorded_at is the service's time of writing, with time zone"
    },
    {
      "id": "TCS-063",
      "covers": [
        "ACT-09"
      ],
      "boundary": "BEH-10",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; an empty store",
      "when": "Attempts answered 401, 422 (each kind) and 503 are made",
      "then": "The store holds no row and keeps no other record of them"
    },
    {
      "id": "TCS-064",
      "covers": [
        "ACT-10",
        "TSK-W2-02"
      ],
      "boundary": "BEH-11",
      "path": "negative",
      "given": "The running application, an offer kept",
      "when": "Its routes and generated API description are inspected, and reads and lists of offers and shops are tried with a good token and without",
      "then": "Only sign-in and recordOffer exist; the description has no default 422; no attempt returns an offer, a shop or who recorded it"
    },
    {
      "id": "TCS-065",
      "covers": [
        "ACT-10",
        "TSK-W2-02",
        "TSK-W2-04"
      ],
      "boundary": "BEH-11",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; all log output captured at the most detailed level",
      "when": "Distinctive values are sent through sign-in success and failure, a recorded offer, every refusal and a malformed body",
      "then": "No reply and no log line, including tracebacks, holds any submitted value, the recorded offer, the username, the password, its hash, a token or a key, with one exception: the 200 sign-in reply carries the token in its token field. No log line holds that token and no other reply does"
    },
    {
      "id": "TCS-066",
      "covers": [
        "ACT-13",
        "TSK-W1-02"
      ],
      "boundary": "BEH-03",
      "path": "negative",
      "given": "Valid test values except one of shop name or shop time zone: absent, blank, or (time zone) not an IANA name",
      "when": "The service is started",
      "then": "It refuses to start with an error that names that setting and not its value"
    },
    {
      "id": "TCS-067",
      "covers": [
        "ACT-13",
        "TSK-W1-02"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "Valid test values except a key: either path absent, blank, pointing to no file, to an unreadable file, to content that is not a key, or a public key that does not match the private key",
      "when": "The service is started",
      "then": "It refuses to start, naming the setting and never its value or key content"
    },
    {
      "id": "TCS-068",
      "covers": [
        "ACT-13",
        "TSK-W1-02"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "Only the operator username supplied, only the password hash supplied, or a hash that cannot be read",
      "when": "The service is started",
      "then": "It refuses to start, naming the setting and never its value"
    },
    {
      "id": "TCS-069",
      "covers": [
        "ACT-13",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "A well-formed hash of a different password is configured",
      "when": "The service is started and the intended password is used to sign in",
      "then": "It starts and sign-in is 401"
    },
    {
      "id": "TCS-070",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "happy",
      "given": "A test password given on standard input to the repo's password hash script, run twice",
      "when": "Each hash is configured and the operator signs in with the password",
      "then": "The two hashes differ (salted), neither holds the password, and sign-in is 200 with each"
    },
    {
      "id": "TCS-071",
      "covers": [
        "TSK-W1-02",
        "ACT-08"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "The repo's password hash script",
      "when": "It is run with a password as a command-line argument, with nothing that matches it on standard input",
      "then": "No hash that matches the argument is produced, and the argument is not printed"
    },
    {
      "id": "TCS-072",
      "covers": [
        "ACT-02",
        "TSK-W2-02"
      ],
      "boundary": "BEH-02",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; shop time zone Asia/Kolkata; the service clock fixed at 2027-03-01T06:00:00Z",
      "when": "Offer O with start_date 2027-03-01 and end_date 2027-03-20 is sent with start_date, then end_date, replaced by 10 March 2027 written in each of these ways, each under a new attempt_id: 20270310, 2027-W10-3, 2027W103, 2027-069, 2027/03/10, 2027.03.10, 10/03/2027, March 10 2027, 27-03-10, +2027-03-10, 2027-3-10, 2027-03-10T00:00:00Z, 2027-03-10Z, 2027-03-10+05:30, 2027-03-10 followed by a space, 2027-03-10 followed by a line break, and 2027-03-10 with its digits in full-width and in Arabic-Indic characters",
      "then": "Each is 422 refused with exactly one problem, MISSING_PART with the date part that was replaced; no row; no such value is read as the date it looks like (the same day written 2027-03-10 is accepted in either part)"
    },
    {
      "id": "TCS-073",
      "covers": [
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept",
      "when": "The same attempt_id is sent with start_date, then end_date, naming the same day in the eight-digit form without hyphens and in the week-date form",
      "then": "Each is 422 with INVALID_REQUEST alone, never 200 recorded; the row is unchanged; no second row"
    },
    {
      "id": "TCS-074",
      "covers": [
        "ACT-13",
        "TSK-W2-01"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "Valid test values except the database URL: absent or blank",
      "when": "The service is started",
      "then": "It refuses to start with an error that names that setting and not its value"
    },
    {
      "id": "TCS-075",
      "covers": [
        "ACT-01",
        "TSK-W2-01"
      ],
      "boundary": "BEH-01",
      "path": "happy",
      "given": "A throwaway PostgreSQL 16 database holding the store's schema",
      "when": "A complete row is written straight to the store with non-English text, emoji, leading and trailing spaces, line breaks and 1,000,000 characters in its text parts, and the store's definition is read",
      "then": "The row is kept with each value exactly as written; the columns, their types and not-null rules and the attempt_id primary key are as the spec's data section states; no text part has a length limit or an index"
    },
    {
      "id": "TCS-076",
      "covers": [
        "ACT-06",
        "ACT-07",
        "TSK-W2-01"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A throwaway PostgreSQL 16 database holding the store's schema and one row",
      "when": "Rows are written straight to the store, one at a time: with each column null, with the confirmation false, with a stock statement other than the two contract values, and with the attempt_id of the kept row",
      "then": "The store refuses each; it still holds only the first row, unchanged"
    },
    {
      "id": "TCS-077",
      "covers": [
        "ACT-12",
        "TSK-W2-01"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A throwaway PostgreSQL 16 database holding the store's schema; a write transaction whose time limit for keep_by, set on the database clock, has already passed, and another whose limit is ahead",
      "when": "A complete row is inserted in each and each is committed",
      "then": "Both inserts are accepted before the commit; the commit past its limit fails with the trigger's own error and leaves no row; the commit within its limit keeps its row"
    },
    {
      "id": "TCS-078",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "BEH-09",
      "path": "negative",
      "given": "The configured operator",
      "when": "A broken body and an offer with every part missing are sent to recordOffer with, in turn, a token signed with another key, an expired token and a validly signed token naming another operator, then with a good token",
      "then": "With each of the first three tokens each body is 401 refused with UNAUTHORIZED; with the good token neither is answered 401"
    },
    {
      "id": "TCS-079",
      "covers": [
        "ACT-08",
        "TSK-W1-02"
      ],
      "boundary": "BEH-09",
      "path": "happy",
      "given": "Operator username and password hash both absent, both blank, and one absent with the other blank; every other setting valid",
      "when": "The service is started",
      "then": "It starts; one WARNING names both settings and holds no value"
    },
    {
      "id": "TCS-080",
      "covers": [
        "ACT-08",
        "TSK-W1-02"
      ],
      "boundary": "BEH-09",
      "path": "happy",
      "given": "A test password given on standard input to the repo's password hash script, run twice",
      "when": "The service is started with each hash in turn and the operator username",
      "then": "The two hashes differ (salted), neither holds the password, and the service starts with each"
    },
    {
      "id": "TCS-081",
      "covers": [
        "ACT-10",
        "TSK-W1-01"
      ],
      "boundary": "BEH-11",
      "path": "negative",
      "given": "The service's logging set up as at start; all log output captured at the most detailed level",
      "when": "An unexpected fault carrying no submitted text in its message is logged with its traceback while distinctive values are held by the code that failed",
      "then": "No log line, including the traceback, holds any of those values"
    },
    {
      "id": "TCS-082",
      "covers": [
        "ACT-10",
        "TSK-W2-03"
      ],
      "boundary": "BEH-11",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; all log output captured at the most detailed level",
      "when": "Distinctive values are sent through a repeat with the same parts, a repeat with different parts, a repeat holding U+0000, a lookup of a kept offer that runs out of time, a store failure before the commit, an unclear commit, a commit with no answer and an unexpected fault forced after the commit was sent",
      "then": "No reply and no log line, including tracebacks, holds any submitted value, the recorded offer, the username, the password, its hash, a token or a key"
    },
    {
      "id": "TCS-083",
      "covers": [
        "ACT-02",
        "ACT-08",
        "ACT-11",
        "TSK-W2-02"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "A signed-in test operator and the test shop",
      "when": "These are sent: offer O with the confirmation false, and with it absent; offer O with a malformed attempt_id, with items null, and a broken JSON body; offer O with no token; and one attempt with another shop name, empty items and the confirmation false",
      "then": "The problem for AGREEMENT_NOT_CONFIRMED, INVALID_REQUEST and UNAUTHORIZED has no part member at all, neither null nor empty; in the last reply MISSING_PART carries part items and UNKNOWN_SHOP part shop while AGREEMENT_NOT_CONFIRMED beside them has no part member; no row"
    },
    {
      "id": "TCS-084",
      "covers": [
        "ACT-08",
        "TSK-W1-03"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "The configured operator",
      "when": "Sign-in is sent with a wrong password, and with a body that cannot be read",
      "then": "Each is 401 whose UNAUTHORIZED problem has no part member at all, neither null nor empty"
    },
    {
      "id": "TCS-085",
      "covers": [
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept",
      "when": "The same attempt_id is sent with U+0000, and then with an unpaired surrogate, in each of shop, items, price_or_discount and conditions, each with keep_by ahead and again with keep_by past",
      "then": "Each is 422 refused with INVALID_REQUEST alone, never 200, 500 or 503, and not UNKNOWN_SHOP for the shop; the row is unchanged; no second row"
    },
    {
      "id": "TCS-086",
      "covers": [
        "ACT-05",
        "TSK-W2-03"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held",
      "when": "With keep_by 2 seconds ahead, and again 8 seconds ahead, these are sent: offer O unchanged under its kept attempt_id, the same attempt_id with items changed, and offer O under a new attempt_id",
      "then": "Each is 503 failed with problems [] and server_time, sent at about its own keep_by (about 2 seconds, and about 8 seconds, not at 5), while the lookup is still held; the kept row is unchanged and no row is added, also after the store is let go"
    },
    {
      "id": "TCS-087",
      "covers": [
        "ACT-05",
        "TSK-W2-03"
      ],
      "boundary": "BEH-05",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held",
      "when": "With keep_by already past, these are sent: offer O unchanged under its kept attempt_id, the same attempt_id with items changed, and an attempt with a new attempt_id and empty items",
      "then": "Each is 503 failed with problems [] (not 200 and not 422), sent at about 5 seconds of waiting and not before, while the lookup is still held; the kept row is unchanged and no row is added"
    },
    {
      "id": "TCS-088",
      "covers": [
        "ACT-05",
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; offer O kept; the store's answer to the lookup of a kept offer held",
      "when": "Offer O is sent unchanged with keep_by past and the store is let answer after about 4 seconds; and again with keep_by 20 seconds ahead and the store let answer after about 8 seconds",
      "then": "Each is 200 recorded once the store answers; one row, unchanged"
    },
    {
      "id": "TCS-089",
      "covers": [
        "ACT-05",
        "ACT-07",
        "TSK-W2-03"
      ],
      "boundary": "BEH-07",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; two sendings of one attempt with keep_by a few seconds ahead, ordered so that the second finds nothing kept, the first then keeps the offer, and the second meets the uniqueness conflict at its write",
      "when": "The store's answer is held when the second sending looks up the kept offer after the conflict",
      "then": "The second is 503 failed with problems [] at about its keep_by, while the lookup is still held; the first is 200 recorded; exactly one row, the first one's"
    },
    {
      "id": "TCS-090",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; the store keeps the offer at commit but its answer never reaches the service, the connection staying open and silent",
      "when": "A new good attempt is sent with keep_by 60 seconds ahead",
      "then": "The store is not asked and no reply is sent before 5 seconds without an answer; the asking starts on a new connection at about 5 seconds, well before keep_by; the reply is 200 recorded; exactly one row"
    },
    {
      "id": "TCS-091",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "negative",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; the commit gets no answer, the connection stays open and the first transaction stays unfinished",
      "when": "A new good attempt is sent with keep_by 60 seconds ahead, the caller stays connected, and after more than 10 seconds the first transaction is, in one run, committed and, in another, rolled back",
      "then": "No bytes reach the caller while the transaction is unfinished, also after 5 seconds; then the reply is 200 recorded with one row when committed, and 503 failed with problems [] with no row when rolled back"
    },
    {
      "id": "TCS-092",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-06",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; a real PostgreSQL 16; the answer to the commit delayed by about 4 seconds",
      "when": "A new good attempt is sent with keep_by 60 seconds ahead",
      "then": "200 recorded once the answer arrives; the store is never asked on a new connection (no second insert); exactly one row"
    },
    {
      "id": "TCS-093",
      "covers": [
        "ACT-06",
        "TSK-W2-03"
      ],
      "boundary": "BEH-05",
      "path": "happy",
      "given": "A signed-in test operator and the test shop; a real server process; the offer known to be kept and its reply not yet sent, reached once by a commit that succeeded and once by an unclear commit that the asking found kept",
      "when": "The service is told to stop before it replies, the caller still connected",
      "then": "The caller receives 200 recorded with problems [] and server_time, complete; the connection is not dropped without a status; exactly one row; the service finishes stopping"
    }
  ],
  "not_covered": [],
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass"
  }
}
```
