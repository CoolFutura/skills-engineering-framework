# SEF interface contracts

These independent Draft 2020-12 contracts start at 1.0.0. Their immutable identifiers use the reserved schemas.sef.invalid namespace; they are identifiers, not network endpoints. Register the exact local files with a retrieval function that rejects unknown resources. Never fetch remote references. The JSON representations of YAML documents must validate against the same contracts.

| Contract | Producer / consumer |
|---|---|
| common | Shared definitions; referenced locally |
| skill-manifest | Candidate author / Validator and future catalog |
| package-identity | Inventory engine / all lifecycle consumers |
| design-spec | Candidate author / Validator |
| evaluation-spec | Candidate author / Validator and future Evaluator |
| candidate-handoff | Creator/Updater or user / Validator |
| validation-request | Caller / Validator |
| semantic-review | Independent reviewing model / report engine |
| validation-report | Report engine / human and future workflow |

The manifest requires an explicit kind (ordinary or lifecycle role), direct dependencies with exact versions, optional degraded-mode behavior, capabilities/runtime requirements and shared resource declarations (empty arrays are explicit). Name and version are discovery/lifecycle authorities; duplicated discovery fields must agree. Version fields describe the proposed interfaces, not published releases. External packages are still inspectable without these files but cannot be called fully SEF conforming.

Identity permits null observed name/version for malformed or external packages, never an invented value; a null report identity means no complete safe hash could be obtained. Only a complete valid identity can be used for an official candidate handoff. Package identity is described in [the identity algorithm](../docs/validation/package-identity.md).

A request explicitly selects the audit baseline and carries a scoped catalog, or null. A catalog requires an explicit nonblank scope, source and completeness flag; completeness is a caller assertion within that scope, not a global guarantee. Catalog entries include exact identity and direct edges; do not resolve packages over the network. The review binds observations to the package digest, canonical request digest, policy digest and trusted contract-set digest. Reviewer judgments require evidence locations, rationale and an explicit relationship to authorship (independent, author or unknown). Only asserted independence can satisfy the independence gate; it is not authenticated. Author review remains useful but cannot yield a positive global verdict. These fields were refined before first publication of the 1.0.0 contracts.  The engine checks shape, identity and evidence locations, not truth of semantic assertions. Role-dependent exclusions require specific role_confirmation and per-control applicability evidence. Report observations preserve separate known defects, completeness, diagnostic counts and repair recommendations. Missing judgments remain unassessed.

The report is authoritative JSON, with separate Agent Skills, SEF structural, design and global static verdicts. Markdown is derived from JSON. A positive static verdict is not a behavioral result or release approval. No waiver policy is implemented. No raw confidential evidence belongs in the report. Report identities and schema versions must be checked by future consumers.

Only contracts needed for Phase 03 are defined. Evaluation execution/result, update, incident records, release decisions and the generated catalog's full contract remain their respective phase work.

## Candidate refinements after independent review

Inspection exchange is now centrally versioned. Each schema has a separate trusted pin; the bundle/report carry versions and byte digests. Semantic reviews additionally bind the trusted contract-set digest. Candidate handoff requires non-null skill name and valid version. A supervised report consumer can run the offline verify-report command with the original request to check selected bindings, routing/origin and reference-summary invariants and recompute findings, rubric, mandatory counts and gates from supplied observations. It does not establish full producer conformance, subject freshness, provenance, authenticity, or truth of source evidence. Exit 0 is not an unattended admission decision. Further lifecycle-specific consumer contracts and trusted provenance remain required before automatic release workflow ingestion.
