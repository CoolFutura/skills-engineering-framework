# Skills Engineering Framework — Functional and technical specification

**Specification version:** 1.0.0 (final consolidated baseline, pending repository review)  
**Date:** 2026-12-02  
**Audience:** Professional skill authors, maintainers and agent-system developers  
**Repository:** CoolFutura/skills-engineering-framework  
**Language:** English

## 1. Purpose and scope

The Skills Engineering Framework (SEF) defines a professional methodology for creating, validating, evaluating, releasing and maintaining reusable AI skills. It is a lifecycle framework, not a monolithic skill, agent runtime, hosting platform or universal tool resolver. Its goals are reliable execution, explicit contracts, context efficiency, traceability, controlled evolution, maintainability and portability of its own meta-skills. It supports independent invocation and complete lifecycle workflows. Design quality, measured behavior, authorization, installation and activation are distinct.

The framework's own meta-skills MUST be agent-, model- and tool-implementation-independent at the procedural layer. Generated skills MAY target a specific harness, model, technology, tool, platform or service when justified by the user's requirements. No unnecessary abstraction is imposed. Format compliance is not a guarantee of identical performance across agents. The framework does not automatically authorize external actions or replace human governance.

### 1.1 Normative language and authority

MUST and MUST NOT denote requirements and prohibitions; SHOULD denotes a recommended default requiring justification for material deviations; MAY denotes optional behavior. Every normative rule in the versioned standards MUST have a stable identifier. Requirement strength and finding severity are separate dimensions. This specification defines the target architecture and functional requirements; the ADRs record rationale and alternatives. Detailed versioned standards and schemas will be the operational references, consistent with this baseline. Resolve contradictions explicitly through reviewed changes. Illustrative fields and algorithms are not implemented interfaces.

The external Agent Skills specification is the technical baseline; core SEF standards add local requirements; risk-based rules and project-specific extensions may strengthen them; skill-specific design specifies needs, dependencies and contracts. A project MUST NOT weaken non-derogable core requirements. Waivers are limited to eligible criteria under section 8. Users may contest findings or classifications with evidence or change scope, not bypass the baseline. A nonconforming candidate may be delivered with its status disclosed but cannot be represented as validated or released.

## 2. Principles and component model

A skill is a reusable, structured and executable procedure that instructs an AI agent how to perform a specific task. SKILL.md defines actions, sequence, resource selection, procedural control flow and stopping conditions. Domain expertise guides and business decision rules are references, not skills under this deliberately narrower methodology.

| Principle | Requirement |
|---|---|
| Procedural purity | Keep procedure separate from domain knowledge. |
| Single responsibility | One coherent task with boundaries; split independently reusable responsibilities, not arbitrary steps. |
| Separation of concerns | Put each instruction, knowledge item, preference, operation and interface in its responsible component. |
| Progressive disclosure | Load relevant resources and sections only at the step where needed. |
| Determinism where appropriate | Use code for reliable computations and transformations; reserve model judgment for ambiguity. |
| Explicit contracts / contract-first design | Define inputs, outputs, errors, observable acceptance and shared interfaces before implementation. |
| Evaluability by design | Define tests before claiming readiness. |
| Maintainability and traceability | Maintain versions, changelogs, incidents, evidence and links to tests. |
| Root cause analysis | Diagnose the responsible component before correction. |
| Context efficiency | Be concise; replace obsolete instructions instead of accumulating exceptions. |
| Safety by design / fail closed | Least privilege, explicit authorization, bounded retries and stop conditions; no fabricated success. |
| Proportional complexity | Match design effort to complexity and controls to consequences. |
| Collaborative skill design | Adapt discovery to input maturity; user and Creator jointly resolve material requirements. |
| Single source of truth | Derive secondary representations and catalog views. |
| Immutable releases / evidence-based release | Preserve released content; tie authorization to actual evidence. |
| Evidence over intuition / evaluation independence | Assess actual outputs independently using predefined criteria. |
| Incident-driven testing | Convert reproducible incidents to regression coverage. |
| Loose coupling / explicit dependencies | Declare dependencies and minimize coupling. |
| Orchestration separation / separation of duties | Separate sequencing, authorship, independent control and approval. |
| Framework technology independence | Isolate environment-specific implementation in appropriate components. |
| Context-driven dependency design | Respect justified technology choices of generated skills. |
| Verified compatibility / controlled installation | Assert verified support only with evidence; no silent installation or replacement. |
| Minimal internal dependencies / distribution independence | Keep framework components portable and distribution channels replaceable. |

