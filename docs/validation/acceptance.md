# Phase 03 acceptance and independent review handoff

Candidate code is not a release. The integration fixtures exercise the actual CLI across Basic, Standard and Critical, positive and negative; synthetic semantic decisions (including simulated independence) test calculation and gates only and must never be confused with independent model assessment. Python 3.10 uses a synthetic trusted process for CLI wiring because the pinned upstream reference requires >=3.11. CI on 3.11–3.14 installs the exact upstream commit, verifies PEP 610 metadata and tests actual positive/negative reference outcomes. No implicit network access occurs in Validator execution.

The CI also inspects the actual standalone Validator directory, verifies identity/no mutation and selected deterministic checks, and uploads a request, preliminary JSON/Markdown report, inventory and review template. It intentionally does not submit fabricated semantic statuses for the actual Validator. An independent reviewer must inspect the exact built candidate, supply a scoped catalog or disclose its absence, apply each relevant rule using policy and methodology, substantiate risk triggers and record the actual review. If the request context changes, re-run inspection to bind a fresh review template. Do not claim a positive verdict with incomplete catalog or material uncertainty. This author-side inspection does not establish independent design quality. The report records declared reviewer relationship, and author/unknown reviews cannot pass the independence gate. Review identity and independence assertions cannot be authenticated by the engine.

## Merge review
- Verify standards and validator CI against the exact head commit.
- Confirm all 101 normative IDs are accounted for with appropriate applicability, anchors and evidence, not merely counted.
- Review static verdict gates and scope boundaries, reference provenance and dependency/security behavior.
- Review the independent semantic evidence or explicitly identify the outstanding review; no self-approved release.
- Human approval before merge. Behavior test scenarios are proposed only; execution and empirical calibration remain later lifecycle work.

Known implementation limits: trusted POSIX filesystem, quiescent directory, fixed resource caps, no arbitrary candidate-schema execution, literal Markdown references only, scoped caller-supplied catalog, caller-selected trusted reference installation. No universal agent compatibility or authenticity claim. Report sanitization and evidence truth remain reviewer responsibilities.

## Independent review remediation

The initial author review is historical (head 43dd386). The current remediation, evidence and remaining boundaries are recorded in [R1–R12 remediation](remediation-r1-r12.md). Repeat independent review against the new exact package and contract-set digests; prior review and verdict must not be reused.

## Targeted counter-review remediation

See [CR-01–CR-11 traceability](counter-review-remediation.md) for before/after regression evidence and outstanding independent review. The previous R1–R12 author matrix is historical; do not treat it as certified closure. The independent reviewer found R2/R7/R11/R12 resolved, and the other eight partially resolved. Reassess the exact final commit and fresh package; no artificial global pass or fabricated catalog.

## G06 governance decisions

See [approved G06 decisions and contract-first prevention](governance-decisions.md). In addition to exact-head evidence, use the new PR contract-baseline checkpoint. Supply a real provisional scoped catalog and preserve any pending relevant packages; do not fabricate historical proof or catalog completeness. Critical assertion coverage and actual sensitive actions require independent judgment, not label/tier proxies.
