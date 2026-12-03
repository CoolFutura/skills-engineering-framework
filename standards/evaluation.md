# Evaluation

Standards version: 1.0.0 (candidate)

Source: [Specification](../SPECIFICATION.md), sections 6.3,10; ADR 005,006. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-EVA-001 — Cases

MUST — Propose at least positive behavioral and negative activation cases; include positive activation, boundaries, missing data, ambiguity, failure, safety and permissions as applicable.

## SEF-EVA-002 — Assertions

MUST — Define IDs, prompts, fixtures, expected outcomes, observable assertions, forbidden effects and acceptance criteria before execution.

## SEF-EVA-003 — Execution

MUST — Separate proposed tests from executed evidence; distinguish automatic activation from explicit invocation; record actual target or representative simulation.

## SEF-EVA-004 — Isolation

MUST — Use isolated sessions, versioned synthetic/anonymized fixtures and simulated effects; avoid context contamination and unauthorized real actions.

## SEF-EVA-005 — Assessment

MUST — Prefer deterministic assertions, then predefined independent semantic criteria and human review where required; executor self-report is not proof.

## SEF-EVA-006 — Evidence

MUST — Record exact package digest, model, harness/config, adapter version, fixtures, runs, actual outputs, assertions, evidence and limitations.

## SEF-EVA-007 — Comparison

SHOULD — Compare with/without skill and candidate/prior version under equivalent settings when useful; adapt repetitions to risk and variance; report sample sizes.

## SEF-EVA-008 — Metrics

MUST — Record task success, accuracy/completeness, variability, contract compliance, safety and available latency, tokens, tool calls and cost; disclose denominators and unavailable metrics.

## SEF-EVA-009 — Regression

MUST — Turn reproducible incidents into regression cases; link IDs, reproduce before correction where feasible and verify afterwards.

## SEF-EVA-010 — Adapters

MUST — Separate execution contract, runner/adapters and assessment; start with manual import and one automated adapter, without claiming unverified integration. Manual import is not automatic execution.

## SEF-EVA-011 — Independence

MUST — Evaluator must not modify source; do not claim improvement from unexecuted tests or one anecdotal run.

