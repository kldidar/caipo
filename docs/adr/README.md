# Architecture Decision Records

An ADR records one architecturally significant decision: what was decided, why, and what it costs.

## Index

Nine ADRs were accepted by the project owner on 2026-10-02, ADR-0015 and ADR-0016 on 2026-10-03, ADR-0017 on 2026-10-04, ADR-0018 on 2026-10-09, ADR-0019 on 2026-10-11, ADR-0020 on 2026-10-30, ADR-0021 and ADR-0022 on 2026-11-03, and ADR-0004 and ADR-0011, after the spike of B4 and B21, on 2026-11-05, ADR-0023 on 2026-11-11, ADR-0006, ADR-0024, and ADR-0025 on 2026-11-15, ADR-0026 on 2026-11-25, and ADR-0027 on 2026-11-30. Two remain Proposed; the last column says what stands between each of those and acceptance.

| ADR | Title | Status | Needs before acceptance |
|---|---|---|---|
| [0001](0001-modular-monolith.md) | Modular monolith on Django | Accepted | — |
| [0002](0002-postgresql-system-of-record.md) | PostgreSQL as system of record | Accepted | — |
| [0003](0003-vector-search.md) | Vector search with pgvector and hybrid retrieval | Proposed | Embedding model decision; retrieval spike (B15) |
| [0004](0004-asynchronous-jobs.md) | Job system: no library in the isolated workers, django-tasks for trusted work | Accepted | — (accepted on 2026-11-05 after the spike of B4 and B21, [report](../reports/spike-c1-job-system-and-isolation.md); replaces the proposal of Celery with Redis; nothing is installed before Phase 2 builds it) |
| [0005](0005-evidence-and-provenance-model.md) | Evidence and provenance model | Accepted | — (amended before ratification) |
| [0006](0006-ai-provider-abstraction.md) | AI provider abstraction | Accepted | — (accepted on 2026-11-15 with [ADR-0025](0025-demonstrator-assistants.md), for the interface it decides; the research platform's provider, embedding model, and budget are decided before Phase 5, in an ADR of their own) |
| [0007](0007-authentication.md) | Authentication and access model | Accepted | — (rule 3, no self-registration, superseded by [ADR-0021](0021-registration-for-the-reader-role.md)) |
| [0008](0008-deployment-strategy.md) | Deployment strategy | Proposed | Hosting decision (B17): a concrete proposal and its [comparison](../reports/deployment-options-2026-11.md) of 2026-11-11 await the owner; ADR-0011, the isolation mechanism, was accepted on 2026-11-05. CI on GitHub Actions was approved separately as Phase 1 tooling and does not depend on this ADR. |
| [0009](0009-untrusted-content-handling.md) | Untrusted content handling: principles | Accepted | — |
| [0010](0010-web-interface-and-api.md) | Web interface and API style | Accepted | — |
| [0011](0011-worker-isolation-mechanism.md) | Worker isolation mechanism | Accepted | — (accepted on 2026-11-05 after the spike, which demonstrated its eleven requirements; Phase 2 demonstrates them again against its deployed configuration; production specifics wait for ADR-0008) |
| [0012](0012-authorization-and-role-event-integrity.md) | Authorization and role event integrity | Accepted | — (amended on 2026-10-02 for the first-Administrator bootstrap) |
| [0013](0013-authentication-core-and-first-administrator-bootstrap.md) | Authentication core and first-Administrator bootstrap | Accepted | — |
| [0014](0014-totp-mfa-and-authentication-assurance.md) | TOTP multi-factor authentication and authentication assurance | Accepted | — (amended on 2026-10-03: enrolment for Reviewer and Administrator accounts needs an Administrator's approval, and the first Administrator's second factor is set up by the bootstrap; key management in production waits for ADR-0008) |
| [0015](0015-account-lifecycle-and-email-verification.md) | Account lifecycle, provisioning by an Administrator, and email verification | Accepted | — (the email delivery service in production waits for ADR-0008; point 8, no registration, superseded by [ADR-0021](0021-registration-for-the-reader-role.md)) |
| [0016](0016-password-reset.md) | Password reset by email | Accepted | — (accepted before its implementation, which followed; the email delivery service in production waits for ADR-0008) |
| [0017](0017-account-recovery.md) | Account recovery after loss of the second factor | Accepted | — (accepted before its implementation; it changes points of ADR-0014, which it names; the operational audit trail and instructions for its break-glass command, and email delivery in production, wait for ADR-0008) |
| [0018](0018-registry-and-general-audit-record.md) | Registry and the general audit record | Accepted | — (accepted on 2026-10-09 before its implementation, which is in increments: the audit foundation is built, and the registry is built: Country and Language, and Institution and InstitutionName; [ADR-0019](0019-phased-registry-implementation.md), accepted on 2026-10-11, built the rest of the registry in two increments, supersedes one statement of this ADR, records one test-only exception to its point 2, and states the code forms its point 7 leaves unspecified) |
| [0019](0019-phased-registry-implementation.md) | Phased registry implementation | Accepted | — (accepted on 2026-10-11 before its implementation, which the project owner starts increment by increment: Increment 2, Country and Language, and Increment 3, Institution and InstitutionName, are built. It sets the order in which the registry of [ADR-0018](0018-registry-and-general-audit-record.md) is built, Country and Language before Institution and InstitutionName; supersedes one statement of ADR-0018, that the first registry migration creates all four tables; records one test-only exception to its point 2; states the forms of the language code and the script code, which its point 7 requires to be checked and does not specify; and adds the rules for delivering and testing each increment) |
| [0020](0020-demonstrator-track.md) | Demonstrator track ahead of the research gates | Accepted | — (decided by the project owner on 2026-10-30 for the delivery sprint of 2026-10-30 to 2026-11-06, and kept open by the owner after the sprint, within the same limits, until the Phase 2 gate is READY; builds reduced, labelled forms of `sources`, `policies`, `indicators`, and `research` with every record classed `demonstration` or `reference`; changes no gate status and closes no blocker; point 3 is amended for one public instance by [ADR-0024](0024-public-demonstration-instance.md), and its exclusion of an assistant by [ADR-0025](0025-demonstrator-assistants.md)) |
| [0021](0021-registration-for-the-reader-role.md) | Registration on the site, for the Reader role | Accepted | — (decided by the project owner on 2026-11-03; supersedes ADR-0007 rule 3 and ADR-0015 point 8; email delivery in production waits for ADR-0008) |
| [0022](0022-contributed-articles.md) | Contributed articles, published after review | Accepted | — (decided by the project owner on 2026-11-03, with CC BY 4.0 as the licence of a contributed text; a second exception to the Phase 1 gate beside ADR-0020; changes no gate status and closes no blocker) |
| [0023](0023-registry-citations.md) | Where a registry name or date comes from | Accepted | — (accepted by the project owner on 2026-11-11 before its implementation, which followed the same day; Blueprint P-11, diagnostic finding I3) |
| [0024](0024-public-demonstration-instance.md) | A public demonstration instance on free hosting | Accepted | — (accepted on 2026-11-15; its checks before the link is given out are done when the instance is built; point 7, the client address, is superseded by [ADR-0026](0026-client-address-from-the-edge.md)) |
| [0025](0025-demonstrator-assistants.md) | An evidence-bound assistant and a help assistant in the demonstrator | Accepted | — (accepted on 2026-11-15, with ADR-0006) |
| [0026](0026-client-address-from-the-edge.md) | The public instance takes the client address from the edge's header | Accepted | — (accepted on 2026-11-25, after the measurement of Day 47; the measurement is made again before the link is given out) |
| [0027](0027-sign-in-with-google-for-readers.md) | Registration and sign-in with Google, for Readers | Accepted | — (accepted on 2026-11-30, before its implementation; development only: the public instance needs an ADR of its own; changes parts of ADR-0007, 0012, 0013, 0016 and 0021) |

## Statuses

Only these four statuses are used. A status line contains the status word and nothing else.

| Status | Meaning |
|---|---|
| Proposed | A recommendation exists. It has not been ratified by the project owner, or something must be investigated first. Do not build on it. |
| Accepted | Ratified by the project owner. Implementation follows it. |
| Superseded | Replaced by a later ADR, which is named. |
| Rejected | Considered and not adopted. Kept for the record. |

An architect or an AI agent can propose. Only the project owner accepts.

## Process

1. Copy [0000-template.md](0000-template.md) to the next number with a short hyphenated title.
2. Start as Proposed. State what must be true for it to be accepted.
3. Review in a pull request.
4. On acceptance by the project owner, change the status and date, remove or resolve the open points, and update the index here and in the project specification.
5. An accepted ADR's decision is not edited. To change a decision, write a new ADR that supersedes it. Typo fixes and added links are fine. The one exception is an amendment decided by the project owner: it is added as a dated section, and each point it changes says so and says what it replaced.
6. An accepted ADR has no unresolved open points. If part of a decision is unproven, split it into its own Proposed ADR.

## When an ADR is needed

- Adding or replacing a datastore, framework, external service, or significant dependency
- Changing a security boundary
- Changing the app layering or module boundaries
- Changing how provenance, evidence, or claims are represented
- Changing the AI pipeline's guarantees
- Anything costly to reverse
