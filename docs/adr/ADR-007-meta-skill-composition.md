# ADR-007: Meta-skill composition and responsibilities

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-007

## Context

Creation, maintenance and independent quality control should not duplicate procedures or form circular dependencies.

## Alternatives considered

Monolith, direct chaining or external workflow; prohibit all skill dependencies or allow unrestricted chaining; duplicate, delegate or extract Creator validation; automatic fixes versus read-only review.

## Decision

Keep Creator, Validator, Evaluator and Updater functionally independent. External workflows orchestrate their collaboration. General skills may depend on specialized reusable procedures; business-process sequencing belongs to workflows. Declare required and optional direct dependencies; missing dependencies stop affected operations or use documented degraded modes. Forbid skill dependency cycles; allow bounded workflow loops. Centralize shared technical resources and bundle needed versions at build. Extract full independent validation from Creator V1 once Validator is available; retain elementary output self-checks. Only Creator and Updater author or mutate source packages, subject to authorization.

## Consequences and implementation boundaries

Validator and Evaluator remain read-only on source packages, though Evaluator can use isolated test copies. Standalone Creator produces candidates without implying independent validation. Do not remove existing V1 checks prematurely. Explicit dependencies, loose coupling, orchestration separation and separation of duties apply.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
