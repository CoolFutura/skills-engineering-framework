# Changelog

Framework changes are documented here. This is separate from shared standards and individual skill changelogs.

## [Unreleased] — 2026-12-02

### Added
- Consolidated specification 1.0.0 covering DEC-001 through DEC-009.
- Nine ADRs, roadmap, README and framework incident tracker.
- Collaborative skill design, adaptive elicitation and three entry modes.
- Final consistency rules for immutable releases, incident logging, user authority and known test failures.

### Notes
- Documentation baseline only; no framework release or runtime verification.
- Existing MIT license retained.
- Existing standalone Creator V1 is unchanged.

### Shared standards candidate
- Canonical standards 1.0.0, generated rule registry, standards-only checks and snapshot builder proposed for human review.

### Standards consolidation prerequisite — 2026-12-03

- PR #2 merged as an unreleased candidate. Correct snapshot paths/provenance, recover mandatory rules from the approved specification, strengthen consistency checks, pin external format provenance and exercise Python compatibility in a separate corrective PR before Validator implementation.
- No architectural decisions changed; no Validator, release, installation or activation introduced. See standards/CHANGELOG.md and standards/INCIDENTS.md for scope and verification status.