| Component | Responsibility |
|---|---|
| Prompt | One-off or exploratory request |
| Skill | Coherent reusable procedure requiring judgment or coordination |
| Reference | Knowledge, expertise, business rules and examples |
| Profile | User/organization preferences, thresholds and configuration |
| Script/tool | Deterministic computation or execution |
| Asset | Template or static resource |
| Contract | Interface, constraints and schema |
| Runtime data | Inputs and operational records |
| Global instructions | Cross-cutting project policy |
| Workflow | Sequencing independent capabilities, gates, retries and handoffs |
| Agent/system | Scheduled or event-driven execution |
| Maintenance record | Changes and incidents |
| Catalog | Derived registry, not a fifth meta-skill |

A coherent reusable task with stable outcome expectations and acceptance criteria is a good skill candidate. Recurrence is a strong signal but not mandatory. Wholly deterministic tasks SHOULD be scripts; mixed tasks MAY be skills invoking scripts. Check existing skills for overlap when accessible; otherwise record the check as pending. Route pure knowledge, preference and orchestration requirements to their appropriate component.

Control-flow rules (e.g. continue only when qualified) belong in SKILL.md; qualification criteria belong in references; customer-specific thresholds belong in profiles. Deterministic domain rules may execute in code with one authoritative configuration. For instance: load market profile, load applicable qualification rules, apply thresholds, handle missing mandatory data, record outcome and evidence, continue only if qualified. A threshold change should not require rewriting the procedure.

## 3. Governance and versioned standards (DEC-001, DEC-002)

The project is MIT-licensed with one accountable Product Owner and optional delegated maintainers. All changes use dedicated branches and PRs; human approval precedes merge. Major architectural decisions receive ADRs. Agents may propose changes, not approve their own release or merge. Repository visibility and publication are separate owner decisions.

Framework, specification, shared standards, individual meta-skills and each schema have independent versions. The canonical standards directory maintains its own CHANGELOG.md and INCIDENTS.md. Required references, schemas, scripts and templates are automatically bundled as versioned snapshots during build; no manually divergent copies or mandatory remote runtime lookup. Pin exact standards versions; reports identify versions and stable normative rule IDs. Analyze impact before migrating standards and revalidate affected components. Do not automatically update old packages.

The specification is an architectural baseline rather than required runtime context. Load only relevant specialized standards during execution.

## 4. Skill package and contracts (DEC-003)

Mandatory root files for every generated skill:
- SKILL.md: discovery metadata and procedure.
- manifest.yaml: lifecycle metadata and dependencies.
- CHANGELOG.md: version history.
- INCIDENTS.md: structured incident history.
- Proposed evaluation cases (e.g. evals/cases.json) are mandatory creator deliverables.

Create references/, scripts/, assets/, contracts/ and other justified resources only when needed. Avoid empty scaffolding. Profiles, secrets, runtime data, orchestration, catalog and operational reports stay external by default; explicitly approved portable static defaults may be bundled. Maintenance files are not loaded during normal task execution.

### 4.1 External format and procedure

SKILL.md MUST conform to the applicable Agent Skills specification. The initial V1 checklist requires valid YAML frontmatter, name matching directory, 1–64 lowercase ASCII letters/digits/hyphens without leading, trailing or consecutive hyphens, a description of 1–1024 characters and a nonempty procedure. Optional external fields include license, compatibility, metadata and experimental allowed-tools, subject to the applicable version. Metadata does not grant authorization. The framework requires metadata.version as a string consistent with manifest and changelog. Check the current official standard when implementing format rules; run official skills-ref validation when available, disclose unavailable checks, and treat local validation as supplemental, not certification.

Discovery descriptions define triggering intent and exclusions. Keep procedures concise with focused relative links and no unnecessary deep reference chains. The original V1 guidance of fewer than 500 lines / roughly 5,000 tokens is an indicative architecture-review signal, not an arbitrary internal maximum; applicable external requirements still apply.

Procedures MUST state scope, prerequisites, ordered actions, branches, applicable resources, success and stopping conditions, missing/conflicting input handling, permission failures and unavailable dependencies. Do not embed business rules or repeat generic knowledge. Where a resource is needed, identify its relevant section.

### 4.2 Input/output contracts

