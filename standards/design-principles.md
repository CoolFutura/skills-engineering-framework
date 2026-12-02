# Design Principles

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 2; ADR 007,008,009. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-DES-001 — Procedural purity

MUST — Keep reusable procedure, sequence and control flow separate from domain knowledge and business decision criteria.

## SEF-DES-002 — Responsibility

MUST — Define one coherent reusable task with explicit boundaries; do not fragment coherent steps unnecessarily.

## SEF-DES-003 — Separation

MUST — Assign instructions, knowledge, preferences, computations, interfaces and operational data to their responsible components.

## SEF-DES-004 — Determinism

SHOULD — Use reliable code for stable computations and transformations; reserve model judgment for ambiguity.

## SEF-DES-005 — Evaluability

MUST — Define observable acceptance conditions and proposed cases before claiming readiness.

## SEF-DES-006 — Context efficiency

SHOULD — Use progressive disclosure; remove obsolete instructions, redundancy and contradictory exceptions.

## SEF-DES-007 — Traceability

MUST — Identify versions, evidence, changes, incidents and applicable tests; diagnose root cause before correction.

## SEF-DES-008 — Safety

MUST — Use least privilege, bounded retries, explicit authorization and stopping conditions; never fabricate success.

## SEF-DES-009 — Proportionality

MUST — Separate complexity-driven design effort from consequence-driven criticality.

## SEF-DES-010 — Collaboration

MUST — Resolve material requirements jointly with the user under SEF-ELI rules.

## SEF-DES-011 — Authority

MUST — Maintain a single authoritative source for each rule or record; generate secondary representations.

## SEF-DES-012 — Independence

MUST — Separate authorship, independent assessment, orchestration and human approval; preserve immutable releases.

## SEF-DES-013 — Portability

MUST — Keep framework meta-skill procedures agent-, model- and tool-implementation-independent; generated skills may use justified specific technologies.

