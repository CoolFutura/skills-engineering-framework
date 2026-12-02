# ADR-006: Evaluation architecture

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-006

## Context

Agentic behavior is stochastic and environments expose different execution interfaces.

## Alternatives considered

Native in-agent execution, common adapters or centralized service; manual only or multiple integrations immediately; deterministic only, LLM-only or hybrid assessment; fixed or adaptive repetitions; production versus isolated tests.

## Decision

Use an execution contract and adapters. Start with a manual execution adapter and one automated adapter (Codex is a candidate, not a confirmed integration). Prefer deterministic assertions, then rubric-based semantic assessment and human review when required. Support comparisons with/without skill and between versions. Adapt repetition count to risk and variance, using comparable protocols. Isolate sessions and simulate external effects. Version synthetic or anonymized fixtures. Provide common metrics plus configurable extensions. Accumulate regression tests from reproducible incidents. Run deterministic checks in PR CI and agentic tests according to applicable policy.

## Consequences and implementation boundaries

Manual adapter imports user-run test outputs and available evidence; it does not claim automatic execution. Record exact model, harness, configuration, skill digest, fixtures, runs and limitations. Unknown metrics remain unavailable. Evidence over intuition, independent assessment and incident-driven testing govern implementation. SDKs, runner, budgets, repetitions and actual adapters remain unverified.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