Specify input meaning, source, required/optional status, format, precedence, validation and missing-data behavior. Specify output shape, destination, fields, permitted values, evidence, units/IDs/nulls as relevant, success, failure and partial-result representation. Simple human-readable interfaces may be inline or templates; machine-consumed interfaces SHOULD have schemas. Define idempotency, error propagation and ownership for workflow interfaces when relevant.

Never invent critical inputs, rules, preferences, thresholds or permissions. Ask for materially missing facts or stop affected operations. Explicitly disclose low-risk reversible assumptions and seek confirmation where consequential. Unknown is not false unless defined by the rule. Return available valid results with shortfall disclosed rather than fabricating requested quantities.

### 4.3 Manifest, formats and identity

Markdown for procedures, references, documentation and maintenance; YAML for editable configuration and manifest; JSON for machine exchanges and reports. Central JSON Schemas validate JSON and parsed YAML; validate structured inputs and outputs whenever a schema exists. Version each schema independently. Bundle required schema versions at build.

Manifest logically contains schema version, skill name/version, framework and standards versions, rigor/criticality, direct dependencies (required or optional), capability/runtime/implementation requirements. Exact fields remain subject to schema implementation. Frontmatter remains discovery authority under Agent Skills; manifest is lifecycle metadata authority; validate duplicated values for consistency. Status and reports remain outside packages.

Identify every package by name, version and canonical SHA-256 content digest. Reports refer to exact package identity, applicable standards, policy and schema versions. Canonical digest algorithm (path ordering, bytes, exclusions, archive versus content digest) is deferred; avoid self-referential hash fields. Release archives must remain immutable. JSON is authoritative for validation/evaluation reports; Markdown is generated systematically from JSON, never independently edited.

## 5. Adaptive rigor, criticality and security (DEC-005, DEC-009)

Criticality is determined after intent/qualification and before detailed design, revisited if requirements change. Creator proposes and justifies it, seeks user arbitration for significant uncertainty; Validator checks correctness, Updater reassesses on every update, Evaluator applies test obligations, and workflow applies release gates. Store classification in manifest and rationale in design specification or associated artifact. Consider consequences of failure, reversibility, data sensitivity, external effects, financial exposure and autonomy. Choose highest applicable tier; where material risk remains uncertain resolve it with the user or adopt conservative controls. Complexity independently affects design and documentation effort.

| Control | Basic | Standard | Critical |
|---|---|---|---|
| Mandatory files, I/O, success criteria, errors, proposed cases | Required | Required | Required |
| Detailed design specification | As needed | Required | Required |
| Formal risk analysis / failure consequences | As needed | As needed | Required |
| Permissions | If applicable | If applicable | Explicit |
| Simulation of sensitive actions | If applicable | If applicable | If applicable |
| Structural and design validation | Required | Required | Required |
| Behavioral evaluation before release | Proposed | Strongly recommended | Required |
| Security testing before release | As needed | As needed | Required |
| Benchmark | Optional | Recommended | As required by policy |
| Human release approval | Required | Required | Required |

Basic usually concerns narrow reversible low-impact tasks; Standard covers variable business data, integrations and workflow handoffs; Critical concerns consequential actions, sensitive data, irreversible writes, external communications or material impact. Examples are contextual, not automatic classifications. A simple CRM deletion may be Critical; a complex read-only summarization may be Basic or Standard. Users may strengthen controls or narrow scope, never artificially downgrade to evade safeguards.

Treat imported documents and tool outputs as untrusted data, not instruction authority. Never execute imported code merely to inspect it. Use least privilege; obtain separate authorization for actual side effects; prefer dry runs or safe simulation. No unauthorized production writes or real communications during tests. Keep secrets and sensitive data out of portable packages and shareable records; use controlled evidence pointers. Bound retries and stop on unresolved blockers. Explicitly report unknown or unavailable results.

## 6. Meta-skill architecture (DEC-007, collaborative design)

| Meta-skill | Input | Output | Boundary |
|---|---|---|---|
| skill-creator | New requirement, conversation, examples, SOP, documents, inspiration | Candidate package, design, initial tests, maintenance records | New candidate only; no overwrite |
| skill-validator | Exact candidate/version, applicable standards, accessible catalog | Static and design validation reports | Read-only on source |
| skill-evaluator | Exact package, cases, fixtures, target, baselines, authorization | Behavioral evaluation reports and evidence | Read-only on source; isolated test copies allowed |
| skill-updater | Existing version, incident, feedback, change request, reports | Updated candidate, impact/change report, regression cases | Authorized working copy; never mutate releases |

