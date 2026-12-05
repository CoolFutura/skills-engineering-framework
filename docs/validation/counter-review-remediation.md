# Phase 03 — targeted counter-review remediation

Reviewed baseline: dcde54855f97e59120b6dcfd0884c04bff7d26d2. Source: Product Owner supplied SEF-PR4-counter-review-dcde548.md and accompanying independent evidence archive, decision REQUEST CHANGES. Author-side corrections are not independent closure. Preserve original R2, R7, R11 and R12 resolved statuses subject to regression checks; eight historical findings remain pending independent closure. Canonical normative text and P03-01–06 remain unchanged.

## Before/after evidence

Commit 69a34e447e417525222b99d7ada685e88c994720 adds counter-review regression tests before the code fix. [Baseline CI](https://github.com/CoolFutura/skills-engineering-framework/actions/runs/47523140296) failed on all five validator lanes at that new suite. Python 3.12 logs: 12 methods, 9 assertion failures, 1 error (missing diagnostic count field), 2 passes. Existing suites passed before the new regression suite. Commit a8a5d5b8c25f73172908b22cbd90131daa94265a corrects the producer/aggregation/verifier and the [subsequent CI](https://github.com/CoolFutura/skills-engineering-framework/actions/runs/47523519354) passes the original regression suite. These are author-executed CI regressions adapted from independent reviewer oracles, not an independent semantic approval. Final CI also checks supplementary targeted cases and records exact checkout head.

## Traceability matrix

| Finding | Historical finding(s) | Correction | Regression evidence | Remaining limits |
|---|---|---|---|---|
| CR-01 | R5 | Separate UTF-8 reads and independent FMT-003/MNT-001 propositions. | test_cr01_tracker_and_changelog_isolation (both directions) | Unreadable records remain unknown. |
| CR-02 | R4 | Under-declaration cites manifest and highest decisive trigger(s), retaining ties. | test_cr02_decisive_risk_evidence (six dimensions and tie) | Trigger truth remains independent judgment. |
| CR-03 | R3/R4/R6 | Independent Critical consequences/risk, permissions, approval and proposed cases. Preserve readable omissions alongside unassessed evidence. | test_cr03_critical_propositions_survive_missing_other_artifact | No behavioral execution or approval authentication. |
| CR-04 | R1 | Declared vs present vs validated evidence signals, specific role confirmation for role-dependent exclusions. Positive signals cannot be waived. | test_cr04_declarations_and_supplied_invalid_design; test_cr04_qualification_does_not_confirm_role_exclusion | Actual need still requires independent evidence. |
| CR-05 | R3 | All 21 criteria and methodology now distinguish known partial/full defects from completeness. Exact existing arithmetic unchanged. | test_cr05_published_criterion_anchors; test_cr05_complete_and_incomplete_partial_oracle | No calibration claim. |
| CR-06 | R5/R10 | Separate content digest/count, observed metadata, handoff name/version and dependencies. Missing comparison is unassessed, actual mismatch retained. | test_cr06_handoff_comparisons; test_cr06_matching_handoff_and_digest_mismatch_with_unavailable_metadata | Trust of handoff itself remains external. |
| CR-07 | R4/R10 | Counts and bounded evidence per reference-defect class, separate scan incompleteness. | test_cr07_per_class_diagnostic_retention; test_cr07_unscanned_is_distinct_from_omitted_examples | Literal supported syntax and work caps only; no hard CPU/memory guarantee. |
| CR-08 | R9 | Selected producer/consumer routing, origins, recommendation, risk tier and reference-summary invariants enforced. Explicitly limited verifier claim. | test_cr08_official_reference_summary; test_cr08_failed_reports_verify_but_impossible_routing_or_origins_do_not | No unattended admission, freshness, authenticity or full producer reconstruction. |
| CR-09 | R8 | Commit responsibility-based oracle adapted from reviewer tests-work/extra_checks.py (7 roles x 3 tiers, no control assessments/exemptions). Before/after accepted stale-review check and corrected proposed recipe. | test_cr09_role_tier_oracle; test_cr09_accepted_before_change | Synthetic judgments are not real independent review or behavioral evaluation. |
| CR-10 | R6 | Basic inline design detail allowed with located assessment; no separate typed document obligation. | test_cr10_basic_detail_in_procedure; test_cr10_unresolved_claimed_location_or_absent_detail | Standard/Critical typed deterministic profile; unsupported representations unresolved. |
| CR-11 | R4/R11 | Repair advice per observation; mandatory gate text distinguishes requirement from measured counts. | test_cr11_distinct_repairs_and_gate_counts | Human review of advice still needed. |

## Other self-validation issues

ARC-012: runtime documentation now explicitly covers the isolated temporary reference copy, required temporary permissions and cleanup. DES-006: procedure distinguishes authorized inspection from material unresolved authorization and explicit human merge/release decisions. EVA-002 and QLT-003: stale-review fixture and 21 criterion anchors corrected. CON-009: no contemporaneous pre-implementation inspection-interface proof has been located; do not reconstruct history or claim historical compliance. QUA-004: no authorized complete catalog supplied; remain unassessed. The previous independent 87.50 score belongs to the old package only.

## Remaining acceptance

Fresh independent counter-review of CR-01–11 and R1/R3/R4/R5/R6/R8/R9/R10, exact current package and contract-set identity, fresh semantic judgments and actual catalog scope if available. Explicit role_confirmation required for role-dependent exclusions. Preserve R2/R7/R11/R12 regression evidence. A genuine failed/inconclusive report is acceptable as a diagnostic output; no positive static or release claim without all gates. Merge is a separate human decision. No prior report or review may be reused after candidate/contract changes. No behavior evaluation, release or installation authorization.
