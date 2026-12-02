# ADR-008: Portability, distribution and installation

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-008

## Context

The framework must work across agents without imposing technology abstraction on users' domain skills.

## Alternatives considered

Common format versus platform variants; individual versus bundle; GitHub versus immediate external registry; manual install versus universal CLI; evidence-based versus presumed compatibility; hash versus signature; automatic versus explicit updates.

## Decision

Use Agent Skills as common format, isolating platform-specific extensions. Distribute standalone packages and a complete bundle through GitHub Releases initially, external registries later. Meta-skill procedures express generic capabilities without hardcoding agent-specific tools; agents select authorized suitable tools. Generated skills may use any justified user-chosen technology. Declare dependencies and check relevant prerequisites; use framework scripts for deterministic operations. Ask users only for material choices, essential missing information or permissions. Use documented fallbacks or blockers; no universal capability resolver in V1. Document manual installation and provide scripts where necessary. Minimize internal technical dependencies and declare compatible versions. Declare compatibility only on evidence. Verify SHA-256 against approved distribution source; signatures may follow later. Require explicit installed-package updates and block incompatible conflicts for user arbitration.

## Consequences and implementation boundaries

Separate procedural portability from operational and behavioral verification. No silent overwrite, rename, install or activation. Updater changes skill source, installer deploys released packages. Specific target integrations, install paths and registry publication are not yet verified. A hash does not independently establish authenticity.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