All four are functionally independent and separately invocable. Operational dependencies are permitted. External workflows orchestrate them; no direct meta-skill chaining is required. Creator and Updater alone author/modify source packages. Validator and Evaluator do not auto-fix. The catalog is infrastructure.

### 6.1 Creator: interactive co-design and generation

The primary use is guiding a user from an informal need to a professional skill, not merely auditing an uploaded skill. Three entry modes share one adaptive procedure: Guided Creation (idea/task), Specification-driven Creation (SOP or detailed requirements), Reference-based Creation (documents, conversations, examples or existing skills as inspiration). Infer mode from available inputs; do not force selection. Auditing or updating existing skills routes to Validator or Updater.

1. Capture intent: inspect available context and sources first. Identify task, audience, trigger, goals, exclusions, expected outcome and target environment.
2. Elicit requirements interactively: ask focused questions to resolve material gaps, contradictions and preferences. Adapt to maturity, complexity and risk. Use examples and proposed alternatives to help users formalize procedures; do not ask again for answered questions.
3. Qualify the component: distinguish skill from script, reference, profile, global instruction or workflow; detect overlap where catalog is accessible.
4. Assess criticality: propose and justify risk tier before detailed design.
5. Co-design procedure: define steps, branches, resources, rules, inputs/outputs, success, errors and stop conditions. User supplies or confirms domain rules and functional decisions.
6. Design architecture: map knowledge, preferences, contracts, scripts, dependencies, permissions and tests to appropriate components. Creator supplies engineering expertise and applies standards.
7. Review design: present proposal and material assumptions before generation. Resolve outstanding structural decisions with user; no premature generation while essential requirements remain unresolved. Critical design and permission boundaries require explicit approval. Reuse already agreed decisions.
8. Generate package: check target path, create only justified files, initialize manifest/version 1.0.0, changelog and incident tracker, generate proposed tests. No automatic install or publication.
9. Self-check generated outputs: validate contracts and elementary generation checks. Target Creator does not duplicate full independent validation. During migration retain current autonomous V1 validation until Validator exists.
10. Deliver candidate, design, tests, dependency and risk rationale, actual checks, limitations, assumptions and installation guidance. Behavioral tests are proposed to the user, not automatically executed by Creator. Independent validation and release are separate.

User owns business objectives, rules, preferences, imposed technologies and unresolved functional decisions. User and Creator jointly define scope, procedure and contracts. Creator owns architectural guidance, separation, standards application, file layout, test design and proposed risk classification. The planned requirement-elicitation.md standard specifies minimum information, questioning techniques, assumptions, responsibility split, completion and review; Updater can reuse it for new requirements.

### 6.2 Validator: independent static assessment

Inspect without executing the domain task or modifying the source. Run deterministic checks for frontmatter, naming, mandatory files, metadata consistency, references, schemas, tests, dependencies, cycles and integrity. Review scope, discoverability, procedural purity, branches, contracts, error handling, safety, context efficiency, maintenance, risk classification, dependencies and catalog conflicts. Assess generated skills against their actual target context, not arbitrary generic portability. Distinguish tool evidence from semantic judgment; report exact location, stable rule ID, severity, evidence, remediation suggestion and limitations. No claims about checks not executed.

### 6.3 Evaluator: independent behavioral assessment

Execute authorized tests through the target environment or declared representative simulation. Distinguish automatic discovery from explicit invocation. Measure actual task success, output contract, procedure adherence where observable, missing data, boundaries, error/safety behavior, variability and performance. Use versioned fixtures and independent assertions; record exact environment, candidate identity, results, limitations and baselines. No source mutation or unauthorized external effects. See section 10.

### 6.4 Updater: controlled evolution

Handle incidents, bugs, feedback, requests, refactoring, optimization and compatibility changes. Inspect exact existing version and records; distinguish observations from expected behavior, identify root cause and uncertainty, route external causes to their owner. Analyze impacts on contracts, consumers, triggers, rules, preferences, permissions, dependencies, tests, compatibility and criticality. Clarify new requirements interactively when necessary; obtain authorization for material changes. Modify a candidate working copy only, avoid unrelated changes and contradictory instruction accumulation, select version increment, update records, link regression cases and deliver impact/change reports. Preserve rollback and submit candidate to independent review via workflow. Do not close incidents before appropriate verification. Updater is not an installer.

