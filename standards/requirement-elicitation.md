# Requirement Elicitation

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 4.2,6.1,6.4; ADR 007,009. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-ELI-001 — Entry mode

MUST — Infer guided creation, specification-driven creation or reference-based creation from available inputs; do not force mode selection.

## SEF-ELI-002 — Discovery

MUST — Inspect existing context before asking; identify task, audience, triggers, exclusions, expected outcome, target environment and constraints.

## SEF-ELI-003 — Ownership

MUST — User owns objectives, business rules, preferences, imposed technologies and unresolved functional decisions; jointly define procedure, scope and contracts; Creator owns engineering guidance, architecture, proposed classification and test design.

## SEF-ELI-004 — Material gaps

MUST — Ask focused questions on missing or conflicting material facts, permissions and requirements; never invent them or repeat answered questions.

## SEF-ELI-005 — Technique

SHOULD — Adapt questions to maturity, complexity and risk; present examples, alternatives and consequences rather than demand a complete specification from the user.

## SEF-ELI-006 — Assumptions

MUST — Disclose reversible low-risk assumptions; seek confirmation of consequential choices. If essential requirements remain unresolved, stop affected generation.

## SEF-ELI-007 — Classification

MUST — Qualify the task, then propose criticality before detailed design; resolve material uncertainty with user or conservative controls.

## SEF-ELI-008 — Design review

MUST — Present scope, procedure, branches, resource placement, contracts, permissions, risks, proposed cases and material assumptions before generation; resolve outstanding structural decisions. Critical design and permission boundaries require explicit approval.

## SEF-ELI-009 — Completion

MUST — Capture confirmed decisions, rationale, outstanding issues and relevant evidence; do not present unresolved material requirements as agreed. Reuse this process for new requirements in maintenance.

