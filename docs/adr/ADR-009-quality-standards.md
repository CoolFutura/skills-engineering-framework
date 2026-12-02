# ADR-009: Quality standards, adaptive rigor and collaborative design

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-009

## Context

A professional methodology must produce assessable skills while supporting users who have only an informal idea.

## Alternatives considered

Normative versus advisory rules; weighted versus equal or checklist scoring; fixed versus tiered thresholds; global model score versus granular assessment; risk versus complexity; strict or autonomous elicitation; rigid length limits; fixed or extensible standards.

## Decision

Use MUST, MUST NOT, SHOULD and MAY with stable rule IDs. Adopt ten weighted dimensions totaling 100 and initial thresholds Basic 80, Standard 85, Critical 90. Assess elementary criteria and compute score deterministically. Exclude justified not-applicable criteria and normalize; disclose coverage and unknowns. Determine criticality from consequences, sensitivity, reversibility, external effects, financial exposure and autonomy, not complexity. Creator proposes and justifies classification after qualification and before detailed design, seeks user arbitration for material uncertainty; Validator checks classification; Updater reassesses on every update. Ask for essential missing facts, disclose noncritical assumptions. Use indicative size targets, not arbitrary hard limits. Keep non-derogable core plus stricter project extensions. Calibrate based on real evidence. Adopt collaborative skill design: guided, specification-driven and reference-based entry modes; adaptive requirement elicitation, user/Creator responsibility split, design review before generation.

## Consequences and implementation boundaries

User owns business requirements, preferences and chosen technologies; Creator owns engineering guidance. Do not fabricate missing business rules. User may challenge classification with evidence or reduce scope, but cannot evade core requirements; artificial downgrades block release. Add requirement-elicitation.md to shared standards and upgrade Creator. Exact granular scoring, coverage gates, risk mapping and calibrated thresholds remain implementation work; examples are not measured results.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
