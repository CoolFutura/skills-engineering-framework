# Shared Engineering Standards

Version: 1.0.0 (candidate, not released)

Canonical Markdown rules implement the accepted specification and ADRs. The external Agent Skills format is the technical baseline; SEF core, risk-based and project-specific extensions may strengthen it, never weaken non-derogable requirements. MUST/MUST NOT are requirements/prohibitions; SHOULD is a recommended default requiring justification for material deviations; MAY is optional. Finding severity and waiver eligibility are separate. Until explicit eligibility is defined, no waiver is presumed.

## Rule identity and version policy

Each normative rule has one heading `## SEF-DOM-001 — Title` followed by a strength and rule text on one line. Domain prefixes are assigned by the source document. IDs remain stable across moves and editorial changes; do not recycle retired IDs. Record removals/replacements in changelog with old/new IDs. A changed meaning must be reviewed for compatibility; incompatible normative changes require MAJOR, backward-compatible additions MINOR, non-normative clarifications PATCH. The first version is proposed 1.0.0; publication requires separate human authorization. Before first publication, corrective candidates may retain the proposed version, but their exact source revision and inventory differ and must not be confused. The document version header contains only the version, not publication status. New standards Markdown documents must be explicitly registered in the builder's domain or support-file list.

The generated registry is not authority. It is derived from Markdown, ordered by ID, and checked against canonical files. Do not edit it manually. Source sections and ADR references identify provenance; human semantic review is necessary, not replaced by mechanical checks.

## Build and usage

Run from repository root:

```sh
python3 scripts/standards.py generate
python3 scripts/standards.py check
python3 -m unittest discover -s tests -p 'test_standards.py'
python3 scripts/standards.py snapshot --version 1.0.0 --output /tmp/sef-standards-1.0.0
python3 scripts/standards.py verify-snapshot --root /tmp/sef-standards-1.0.0
```

A snapshot preserves repository-relative paths: standards/, SPECIFICATION.md, docs/ROADMAP.md and docs/adr/. Its root inventory.json contains the standards version and SHA-256 hashes keyed by relative file path. The builder verifies the inventory, registry and local document paths in the isolated snapshot; verify-snapshot repeats these checks without requiring the source repository. Working changelog and incident records are retained as provenance but not loaded during ordinary skill execution. Only the declared standards and provenance files belong to this snapshot format; it is not an entire framework package. Local Markdown link checks cover the simple inline path syntax used here, not heading anchors or remote URLs. Build from the approved exact source revision; record that revision and verify the inventory against trusted release evidence when available. A locally consistent inventory is not evidence of authenticity or release approval. Snapshot destination must not exist. The script creates a candidate snapshot only; full package digest and selective embedding remain separate.

Phase 02 does not implement skill validation, schemas, scoring, adapters, catalog, release workflows or branch protection. Python 3.10+ standard library only.

## References

- [agent-skills-format](agent-skills-format.md)
- [design-principles](design-principles.md)
- [architecture](architecture.md)
- [qualification](qualification.md)
- [requirement-elicitation](requirement-elicitation.md)
- [contracts](contracts.md)
- [rigor-and-risk](rigor-and-risk.md)
- [maintenance](maintenance.md)
- [evaluation](evaluation.md)
- [quality-rubric](quality-rubric.md)
- [Sources](sources.md)
- [Changelog](CHANGELOG.md)
- [Incidents](INCIDENTS.md)
