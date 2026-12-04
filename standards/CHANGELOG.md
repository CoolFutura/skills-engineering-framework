# Standards changelog

## [1.0.0] — Proposed

- Initial canonical extraction from specification 1.0.0 and ADR-001–009.
- Namespaced rule IDs, generated registry, independent SemVer policy and deterministic snapshot tooling.
- Supersedes legacy Creator V1 reference guidance for future migrated packages; does not modify existing packages.
- Exact scoring, risk mapping, waiver eligibility, schemas and package identity algorithm deferred.
- Human review and release authorization pending.

### Corrective candidate — 2026-12-03 (before initial publication)

- Preserve the original paths of standards and their specification/ADR/roadmap provenance in isolated snapshots; verify every included file and reject mismatched inventories, unresolved local paths and unexpected files. The inventory layout changes from flat filenames to repository-relative paths; regenerate old candidate snapshots rather than reusing them.
- Preserve all 97 original rule identifiers. Refocus SEF-ARC-012 and SEF-CON-004 on recommendations; add SEF-ARC-013 (strict safe-inspection prohibition), SEF-CON-010 (mandatory structured validation), SEF-CON-011 (exact schema snapshots), and SEF-FMT-009 (explicit procedure requirements). Clarify the local ASCII restriction in SEF-FMT-002. These recover approved specification requirements; the registry now contains 101 rules.
- Check source section identifiers, unique ADR references, unexpected normative documents, version metadata and snapshot references. Exercise the supported Python baseline in PR CI.
- Pin the external Agent Skills source revision in provenance; do not claim official validator execution or equivalence to production certification.
- Retain 1.0.0 as an unpublished candidate, not an interchangeable released artifact. Use exact revision and inventory provenance. See incidents STD-001–003; independent review and release authorization remain pending.
