# Architecture

Standards version: 1.0.0

Source: [Specification](../SPECIFICATION.md), sections 2,3,4,5,6,13,14; ADR 002,003,004,005,007,008. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-ARC-001 — Package

MUST — Require SKILL.md, manifest.yaml, CHANGELOG.md and INCIDENTS.md; deliver proposed evaluation cases. Create conditional resources only where justified.

## SEF-ARC-002 — External resources

MUST — Keep profiles, credentials, mutable runtime data, operational reports, catalog and orchestration external by default; bundle only explicitly approved portable static defaults.

## SEF-ARC-003 — Placement

MUST — Keep procedural branches in SKILL.md, decision criteria in references, preferences in profiles, deterministic logic in scripts and interface definitions in contracts.

## SEF-ARC-004 — Dependencies

MUST — Declare direct required and optional dependencies and runtime requirements; reject cycles; stop affected operations on missing required dependencies and document contract-preserving degraded modes for optional ones.

## SEF-ARC-005 — Independent roles

MUST — Creator authors new candidates; Updater authors changed candidates; Validator and Evaluator are read-only on source. Evaluator may use isolated copies. No direct chaining required; workflows own sequencing.

## SEF-ARC-006 — Migration

MUST — Retain Creator V1 independent checks until Validator replacement exists; keep generation self-checks after extraction.

## SEF-ARC-007 — Canonical resources

MUST — Bundle exact pinned versions of shared resources automatically at build; avoid divergent copies or mandatory remote runtime lookup.

## SEF-ARC-008 — Storage authority

MUST — Keep operational evidence and release records external; derive catalog from authoritative manifests, reports and release records. Isolate confidential evidence and retain required release evidence.

## SEF-ARC-009 — Capability fit

MUST — Select available authorized equivalent tools; ask about material cost, security, functionality or permission choices. If unavailable, use declared contract-preserving fallback or report blocker.

## SEF-ARC-010 — Compatibility

MUST — Distinguish format, procedural, operational and behavioral portability; report verified, partial, incompatible or untested only with evidence or explicit absence thereof.

## SEF-ARC-011 — Installation

MUST — Verify integrity and approved source, prerequisites and conflicts; require explicit installation/update authorization, no silent overwrite or rename; activation separate. Hash alone is not authenticity.

## SEF-ARC-012 — Scripts

SHOULD — Document invocation, dependency versions, contracts and errors; minimize technical dependencies.

## SEF-ARC-013 — Safe inspection

MUST NOT — Execute imported code merely to inspect it.
