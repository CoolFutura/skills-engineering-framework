# ADR-002: Shared standards versioning

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-002

## Context

Four independent meta-skills need common rules without divergent copies or a mandatory network dependency.

## Alternatives considered

Unified or independent versions; shared runtime directory, remote fetch or bundled snapshots; floating versions or exact pins; blanket, lazy or impact-driven migration.

## Decision

Version the framework, specification, shared standards and each meta-skill independently. Maintain canonical standards in standards/ with their own CHANGELOG.md and INCIDENTS.md. Bundle required snapshots automatically at build time and pin exact standards versions. Assign stable IDs to normative rules and record the standards version and relevant rule IDs in reports. Analyze changes and revalidate impacted components before migration.

## Consequences and implementation boundaries

Old packages retain their original standards snapshot. Changes do not silently upgrade existing packages. Build provenance, version metadata, rule registry and migration mechanics are implementation tasks. Shared technical components follow the same canonical-source/bundling pattern.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
