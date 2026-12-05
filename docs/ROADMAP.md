# Implementation roadmap

**Status:** Architecture arbitrations complete; documentation baseline and phase 02 candidate merged; phase 03 starts after human review and merge of the separate standards-consolidation correction. The standalone Creator V1 exists separately and has not been behaviorally verified.

| Phase | Deliverable | Completion criteria |
|---|---|---|
| 00 | Architecture decisions | DEC-001–009 and supplementary consistency/co-design decisions accepted. Complete. |
| 01 | Framework documentation | Specification, nine ADRs, README, license, roadmap and maintenance records reviewed and merged by human. |
| 02 | Shared Engineering Standards | Extract and version canonical rules including requirement elicitation; stable IDs, changelog and incidents; define snapshot build and consistency checks. |
| 03 | Skill Validator | Independent structural and design checks; central schemas, rubric criteria, risk mapping, reports JSON + generated Markdown, negative/positive tests; read-only source. |
| 04 | Creator upgrade | Add mandatory manifest, adaptive guided discovery, three modes, design review and applicable standards; extract full independent validation while preserving generation self-checks and standalone candidate delivery. |
| 05 | Skill Updater | Root-cause routing, impact assessment, risk reassessment, versioning, incident/changelog maintenance, regression preparation; independent review handoffs. |
| 06 | Skill Evaluator | Common execution/assessment contracts; manual adapter and one automated adapter, isolated versioned fixtures, comparative and regression tests, documented metrics and limitations. |
| 07 | Lifecycle Workflows | Creation and maintenance routes, bounded correction loops, risk-based gates, exceptions, human approval, failure/hold handling. |
| 08 | Skill Catalog | Generated project index, dependency graph, conflict/impact queries, external reports, immutable release references, compatible rollback. |
| 09 | Packaging & Distribution | Reproducible standalone packages and bundle, pinned resources, SHA-256 verification, installation documentation/scripts, evidence-based compatibility and GitHub Releases process. |
| 10 | Framework V1 release | End-to-end evidence on representative Basic, Standard and safely simulated Critical cases, policy gates, human approval, documented limitations. |

## Dependency and review notes

Phase 02 consolidation (prerequisite to phase 03): address snapshot path integrity, normative extraction gaps, provenance and deterministic consistency checks in an isolated corrective PR. Review and merge it before branching the Validator from main. The candidate standards version does not authorize release.

Define schemas before their producers/consumers; build shared primitives as needed rather than delaying prerequisites until later phases. Validator precedes Creator migration and Updater. Evaluation infrastructure follows because runtime testing is more complex. Manual import can provide evidence before automated adapter coverage is complete; mandatory Critical release tests cannot be skipped.

Configure deterministic PR CI and human-review enforcement during implementation. Resolve deferred technical choices in reviewed changes and ADRs where architectural. No phase completion is inferred merely from generated files. No release or activation without its own authorization.

## Phase 03 implementation candidate

Validator source, central contracts, policy, build and deterministic tests are submitted for review. CI and independent review remain required; behavioral cases are proposed, not executed. No release or activation is authorized.
