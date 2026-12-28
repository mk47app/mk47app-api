---
status: proposed
date: 2026-12-28
concern: security-model
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes:
---

# mk47app-api issues its own RS256 sign-in token

## Context and Problem Statement

Requirement REQ-08 (anyone else is refused) and REQ-09 (who and when are kept) need the service to know who asks to
record. Contract CTR-01 (recording an offer) has a sign-in that returns a signed token, and the signed solution
(mk47app-design `docs/solution/INIT-MK47APP-002.md`, decision SLD-01) has mk47app-api issue it. The repo's rule
(`constitution/architecture.mdc`, section JWT verification) says a separate identity service issues tokens and other
services only verify them. The programme has no identity service. The signing method, the key and the lifetime are
not set by any signed paper.

## Decision Drivers

* The rule's RS256 check with a public key file should stay as it is.
* A later identity service should be able to take over issuing.
* No key or secret has a default, and none is committed.

## Considered Options

* RS256 with a private and a public key file
* HS256 with one shared secret

## Decision Outcome

Chosen option: "RS256 with a private and a public key file", because it departs from the rule only in who issues.

mk47app-api is the issuer for this item. It signs with the private key file and checks with the public key file, both
supplied by path with no default. It refuses to start if either is missing or unusable. The private key is never
committed. The token names the test operator's configured username, never a real person's name, and lasts 12 hours,
after which it is answered 401 and the operator signs in again. The check also requires the named username to be the
configured one.

### Consequences

* Good, because a later identity service changes the key that is checked and not the method.
* Bad, because this service departs from the rule that only an identity service issues tokens.
* Bad, because two key files have to be made and supplied for each place the service runs.

### Confirmation

Acceptance tests ACT-08 and ACT-13 of INIT-MK47APP-002: only a token signed with the private key,
unexpired and naming the configured operator is accepted, and the service does not start without both keys.

## Pros and Cons of the Options

### RS256 with a private and a public key file

* Good, because the check is the one the rule already describes.
* Bad, because there are two files to set up.

### HS256 with one shared secret

* Good, because there is one value to set up.
* Bad, because it departs from the rule's RS256 check as well, and whatever can check a token can also make one.

## More Information

REQ-08, REQ-09, contract CTR-01, spec decision SDC-02, question Q1. The answer to Q1 was given by someone acting for
the tech lead, so this record stays proposed until the tech lead confirms it. The 12-hour lifetime is an assumption
(ASM-25), to be settled again before real shops or staff use the product.