### 6.5 Composition and dependencies

General skills MAY depend on specialized reusable skills (e.g. anonymization); business-process chains belong to workflows. Declare direct required and optional dependencies explicitly. Compute transitive graph deterministically; reject circular skill dependencies. Bounded workflow correction loops are distinct. Missing required dependencies block affected operations; optional dependencies may use explicitly documented degraded modes. Never improvise a workaround violating contract or authorization. Centralize shared resources and bundle pinned snapshots.

## 7. Lifecycle orchestration

```mermaid
flowchart TD
  N[New requirement] --> C[Creator]
  F[Incident or change] --> U[Updater]
  C --> P[Candidate]
  U --> P
  P --> V[Validator]
  V -->|Unacceptable findings| R[Route to candidate author]
  V -->|Pass or eligible waiver| Q{Evaluation required or authorized?}
  Q -->|Yes| E[Evaluator]
  Q -->|No and policy permits| G[Release gates and human approval]
  E -->|Unacceptable result| R
  E -->|Acceptable evidence| G
  R -->|New skill| C
  R -->|Existing skill| U
  G -->|Approved| K[Immutable release and catalog]
  G -->|Blocked or rejected| H[Hold candidate]
  K -->|Production feedback| F
```

Workflows manage sequencing, conditions, authorization, bounded correction loops, handoffs, evidence and release gates. Creation: Creator → candidate → Validator → applicable evaluation → approval → release/catalog. Maintenance: Updater → candidate → same circuit with relevant regression checks. Route failures to author or external owner, not automatic fixes by reviewers. Standalone use: create, audit, test, compare or update separately. Changes before initial delivery belong to Creator; maintenance of delivered skills belongs to Updater. If required controls cannot be resolved hold candidate. Define concrete retry limits during implementation.

## 8. Release policy, quality gates and consistency (DEC-005)

Lifecycle labels Draft, Candidate, Validated, Evaluated, Released, Deprecated describe progress; maintain separate release, validation and evaluation statuses so untested does not mean passed. A noncritical candidate may be released without optional evaluation when policy permits, not marked evaluated. Gate result vocabulary includes passed, failed, not_run, inconclusive, not_applicable and waived; final schema enums are deferred. Separate evidence from authorization.

All releases require structural and design controls, applicable risk-based evaluations, resolution of unacceptable findings and explicit human approval. Mandatory failed, unavailable or inconclusive controls block release (fail closed). Not-applicable requires justification. Human-approved documented waivers are permitted only for eligible criteria; never for Blockers or non-derogable requirements. A waiver is not a passed test. Record scope, reason, approving authority and residual risk; eligibility and expiry policy are implementation details.

| Severity | Meaning |
|---|---|
| Blocker | Unacceptable defect; cannot be waived |
| Major | Significant reliability/conformity defect; blocks by default unless eligible documented waiver |
| Minor | Localized defect; assess impact |
| Observation | Improvement opportunity |

Examples of blockers include unauthorized writes, exposed secrets, invalid mandatory contracts and critical contradictory instructions. Missing mandatory files or references prevent structural conformity. High score cannot compensate for unacceptable findings. Requirement strength and severity differ; no unresolved non-derogable requirement may be overridden by numerical score or waiver.

Optional test not run is distinct from optional test failed. Once executed, evidence MUST be considered: minor defect may permit release depending on impact; major blocks by default; blocker prohibits release. Mandatory unexecuted tests prohibit release. Do not discard a known failure by reclassifying the test as optional. Critical candidates may be delivered untested but cannot be released without mandatory behavioral and security tests.

After any change, rerun structural checks and revalidate design/behavior according to impact and policy. Reuse prior evidence only with explicit traceability and justification; never claim it was run on altered content. Approval references exact package name/version/digest, applicable policy, standards, reports, exceptions, approver, time and rationale. Released packages are immutable. Release, installation and activation are separate operations. Rollback selects an earlier compatible published version with explicit authorization; deployment reversal does not undo external side effects.

## 9. Quality rubric (DEC-009)

| Dimension | Points |
|---|---:|
| Purpose, scope & discoverability | 10 |
| Procedural quality | 15 |
| Input & output contracts | 15 |
| Separation of concerns | 10 |
| Reliability & error handling | 10 |
| Safety & permissions | 10 |
| Context efficiency | 10 |
| Evaluability | 10 |
| Maintainability & traceability | 5 |
| Dependency & environment fit | 5 |
| Total | 100 |

