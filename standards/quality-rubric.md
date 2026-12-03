# Quality Rubric

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 8,9; ADR 005,009. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-QLT-001 — Dimensions

MUST — Use ten dimensions totaling 100 points: purpose/scope/discoverability 10; procedure 15; contracts 15; separation 10; reliability 10; safety 10; context efficiency 10; evaluability 10; maintenance 5; dependency/environment fit 5.

## SEF-QLT-002 — Thresholds

MUST — Apply initial thresholds Basic 80, Standard 85, Critical 90; project extensions may strengthen them. These are not empirically calibrated guarantees.

## SEF-QLT-003 — Granularity

MUST — Assess elementary criteria linked to rule IDs using compliant, partially_compliant, non_compliant, not_applicable or not_assessed; calculate scores deterministically, not by global intuitive judgment.

## SEF-QLT-004 — Coverage

MUST — Exclude justified not-applicable weights and normalize against applicable weight; disclose coverage and unknowns separately; unassessed criteria cannot receive full credit or satisfy mandatory gates.

## SEF-QLT-005 — Gates

MUST — Report Blocker, Major, Minor, Observation separately from normative strength. No score or waiver overrides non-derogable requirements; Blockers never waived.

## SEF-QLT-006 — Findings

MUST — Report exact location, rule ID, evidence, severity, remediation suggestion and limitations; distinguish deterministic checks and semantic judgment.

## SEF-QLT-007 — Fit

MUST — Assess generated skills against actual target context; justified specific technologies do not lose dependency-fit points. Apply additional procedural portability to framework meta-skills.

## SEF-QLT-008 — Calibration

MUST — Calibrate with actual evaluations, incidents and feedback through reviewed changes; static quality is not behavioral evidence or release permission.

## Implementation boundary

Exact elementary weights, partial-credit mapping, coverage gates and rounding belong to phase 03. This document is not a scoring implementation.
