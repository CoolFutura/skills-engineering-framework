# ADR-001: Governance, licensing and contributions

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-001

## Context

The framework is intended for professional use and eventual open-source distribution. A single decision owner is needed without preventing contributions.

## Alternatives considered

Private proprietary distribution; MIT, Apache-2.0 or GPL; collective or community governance; direct commits, hybrid review or PR-based review.

## Decision

Adopt MIT. The Product Owner is accountable for architectural decisions and may delegate maintenance. All changes use dedicated branches and pull requests with explicit human approval before merge. Record major architectural decisions in ADRs. Repository visibility is a separate owner decision; do not make the repository public automatically.

## Consequences and implementation boundaries

Contributors and agents may propose changes but cannot self-authorize merge or release. Human approval of a PR and human approval of a skill release are distinct. Branch protection and CI enforcement must be configured during implementation; this policy does not assert that protections are already enabled.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
