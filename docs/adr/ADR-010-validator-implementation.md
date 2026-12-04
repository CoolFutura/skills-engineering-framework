# ADR-010: Static validation implementation

**Status:** Implementation decision implementing accepted P03-01–06; candidate for human review
**Date:** 2026-12-04

## Decision

Use a directory-content identity with versioned length-prefixed SHA-256 framing, safe read-only inventory and no exclusions. Use central independently versioned Draft 2020-12 schemas with an offline registry. Separate trusted deterministic checks from explicit evidence-based semantic assessments. Bind a semantic review to package, request and policy digests and repeat deterministic inspection at finalization.

Use a versioned rule applicability matrix and criterion weights; applicable unassessed weight remains in the denominator, partial credit is 0.5, and coverage is separate. Require 90% weighted coverage and full applicable mandatory checks, the risk-tier threshold and no unresolved blockers or majors. No automatic waiver. Evaluate highest supported risk trigger, treating unresolved material uncertainty conservatively. Distinguish external format checks from SEF controls, and static validation from behavior and release.

## Alternatives and consequences

A ZIP checksum would depend on packaging metadata; a single model score would be irreproducible; full deterministic interpretation would falsely claim semantic certainty. A complete catalog is not required for useful partial results, but absence of conflict evidence is not proof of absence. A bounded POSIX descriptor-based inventory is preferred to silently following links; other runtime platforms require verification or return an inconclusive result. The built standalone skill uses generated pinned snapshots, not manually maintained duplicate sources. General distribution, waivers, behavioral execution and release authorization remain future phases.

See docs/validation/package-identity.md, [specification](../../SPECIFICATION.md), [ADR-003](ADR-003-interface-contracts.md), [ADR-005](ADR-005-release-policy.md), [ADR-009](ADR-009-quality-standards.md).
