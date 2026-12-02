# Maintenance

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 3,8,12,13; ADR 001,002,004,005,007. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-MNT-001 — Initial version

MUST — Initialize new skills at 1.0.0 with consistent metadata/manifest and dated changelog, empty incidents; never invent history.

## SEF-MNT-002 — Versioning

MUST — MAJOR for incompatible intended behavior/contracts, MINOR for backward-compatible capabilities, PATCH for correction preserving intended contract.

## SEF-MNT-003 — Changelog

MUST — Record version/date, changes, reasons, affected files, linked incidents and test status.

## SEF-MNT-004 — Incidents

MUST — Use unique non-reused incident IDs; record affected version/digest, date, severity/status, sanitized context, observed/expected behavior, evidence pointer, cause or unknown, resolution and regression verification.

## SEF-MNT-005 — Immutability

MUST — Keep released package immutable; working incident tracker can evolve without forcing release; next release includes updated snapshot; retain exact affected identity.

## SEF-MNT-006 — Diagnosis

MUST — Route root cause to procedure, reference, profile, script, data source, infrastructure, workflow/config or environment owner; investigate unknowns rather than speculative changes.

## SEF-MNT-007 — Update

MUST — Inspect source and evidence, assess impact on contracts, dependencies, triggers, permissions, risk and tests; authorize material changes, modify working copy only and deliver change report with regression cases.

## SEF-MNT-008 — Revalidation

MUST — Rerun structural checks after changes and impact-based design/behavior checks; reuse evidence only with explicit provenance and justification.

## SEF-MNT-009 — Closure

MUST — Close incidents only after appropriate verification or eligible documented exception; preserve rollback and immutable releases. Rollback does not undo external effects.

## SEF-MNT-010 — Governance

MUST — Use dedicated branches and PRs with human approval before merge; major architecture changes require ADRs; agents cannot self-authorize release or merge.

## SEF-MNT-011 — Standards evolution

MUST — Version shared standards independently, maintain changelog and incidents, pin snapshots, analyze migration impact and revalidate affected components; never silently update old packages.

