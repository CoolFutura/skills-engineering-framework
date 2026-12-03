# Shared Engineering Standards

Version: 1.0.0 (candidate, not released)

Canonical Markdown rules implement the accepted specification and ADRs. The external Agent Skills format is the technical baseline; SEF core, risk-based and project-specific extensions may strengthen it, never weaken non-derogable requirements. MUST/MUST NOT are requirements/prohibitions; SHOULD is a recommended default requiring justification for material deviations; MAY is optional. Finding severity and waiver eligibility are separate. Until explicit eligibility is defined, no waiver is presumed.

## Rule identity and version policy

Each normative rule has one heading `## SEF-DOM-001 — Title` followed by a strength and rule text on one line. Domain prefixes are assigned by the source document. IDs remain stable across moves and editorial changes; do not recycle retired IDs. Record removals/replacements in changelog with old/new IDs. A changed meaning must be reviewed for compatibility; incompatible normative changes require MAJOR, backward-compatible additions MINOR, non-normative clarifications PATCH. The first version is proposed 1.0.0; publication requires separate human authorization.

The generated registry is not authority. It is derived from Markdown, ordered by ID, and checked against canonical files. Do not edit it manually. Source sections and ADR references identify provenance; human semantic review is necessary, not replaced by mechanical checks.

## Build and usage

Run from repository root:

```sh
python3 scripts/standards.py generate
python3 scripts/standards.py check
python3 -m unittest discover -s tests -p 'test_standards.py'
python3 scripts/standards.py snapshot --version 1.0.0 --output /tmp/sef-standards-1.0.0
```

The snapshot contains all canonical standards documents, version and generated registry, with SHA-256 per-file inventory; it excludes working incident/changelog records from runtime resources only at consumer load time (records are retained in snapshot provenance). Build from the approved exact source revision for production; the script creates a local candidate snapshot and does not authorize publication, installation or activation. A consumer pins the exact version and verifies inventory; load only relevant documents. Snapshot destination must not exist. Full package digest and selective embedding are later packaging decisions.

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