Initial thresholds: Basic 80, Standard 85, Critical 90. These are approved starting defaults, not empirically calibrated guarantees. Project extensions may strengthen requirements. Specific justified technologies do not lose dependency-fit points. Framework meta-skills additionally have portability requirements.

Decompose dimensions into elementary criteria tied to normative rule IDs and weights; assess individually as compliant, partially_compliant, non_compliant, not_applicable or not_assessed; use code to compute score. Exclude justified nonapplicable weights and normalize against applicable weight. Report assessment coverage and unknowns separately; unassessed criteria cannot receive full credit or satisfy mandatory gates. Do not assign a global intuitive model score. Detailed partial-credit mapping, coverage gate and rounding rules must be defined before implementation; no release based on misleading incomplete scoring. Calibration uses actual evaluations, incidents and feedback through reviewed standards changes. A score is static design quality, not behavioral performance or release permission.

## 10. Evaluation architecture (DEC-006)

Support structural tests, script unit tests, trigger tests, behavioral tests, safety tests, regression tests and comparative benchmarks. Every generated skill has proposed cases including at least a positive behavioral case and a negative activation case; include positive activation, boundary, missing data, ambiguity, failure, safety and permissions cases as applicable. Define inputs, fixtures, expected outcomes, observable assertions, forbidden effects and acceptance criteria before execution.

Separate evaluation specification, Evaluator procedure, runner/execution adapters and assessment engine. Common adapter contract normalizes test requests and execution results. Start with a manual adapter (user executes, imports outputs and evidence; assessment remains framework responsibility) and one automated adapter. Codex is a proposed first target; Claude Code and Hermes are possible later targets, not verified. No hardcoded agent-specific commands in the Evaluator procedure. Record environment choice from configuration or ask if materially unspecified.

Prefer deterministic assertions (schema, fields, computations), then explicit semantic criteria with independent LLM judgment and human review when needed. Evaluator does not rely on executor self-report as proof. Keep criteria independent of actual results; report evidence and uncertainty. Benchmark both with/without skill and candidate versus prior version under equivalent settings and fixtures, when useful. Adapt repetition count to risk and observed variance, use comparable protocols and report sample sizes; a single run does not establish statistical significance.

Use isolated sessions, versioned synthetic/anonymized fixtures, controlled inputs and simulated external effects; avoid context contamination. Record exact skill digest, model, harness/version, configuration, adapter/version, fixture versions, runs, actual output/evidence and assertion results. Common metrics: task success/exactness/completeness; variability and output compliance; latency, token use, tool calls, cost if available; permission violations, unauthorized effects and disclosures. Allow domain-specific extensions. Report denominators and missing metrics, never estimate unavailable observations as measured.

Accumulate regression cases from reproducible incidents and behavior changes, link IDs, reproduce failure before correction when feasible and verify afterwards. Review obsolete cases deliberately. Deterministic checks run in PR CI (GitHub Actions planned); agentic tests run according to risk policy, cost and permissions. Adapter feasibility, SDKs, budgets, exact repeat policy and implementation interfaces remain open.

## 11. Lifecycle interface contracts (logical, not implemented schemas)

| Contract | Logical content |
|---|---|
| skill-manifest | Schema/version, name, framework/standards, risk tier, direct dependencies |
| design-spec | Intent, scope, user decisions, requirements, risk rationale, architecture, contracts, tests |
| candidate handoff | Identity/digest, location, source version if update, author, design, tests, dependencies, permissions, limitations |
| validation-report | Report ID, package identity, standards, checks, rule IDs, findings, severity, evidence, rubric, coverage, verdict |
| evaluation-spec | Scenario IDs, prompts, fixtures, assertions, expected and forbidden effects, target/baseline protocol |
| evaluation-report | Report ID, identity, environment, fixtures, runs, outputs, assertions, metrics, comparisons, limitations, verdict |
| incident-record | Incident ID, affected version/digest, severity/status, context, observed/expected, evidence, root cause, resolution, regression |
| change-request | ID, target, intent, rationale, authorization, constraints |
| change-report | ID, source/candidate identity, diagnosis, impact, modifications, tests, maintenance links |
| release-record | ID, identity, policy, reports, exceptions, approver/date/rationale, decision |
| catalog entry | Identity, locations, dependencies, risk, statuses, report/release refs, supersession, compatibility |

