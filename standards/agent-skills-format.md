# Agent Skills Format

Standards version: 1.0.0

Source: [Specification](../SPECIFICATION.md), sections 4.1; ADR 003,008. Rule strength is independent of finding severity. See [governance](README.md).

## SEF-FMT-001 — Format

MUST — Conform to the applicable official Agent Skills specification; distinguish external requirements from SEF additions. Record the applicable source revision and any unavailable verification.

## SEF-FMT-002 — Metadata

MUST — Supply valid YAML frontmatter with a name matching the directory, 1–64 lowercase ASCII letters, digits or hyphens, without leading, trailing or consecutive hyphens (SEF restricts names to ASCII independently of the external format); description 1–1024 characters; nonempty Markdown procedure.

## SEF-FMT-003 — Version

MUST — Include metadata.version as a string consistent with the manifest and changelog.

## SEF-FMT-004 — Discovery

MUST — Describe the capability, activation context and exclusions accurately.

## SEF-FMT-005 — Size

SHOULD — Keep SKILL.md focused; approximately 500 lines or 5,000 tokens are review signals, not SEF rejection limits. Respect applicable external requirements.

## SEF-FMT-006 — References

SHOULD — Use focused relative resource paths and shallow reference chains; load resources only when relevant.

## SEF-FMT-007 — Verification

MUST — Run official skills-ref validation when available and record actual results or unavailability; local checks do not constitute external certification.

## SEF-FMT-008 — Permissions

MUST — Never interpret metadata or allowed-tools as authorization. Validate optional external fields against the applicable specification.

## SEF-FMT-009 — Executable procedure

MUST — State scope, prerequisites, ordered actions, applicable resources, branches, success and stopping conditions, missing or conflicting input handling, permission failures and unavailable dependencies; identify relevant resource sections when needed.
