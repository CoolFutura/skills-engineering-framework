# Runtime and contracts

## Inputs and outputs

The built package is trusted code and resources. Run it from an external working directory, not from the candidate or any untrusted directory. Use a trusted Python 3.10+ executable and pinned libraries in a dedicated environment. POSIX descriptor-based traversal is required; Windows is not supported by this implementation. Resolve legitimate system path aliases before passing paths (for example macOS /var and /tmp). Never resolve candidate symlinks as a workaround. No implicit network access or installation occurs during validation.

- Required: a JSON validation request outside the candidate with schema_version 1.0.0, package_directory (absolute, non-symlink directory), audit_standards_version 1.0.0, role (or unknown), context_notes (possibly empty), catalog (null or explicit scope, source, complete flag and entries). Optional minimum_quality can only strengthen the policy; optional candidate_handoff binds exact identity. Optional evidence_paths declares design and evaluation package-relative paths to the corresponding trusted JSON/YAML contracts. If a handoff supplies those paths they must agree with any explicit mapping. A null declaration means explicitly absent; an undeclared missing conventional path means unresolved location. External/unsafe paths and unsupported representations are not followed and remain unassessed.
- Optional: independent semantic review JSON matching the generated template and semantic-review schema; a trusted reference executable chosen by the caller. Use skills-ref from Agent Skills revision 83021e2be457a9b6679148719c1f6074f0ad975e, supported upstream on Python 3.11+. No silent substitute. A tool digest and process return code are recorded, not proof of upstream origin.
- Required output: fresh directory outside candidate with an existing trusted parent. JSON validation-report is authoritative; Markdown is derived, never edited independently. Inspection additionally returns the versioned inspection JSON (file paths/digests, review and applicability control IDs) and a review template if safe identity is available. Review binds the exact package, request, policy and trusted contract-set digests.
- Evidence locations: package-relative exact path or path:line or path:start-end; context role, catalog, catalog/entries/N, context_notes/N, evidence_paths/design, evidence_paths/evaluation or candidate_handoff. Directory evidence is accepted only for ancestors of hashed files; empty directories are not bound evidence. Use short sanitized descriptions; no secrets. Reviewer identity and relationship to authorship are assertions, not authenticated by the engine. Author or unknown relationship cannot pass the independence gate.
- Exit codes: inspect 0 = report generated, not a pass; validate 0 = passed static verdict; 1 = failed or inconclusive static report generated; 2 = input, resource, environment or output failure (no reliable complete report). Inspect the JSON, not just exit code. Never overwrite existing outputs.

Trusted versioned schemas are embedded under resources/schemas; standards snapshot at resources/baseline; exact per-contract versions/digests and contract-set digest in resources/bundle.json and the report. All are candidate contracts refined before publication. Independent contract pins allow explicit future migrations. A matching digest detects accidental divergence, not authenticity; use an approved source. Audit of non-SEF skills is supported; local checks run even without required SEF files.

## Invocation

From outside the candidate, using absolute paths (replace placeholders):

    python -I -B /trusted/skill-validator/scripts/validate.py inspect --request /work/request.json --output /work/inspection
    python -I -B /trusted/skill-validator/scripts/validate.py validate --request /work/request.json --review /work/review.json --output /work/final

An offline consumer may check internal consistency with:

    python -I -B /trusted/skill-validator/scripts/validate.py verify-report --request /work/request.json --report /work/final/validation-report.json

This checks the exact request, policy, standards and schema pins, observation aggregates, rubric, findings and gates without opening the candidate. It is not authentication, evidence truth verification or release approval. Untrusted reports need provenance review before workflow consumption.

Use --skills-ref /trusted/venv/bin/skills-ref on both commands if trusted and available. Do not supply candidate executables. If the runtime has no trusted reference tool, the external verdict stays inconclusive unless a known failure is detected; the SEF static positive verdict is blocked. Python 3.10 can still perform local and partial validation.

The isolated Python flag -I omits the script directory from the import path on some environments; the entrypoint explicitly inserts only its trusted script directory. Run with -B to avoid creating bytecode. No candidate code is imported. If scripts cannot run, do not claim their output. No implicit remote schema retrieval.

## Dependencies and limitations

Use the exact versions in requirements.txt (including transitive dependencies). Installation is a separate explicitly authorized action; preinstall them in an offline environment or from an approved package source. This package does not vendor Python wheels. Actual portability is untested outside the CI environments. Reports may contain user-supplied descriptions and paths; sanitize before sharing and keep operational evidence external. Read-only inspection assumes quiescent directories and authorized local access; no absolute guarantee against a hostile process concurrently changing mounts or paths.

Aggregate structured parsing and reference-scan work budgets plus cached line indexing bound supervised processing. Exhaustion is unassessed, not a defect in the candidate; this is not a hard wall-clock or memory guarantee. Custom schema execution and arbitrary dynamic references are not supported by the local deterministic engine. Review their applicability and report unassessed if no separately trusted proof is available. The catalog is a scoped caller assertion, not authenticated discovery.
