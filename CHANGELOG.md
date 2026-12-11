# Changelog

## [Unreleased] — Hermes compatibility fix

- Require a 60-character final decoded description for the tested Hermes v0.23.6 target during Create/Update validation, including legacy descriptions. Use the trusted native Hermes YAML loader with exact file identity, strict duplicate/type checks and fail/unknown handling.
- Address independent review SEF11-01/02/03/05/06: validate the actual outgoing native root operation (at most one root write per skill), load host-specific details on demand, and preserve both exclusions in the agenda regression fixture. Retain the portable description bound, native approval and existing governance. Local checker and isolated native-source tests are not evidence of automatic Hermes invocation, live approval or activation. SEF's own description and Background Review runtime integration remain outside this targeted fix.

## [0.3.0] — Configurable governance core candidate, 2026-12-09

- Add an owner-authorized Setup/Configure administration procedure with capability discovery, persistent per-installation governance, separate standing authority for autonomous Create/Update and verified review routes by origin, operation and interaction type.
- Replace fixed origin/management-channel routing with configurable immediate, scheduled digest or on-demand review; retain individual human deployment decisions, authorized native recovery and minimal host integration. Preserve or explicitly migrate existing proposal routes; block on revoked authorization or unsafe delivery.
- Keep all v0.2.0 engineering and lifecycle safeguards, including L01 withdrawal timing and Active Version Only. No separate scheduler, queue, schema, runtime engine or approval UI. Host integration, persistence and delivery behavior require actual verification; no installation or runtime readiness claimed.
- Address independent review GOV-01–GOV-06 and DOC-01–DOC-02: current authorized safety/recovery routing, protected policy saves, effective per-proposal assignment and explicit migration, occurrence/receipt-based digest reconciliation, independent report-publication authorization, optional first-use Setup and documentation alignment. Load separate administrative and scheduled-review references only when applicable. T18/T20/T22/T23 countercases specify host verification; no new host capability or enforcement is claimed.

## [0.2.0] — Core candidate, 2026-12-08

- Route operation independently of collaborative/autonomous origin and foreground/background context; qualify agent learning and require standing authority for bounded candidate generation.
- Make design approval mode-aware while preserving mandatory separate authorized human deployment approval for all created/changed packages.
- Validate materialized or complete logical candidates before staging; preserve baselines, regressions, scoped evidence, and exact proposal correspondence. Handle stale and superseded proposals, failure and non-response without direct-write bypass.
- Reuse verified native staged approval or portable non-active fallback. Route user-initiated review to the originating discussion and agent-initiated review to the configured management destination (D1 routing).
- Document Hermes v0.23.6 setup, native gate/batch limitations, Curator archival/lock, and minimal notification integration requirements (D2 minimal). Dedicated delivery mechanism and runtime verification remain pending target-host access; no installation or full Hermes readiness claimed.
- Preserve the lightweight inventory, template, license, v0.1.0 evidence and Git archives. Add acceptance scenarios and separate author-side verification evidence from host execution.
- Address independent review R02–R06: passive target inspection, complete content-based baseline identity, exact pending-payload/result reconciliation, combined-request routing and reproducible follow-up evidence. R01 and actual Hermes-specific R02/R03 integration checks remain open for target-host rollout.
- Add owner-approved Active Version Only and One Pending Candidate per skill/equivalent functional need after the counter-review: keep pending content out of ordinary execution, refresh verified active versions, check active/pending overlap, retain unchanged proposals, validate and safely replace justified revisions. Add T16–T17; actual host isolation, queue access, race handling and deduplication remain unverified. No new runtime component or mandatory dependency.

- Resolve lifecycle review finding L01: distinguish optional improvements to eligible proposals (validate first) from authorized requests to revise a proposal or stale/unsafe/blocked proposals (verified withdrawal first); permit safe resumption after confirmed withdrawal, and refine T10/T17 with paired failure and race cases. No new runtime component or native enforcement claim.

## [0.1.0] — Candidate, 2026-12-06

- Introduce one portable meta-skill with Create, Validate and Update workflows.
- Consolidate the format, design practices and validation checks into three focused references; add an adaptable SKILL.md template.
- Replace infrastructure-first development with proportional co-design, scoped validation, safe tests and versioned updates.
- Add lightweight acceptance scenarios; document the difference between author-side review, simulation and target-runtime execution.
- Preserve the prior specification, standards, scripts, tests and PR #4 Validator implementation in dedicated archive branches. The prior baseline was unreleased; no accepted production release is being removed.
- Retain MIT licensing, explicit user authority and human approval before merge or deployment. No installation or release is claimed by this candidate.

Historical changelog: [pre-lightweight baseline](https://github.com/CoolFutura/skills-engineering-framework/blob/archive/pre-lightweight-main/CHANGELOG.md).
