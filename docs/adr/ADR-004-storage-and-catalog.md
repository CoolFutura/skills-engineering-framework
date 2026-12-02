# ADR-004: Storage and catalog

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-004

## Context

Skills must be reusable in distinct workspaces, while preserving evidence and release history.

## Alternatives considered

File-first versus SQLite or a central API; global versus project catalog; manually maintained versus derived index; mutable versus immutable releases; various retention and confidentiality policies.

## Decision

Use file-first storage and a generated catalog per project, derived from manifests, reports and release records. Store operational artifacts outside skill packages. Keep releases immutable and available for compatible rollback. Declare direct dependencies; calculate transitive dependencies by script. Retention is configurable, retaining structured reports and release decisions by default. Sanitize shareable artifacts; isolate raw confidential data in private storage.

## Consequences and implementation boundaries

A working INCIDENTS.md evolves after release; log the affected released version and digest without altering the release or forcing a new release solely for incident logging. The next release includes an updated snapshot. The catalog is a derived index, not authority. Define concurrency, record IDs, retention details, graph checks and artifact storage mechanics during implementation.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
