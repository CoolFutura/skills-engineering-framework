# Standards incident tracker

Record unique non-reused ID, date, affected standards version and digest, severity, status, sanitized context, observed/expected behavior, evidence pointer, root cause or unknown, resolution, release and regression verification. Keep private evidence external. Working records may evolve; released snapshots remain immutable.

## Records

### STD-001 — Flattened snapshot paths

- Date: 2026-12-03
- Affected version: 1.0.0 candidate; commit 1ac5b88e5a4424d49704f9cc9fa63b68b82de1c9 (merged content at 85abb79ea51840fd83485e30b9efd8951b2281bc). Canonical package SHA-256 not yet defined; commit identity is not a substitute for it.
- Severity: high. Status: investigating (corrective candidate; independent review pending).
- Context and evidence: [PR #2 review](https://github.com/CoolFutura/skills-engineering-framework/pull/2#discussion_r4770461211), scripts/standards.py snapshot builder.
- Observed: exported registry points to standards/ paths that do not exist; specification and ADR links are broken outside the repository.
- Expected: snapshots retain usable local references and independently verifiable integrity.
- Root cause: flattened export layout and a reproducibility test that compared bytes without validating reference targets.
- Proposed resolution: preserve repository-relative layout, include provenance, verify isolated snapshots and inventory. Regression: isolated resolution, reproducibility, tampering and unexpected-file tests in tests/test_standards.py. No released version or closure claimed.

### STD-002 — Normative extraction gaps

- Date: 2026-12-03
- Affected version: 1.0.0 candidate; same affected commits as STD-001. Canonical package digest unavailable.
- Severity: high. Status: investigating (corrective candidate; independent review pending).
- Context and evidence: SEF-ARC-012, SEF-CON-004 and specification sections 4.1, 4.3 and 5; comparison in the phase-03 prerequisite review.
- Observed: mandatory safety and schema controls were embedded under SHOULD; explicit procedure requirements were insufficiently represented.
- Expected: individual normative controls preserve their approved strength and support traceable assessment.
- Root cause: compound rule extraction with different strengths and incomplete mapping.
- Proposed resolution: preserve existing IDs, add SEF-ARC-013, SEF-CON-010/011 and SEF-FMT-009; regenerate registry. Regression: explicit normative-strength tests and human semantic comparison. No released version or closure claimed.

### STD-003 — Consistency and provenance gaps

- Date: 2026-12-03
- Affected version: 1.0.0 candidate; same affected commits as STD-001. Canonical package digest unavailable.
- Severity: medium. Status: investigating (corrective candidate; independent review pending).
- Context and evidence: scripts/standards.py, standards/sources.md, .github/workflows/standards.yml and phase-03 prerequisite review.
- Observed: source sections and unexpected normative documents were not adequately checked; version checking required the candidate label; CI covered only Python 3.12; external baseline was not pinned.
- Expected: explicit version-independent source checks, documented external provenance and tests across the declared minimum Python version and supported versions in CI.
- Root cause: deliberately minimal first extraction and incomplete follow-up checks.
- Proposed resolution: validate source identifiers and document membership, decouple version metadata from publication status, pin external source revision and expand CI matrix. Regression: source, orphan-rule, version and workflow tests. No released version or closure claimed.
