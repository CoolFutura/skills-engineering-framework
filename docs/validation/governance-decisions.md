# G06 — Review governance decisions

**Status:** Approved by the Product Owner, 2026-12-06. Applies to the Phase 03 candidate and subsequent development. Source: independent review IR-11/IR-12 of ad32bce and the owner's explicit G06-01–04 decisions. The canonical standards and accepted DEC/P03 decisions remain authoritative. This record neither changes the scoring thresholds nor grants a waiver or release approval.

| Decision | Approved approach | Consequence |
|---|---|---|
| G06-01 | evidence-based | Determine RSK-006 from actual sensitive actions; risk signals prompt scrutiny and unresolved scope retains conservative precautions. |
| G06-02 | coverage | Assess Critical proposed behavioral and security coverage from assertions, not a requirement for distinct safety/security labels. |
| G06-03 | disclosed-deviation | Preserve actual contract-first history, disclose the narrow deviation and prevent recurrence; no backdating or retrospective compliance. |
| G06-04 | scoped-catalog | Generate a provisional catalog from exact available package bytes within an explicit authorized scope; missing packages remain pending. |

## IR-11 — implementation interpretation

Risk tier still derives from the maximum of the six evidenced triggers. Explicitly evidenced consequential actions (material external communication/write, irreversible or costly-to-recover action, unsupervised consequential action) are positive RSK-006 signals. Other risk signals do not alone establish sensitive-action applicability. Actual sensitive internal/recoverable writes, confidential-data processing and financial actions may still establish need through located scope evidence or an adverse assessment. A negative decision needs independent located evidence of actual scope, resolved material risk and no contradictory positive obligation. Unknown does not waive the obligation. Static assessment of safeguards is not evidence that simulations were executed.

For Critical RSK-005, the engine checks the design obligations, case delivery and the mandatory base behavioral/negative activation categories. The reviewer must cite the selected hashed case collection, actual case IDs, relevant threats/risks, assertions, expected results, forbidden effects and acceptance criteria. One case can cover behavioral, safety and security risks simultaneously. Labels are organizing metadata, not coverage proof. Independently identified deficient coverage remains a defect. The engine cannot verify semantic truth; actual behavioral and security evaluation remains mandatory before Critical release.

## IR-12 / CON-009 — tracked historical deviation

- [c9fd6be](https://github.com/CoolFutura/skills-engineering-framework/commit/c9fd6be31b74a1410f7cc236b63d02fab7a2e53c): nine central schemas and interface documentation predate the initial Validator implementation.
- [e6391ac](https://github.com/CoolFutura/skills-engineering-framework/commit/e6391acbc6dd874dd9b360af54de1fdd6176e396): the implementation emits inspection JSON.
- [0b2792a](https://github.com/CoolFutura/skills-engineering-framework/commit/0b2792a714f64782d9e7338396d7af8808e8e920): formal inspection schema and its validation are added.

This is a narrow tracked chronology deviation: the formal versioned inspection schema followed its producer. It is not proof that no earlier external discussion or interface specification existed. The independent frozen review recorded partial compliance for CON-009. No contemporaneous earlier inspection contract has been recovered. The current schema rectifies the current exchange, not its historical sequence. Preserve the independent historical judgment and let a fresh independent reviewer assess current evidence; do not mark CON-009 compliant merely because a schema exists today. Do not invent, alter or backdate historical artifacts.

### Prevention in future development

Before implementing a new or materially changed producer/consumer interface:

1. Identify the applicable interface, authority, required/optional fields, errors, semantics and versioning.
2. Define its contract, schema where appropriate, and positive/negative contract fixtures.
3. Record the contract baseline and fixtures in version control before implementation; cite the baseline revision in the PR.
4. Implement producers and consumers against that baseline, then execute compatibility and contract-compliance tests.
5. Record any genuine deviations or missing historical proof; do not use retrospective documentation as contemporaneous evidence.

The PR template provides a review checkpoint. This is a human-reviewed engineering process, not an automated proof of authorship chronology. Development-branch merge remains a separate human decision; no non-derogable static or release obligation is waived by the recorded deviation.

## G06-04 — provisional catalog interface baseline

The provisional review utility consumes explicitly supplied quiescent built-package directories, a caller-defined scope and source/provenance, an optional list of pending unavailable packages, and an explicit caller assertion of completeness (default incomplete). It emits a new external directory containing only catalog.json, the catalog object already defined by the canonical candidate validation-request schema (1.0.0). No new catalog entry schema, database, lifecycle status or distribution interface is introduced.

Each entry must derive name/version from a validated manifest, verify corresponding discovery metadata and directory name, preserve the actual discovery description and direct dependencies, and compute the canonical SHA-256 from the complete inventory. Do not execute package code. Recheck inventory before accepting its entry. Reject duplicates/ambiguous name-version identities, malformed or unsafe packages and conflicting metadata rather than silently omit them. Sort deterministically. Require at least one actual package. Never infer scope completeness from an enumerated list, and reject a complete assertion accompanied by pending packages. Output must be new and outside every supplied package. Preserve pending scope in the catalog scope string; validate against the existing validation-request contract. This is a scoped caller assertion, not authentication or discovery of all installed skills. Sanitize confidential descriptions before sharing.

### Initial actual review scope

The repository tree of the reviewed candidate contains only skills/skill-validator/SKILL.md. The initial CI catalog covers the actual standalone Validator built at the exact checked-out PR revision, with the separately delivered historical Creator V1 referenced by SPECIFICATION.md pending because its complete package bytes are not supplied in this repository. Do not invent an entry from that historical description. No other user workspace or built-in skill is assumed searched. The SEF review scope therefore remains incomplete. An exact identity match within the accessible entries can be recorded, but QUA-004 remains unassessed until the relevant scope and independent semantic overlap judgment are complete. A detected conflict must remain a defect even with incomplete context.

Once the Creator package is available and authorized, derive its entry from actual bytes, refresh the request and perform a fresh overlap review. Full generated catalog infrastructure remains Phase 08.

## Acceptance

Verify the exact new candidate, CI and reproducible package; fresh independent source and semantic review, including the IR-01–10 remediations and the two IR-11 interpretations. The catalog is operational evidence outside the immutable package. The scoped preliminary self-inspection must not claim an independent pass. No automatic merge, release, installation or activation.