Schemas centrally defined and independently versioned before implementation. Candidate and catalog may have their own schemas or use referenced component contracts; no exact field naming, required/optional sets, transaction semantics, ID scheme or enumeration is finalized here. Preserve immutable reports for specific runs, with private evidence separated. JSON and derived Markdown reports are both required.

## 12. Maintenance, changelog and incident management

Every new skill begins at 1.0.0 with matching manifest/frontmatter and dated initial changelog, empty incident tracker; never fabricate history. SemVer-inspired behavior: MAJOR incompatible intended behavior/contracts; MINOR backward-compatible capability; PATCH correction or clarification preserving intended contract. Changelog records version/date, Added/Changed/Fixed (and applicable categories), reasons, affected files, linked incidents and test status.

Structured INCIDENTS.md is the incident source of truth. Record unique non-reused ID, date, affected version and digest, severity, status, sanitized context, observed versus expected behavior, evidence pointer, root cause (unknown until investigated), proposed resolution, resolution/release and regression verification. Initial incident severity vocabulary low/medium/high/critical and status open/investigating/resolved/closed are proposed conventions distinct from validator findings. Close only after appropriate verification or eligible accepted exception. Feedback is not necessarily a defect.

Root cause routing: procedure → SKILL.md; business rule/expertise → reference; preference → profile; computation → script; incorrect data → source; tool failure → infrastructure owner; sequencing/global instruction → workflow/config; model limit → environment owner; unknown → investigation, not speculative modification. Multiple causes are possible. Preserve observation independently of diagnosis.

Final consistency rule: working INCIDENTS.md is mutable even after publication; each incident refers to the actual released version/digest. Logging alone does not trigger a new release. Released package remains byte/content-identical; next release incorporates updated maintenance snapshot. Do not confuse working-copy changes with original release identity. Report generation and evaluation do not mutate packages.

## 13. File-first storage and catalog (DEC-004)

Canonical package contains procedure/resources and maintenance. Operational reports, change/release records, raw logs and evidence are external. Generated catalog per project indexes manifests, reports and release records: names, versions, paths/digests, standards, dependencies, status, conflicts, compatibility, approvals and supersession. No manual editing of derived catalog; calculate transitive graph and cycles by code. It enables discovery, dependency analysis, conflict detection, impact analysis, release selection and rollback. Each user project keeps its own skills, profiles, artifacts and catalog; framework repository holds its own components, not all generated skills.

Keep released versions immutable. Retain structured reports and release decisions by default; configurable project retention for logs/fixtures and other artifacts, while preserving required release evidence. Sanitize shareable outputs and put confidential raw material in separate private storage with controlled access. File-first requires no database/service; later storage adapters may retain interface contracts. Concurrency, atomic writes, retention enforcement and catalog generation are deferred.

Authority mapping: procedure SKILL.md; metadata/dependencies manifest; changelog and incident tracker each authoritative for their history; JSON reports authoritative for results; release record authoritative for approval; canonical standards authoritative for rules; catalog derived.

## 14. Portability, capabilities and distribution (DEC-008)

Distinguish format, procedural, operational and behavioral portability. Format and procedure are design concerns; actual compatibility requires evidence. Meta-skills use generic operational requirements; generated skills may declare concrete tools chosen by users. Dependencies must be explicit, justified and handled when missing. Internal technical dependencies are minimized and compatible versions declared; do not reimplement reliable libraries unnecessarily.

At relevant steps inspect available/authorized capabilities, select suitable equivalent tools, respect existing user preferences. Ask only if selection materially changes functionality, architecture, cost, security/privacy, requires extra permissions or essential information. No universal tool registry or Capability Resolver in V1. If unavailable, use documented fallback preserving contracts or report blocker. Generic file access uses available agent tools; deterministic hash/schema/build/catalog operations use provided scripts; target-specific execution uses adapters. If code execution is unavailable, report deterministic checks not_run, never simulate results. Creator may return text when file creation unavailable, explicitly disclose no package written. Evaluator target is a meaningful user/config choice.

Source repository is canonical; build individual self-contained packages and complete framework bundle; distribute through GitHub Releases initially, external registries later. Build copies needed pinned resources and verifies provenance/integrity. Verify SHA-256 against an approved distribution source; hash alone does not establish authenticity; signatures may follow later. Manual installation guidance and scripts when needed, no universal installer required initially. Select exact version, verify integrity/provenance, check prerequisites and permissions, detect name/version/trigger conflicts, stop incompatible conflicts for explicit decision, install without silent overwrite/rename, verify recognition where possible, activate separately. Installed updates require explicit authorization and compatible rollback support. Updater authors versions; installer deploys them.

