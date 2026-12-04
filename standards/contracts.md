# Contracts

Standards version: 1.0.0

Source: [Specification](../SPECIFICATION.md), sections 4.2,4.3,11; ADR 003. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-CON-001 — Inputs

MUST — Define meaning, source, required/optional status, format, validation, precedence and missing-data handling.

## SEF-CON-002 — Outputs

MUST — Define shape, destination, fields, permitted values, evidence, success, failure and partial outcomes; units, identifiers and nulls where relevant.

## SEF-CON-003 — Unknowns

MUST — Never invent critical values or permissions; ask or stop affected operations; disclose shortfalls; unknown is not false unless explicitly defined.

## SEF-CON-004 — Schemas

SHOULD — Use central independently versioned JSON Schemas for machine-consumed interfaces.

## SEF-CON-005 — Format authority

MUST — Markdown for procedures and records, YAML for editable configuration and manifest, JSON for machine exchanges; JSON reports authoritative and Markdown derived systematically.

## SEF-CON-006 — Manifest

MUST — Record schema, skill name/version, framework/standards versions, criticality, direct dependencies and capability/runtime requirements; discovery frontmatter and manifest have distinct authorities; check duplicated values.

## SEF-CON-007 — Identity

MUST — Identify packages by name, version and canonical SHA-256 content digest; reports refer to exact identity and applicable standards, policy and schema versions. Keep digest out of self-referential fields.

## SEF-CON-008 — Workflow contracts

MUST — Define idempotency, propagation and handoff ownership where relevant; keep status and operational reports outside packages.

## SEF-CON-009 — Interfaces

MUST — Specify contracts before implementing producers/consumers: manifest, design, candidate handoff, validation report, evaluation spec/report, incident, change request/report, release record and catalog entry. Exact schemas remain phase 03 or relevant consumer phase work.

## SEF-CON-010 — Structured validation

MUST — Validate JSON and parsed YAML whenever an applicable schema exists.

## SEF-CON-011 — Schema snapshots

MUST — Bundle the exact required schema versions at build time.
