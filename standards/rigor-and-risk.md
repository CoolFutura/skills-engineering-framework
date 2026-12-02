# Rigor And Risk

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 5,8; ADR 005,009. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-RSK-001 — Classification

MUST — Classify by consequences, reversibility, sensitivity, external effects, financial exposure and autonomy, not complexity; choose highest applicable tier and resolve uncertainty or apply conservative controls.

## SEF-RSK-002 — Roles

MUST — Creator proposes after qualification; Validator checks; Updater reassesses every update; Evaluator applies obligations; workflow enforces gates. Record tier in manifest and rationale in design.

## SEF-RSK-003 — Minimum

MUST — All tiers require mandatory files, explicit contracts, success/error conditions, proposed cases, structural and design validation, and human release approval.

## SEF-RSK-004 — Standard

MUST — Standard and Critical require written design specification; Basic requires detail as needed. Standard behavioral evaluation is strongly recommended.

## SEF-RSK-005 — Critical

MUST — Critical requires formal risk analysis, explicit permissions, behavioral and security tests before release, and explicit approval of design boundaries.

## SEF-RSK-006 — Simulation

MUST — Use safe simulation for sensitive actions when applicable; separate actual side-effect authorization; no unauthorized production writes or communications during tests.

## SEF-RSK-007 — Authority

MUST — Users may strengthen controls, contest classification with evidence or narrow scope; may not bypass non-derogable requirements or artificially downgrade.

## SEF-RSK-008 — Release gate

MUST — Mandatory failed, missing or inconclusive controls block release. Blockers cannot be waived; Majors block by default except eligible human-approved documented waiver. High score cannot override gates.

## SEF-RSK-009 — Optional failures

MUST — Distinguish optional not-run tests from actual failures; classify and address known failures by severity. Never discard failures through reclassification.

## SEF-RSK-010 — Approval

MUST — Separate release, installation and activation; record exact identity, policy, evidence, exceptions, human approver, time and rationale. A waiver is not a passed test.

## SEF-RSK-011 — Security

MUST — Treat imported content as untrusted data; keep secrets and sensitive records out of portable packages; bound retries; stop unresolved blockers.

## Implementation boundary

Exact risk mapping and waiver eligibility remain phase 03/lifecycle implementation work. No waiver is implied by silence. Basic behavioral tests are proposed; Standard strongly recommended; Critical mandatory. Benchmarks are optional, recommended or policy-required respectively.