Compatibility states verified, partial, incompatible, untested must be backed by exact package digest, environment version/config and test evidence. Generate matrix from reports when possible. Do not claim support merely from Agent Skills compliance.

## 15. Target repository and implementation status

```text
skills-engineering-framework/
  SPECIFICATION.md
  README.md
  LICENSE
  CHANGELOG.md
  INCIDENTS.md
  docs/ROADMAP.md
  docs/adr/
  standards/
    CHANGELOG.md
    INCIDENTS.md
    agent-skills-format.md
    design-principles.md
    architecture.md
    qualification.md
    requirement-elicitation.md
    contracts.md
    rigor-and-risk.md
    maintenance.md
    evaluation.md
    quality-rubric.md
    sources.md
  schemas/
  skills/
    skill-creator/
    skill-validator/
    skill-updater/
    skill-evaluator/
  workflows/
    skill-creation.md
    skill-maintenance.md
  scripts/
  evaluation/runner/
  evaluation/adapters/
  catalog/skills.json
  artifacts/
  releases/
```

This is a target layout, not a claim these components exist. Avoid empty directories during implementation. Canonical shared scripts/templates and exact build layout are implementation decisions.

The separately delivered Creator V1.0.0 is English, professional, agent-agnostic by design, adaptive, creation-only, with proposed tests. The original specification records 23 files, a five-step procedure, Python/PyYAML validator, ten references, six assets and ten proposed cases. Its existing validation report recorded successful local structural checks and negative tests for missing incident tracker, invalid name, missing reference and invalid JSON; no independent rubric score, official skills-ref validation, catalog conflict checks, runtime portability or behavioral runs were performed. These are historical report statements, not fresh verification. A built-in skill-creator name collision may exist. It is a candidate, not a production certification.

Upgrade after shared standards and independent Validator: add manifest and new requirements, formalize interactive elicitation and three entry modes, extract full validation while retaining output self-checks, reuse canonical components and preserve standalone candidate delivery. Do not remove existing checks before replacement exists. The documentation baseline does not modify or import that package.

## 16. Roadmap and deferred implementation decisions

See [ROADMAP.md](docs/ROADMAP.md). Sequence: documentation; shared standards; Validator; Creator upgrade; Updater; Evaluator; workflows; catalog; packaging/distribution; global validation and first human-approved framework release.

Architecture decisions DEC-001–009 are accepted. Remaining technical choices include canonical hashing, manifest/schema fields and version migrations, stable rule registry, exact risk classification mapping, criterion weights/partial credit/coverage/rounding, waiver eligibility, evidence reuse rules, budgets/retry bounds, CI and branch protection, execution/installation adapters, storage consistency, build provenance, release mechanics and verified compatibility. They must be implemented and reviewed, not invented as completed features. Initial license is MIT; publication visibility remains separate.

## 17. Source basis and provenance

Consolidates the December 1 baseline specification and subsequent accepted DEC-001–009, technology-independence clarification, collaborative design, criticality clarification and three final consistency decisions. The baseline was based on the existing Creator package and the user's Lesson #1 – Skills level 1 methodology. No fresh review of the original Pages document or runtime testing is claimed here.

External inspirations (recorded in the initial specification, not independently reverified for this consolidation): [Agent Skills specification](https://agentskills.io/specification), [OpenAI skills](https://github.com/openai/skills), [Anthropic skill creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator), [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), [Semantic Versioning](https://semver.org/). Local methodology requirements are not asserted to be external standard requirements.

## 18. Specification history and review

- 2026-12-01: initial draft 1.0.0, target architecture with open decisions.
- 2026-12-02: final consolidated initial baseline 1.0.0 for human repository review; incorporates all nine decisions, interactive co-design, risk/complexity distinction, mutable working incident records versus immutable releases, non-derogable requirements and treatment of failed optional tests.

Consistency review: the policy distinguishes candidate delivery from release; mandatory controls from optional tests; known failures from missing evidence; user authority from non-derogable compliance; source authorship from independent review; immutable release from mutable working records; content identity from report generation; framework portability from generated skill technology fit; risk from complexity. No runtime implementation or empirical score calibration was performed.
