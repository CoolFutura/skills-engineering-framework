# Architecture and workflows

[Back to README](../README.md)

## Responsibility boundaries

SEF is an engineering methodology packaged as a single Agent Skills skill. The host remains responsible for model execution, available tools, skill discovery and storage, memory, permission enforcement and native automation or learning mechanisms. SEF does not act as a replacement runtime.

| Layer | Responsibility |
| --- | --- |
| Human operator | Defines business intent, resolves material decisions, authorizes consequential changes and approves release. |
| Host agent (e.g. Hermes) | Provides the context, tools, skill lifecycle mechanisms and execution environment. |
| Owner-approved governance policy | Defines review preferences, standing authority, reviewer scope and cadence per installation; persisted outside the portable package. |
| SEF | Routes engineering requests, guides design and review, documents evidence and produces candidates or findings. |
| Deployed skill library | Contains the approved skills that the host discovers and executes. |

Installation, activation, merge and publication are distinct from design approval or validation. SEF's guidance does not grant tool permissions.

## Components

| Path | Role |
| --- | --- |
| [SKILL.md](../SKILL.md) | Entry point; intent routing, common working rules and shared resource selection. |
| [workflows/create.md](../workflows/create.md) | Requirements, co-design, generation and validation of a new skill. |
| [workflows/validate.md](../workflows/validate.md) | Read-only assessment of source and behavior evidence. |
| [workflows/update.md](../workflows/update.md) | Baseline inspection, impact analysis, controlled modification and revalidation. |
| [references/governance.md](../references/governance.md) | Short runtime contract: current authority, effective assignment, report access, delivery and immediate safety exception. |
| [references/governance-setup.md](../references/governance-setup.md) | On-demand administrative Setup/Configure, protected persistence and migration. |
| [references/governance-digests.md](../references/governance-digests.md) | On-demand scheduled delivery, occurrence and receipt reconciliation. |
| [references/skill-standard.md](../references/skill-standard.md) | Format baseline and local SEF engineering requirements. |
| [references/best-practices.md](../references/best-practices.md) | Guidance for design, tools, permissions, testing and evolution. |
| [references/validation-checklist.md](../references/validation-checklist.md) | Applicable quality dimensions, evidence and result definitions. |
| [assets/SKILL.template.md](../assets/SKILL.template.md) | Adaptable starting point, loaded when useful. |
| [tests/acceptance.md](../tests/acceptance.md) | Development-time acceptance scenarios for the framework. |

Resources are loaded on demand; no separate validator installation, registry, mandatory schema or orchestration engine is required. The workflow documents and references remain the authoritative sources for their respective rules.

## Engineering workflows

Operation, initiating actor and execution context are separate dimensions. Create/Update may be collaborative or autonomous (foreground/background); standalone Validate is read-only. The host remains responsible for invocation, native staging and delivery. A user request is collaborative, even when delegated. Agent-initiated generation requires confirmed standing authority; otherwise propose an opportunity only.

```mermaid
flowchart TD
    I["Engineering request"] --> R{"Intent"}
    R -->|Create| C["Requirements and co-design"]
    C --> A["Design checkpoint appropriate to mode"]
    A --> G["Generate non-active candidate"]
    R -->|Validate| X["Inspect existing package"]
    R -->|Update| U["Inspect baseline and assess impact"]
    U --> B["Resolve material changes and check authority"]
    B --> M["Prepare non-active or logical candidate"]
    G --> V["Validate candidate"]
    M --> V
    X --> V
    V --> E["Record scope, findings and evidence"]
    E --> F{"Material issue or readiness gap?"}
    F -->|Yes| D["Report limitations / draft"]
    F -->|No| O["Deliver scoped result"]
    D -.->|Authorized remediation| M
    O --> P["Exact eligible candidate proposal<br/>Create / Update only"]
    P --> H["Authorized human deployment decision"]
    H -.->|Approved and verified| L["Active version"]
```

This diagram summarizes the normal paths. A read-only Validate request ends with findings and recommendations; it never edits source or authorizes deployment. Creation and update can correct observed defects in the authorized working copy and rerun affected checks. Unsafe access, missing required capabilities or unresolved material requirements stop the affected work.

### Create

Start from an idea, specification, example or evidence of bounded agent learning. Check active and pending scope first. Collaborative creation requires explicit design approval before generation (a complete already approved design suffices); authorized autonomous creation escalates only unresolved material decisions. Generate a complete non-active candidate and validate it against the confirmed or established task.

### Validate

Inspect authorized source without executing untrusted code. Assess structure, functionality, instruction quality, robustness and safety. Distinguish an observed defect from missing evidence and an optional improvement. Run only authorized safe tests in an appropriate isolated context. Report PASS, WARNING or FAIL for the assessed scope, not a universal score or release decision.

### Update

Passively inspect the fresh original and its complete content identity, check pending proposals, identify affected contracts, preserve unaffected behavior and prepare a separate working copy or complete logical candidate. A clear minor user update can authorize a scoped edit; bounded autonomous updates require standing authority; material design or permission changes require explicit approval. Revalidate the complete resulting package and relevant baseline cases. Keep the original available for rollback, noting that rolling back files cannot undo external side effects.

## Lifecycle and review policy

The initiating actor determines the engineering mode, independently of operation and execution context. The owner-approved policy determines review destinations and cadence using origin, operation and interaction type. For explicit creation, approve the design first; a complete already approved design suffices. For a clear minor user update, no extra design ceremony is needed. Under an owner-approved standing policy, an agent can design and validate a bounded candidate from evidence in a foreground discussion or background review, escalating only material unresolved decisions. Without standing authority, propose opportunities only. Standalone Validate is read-only. Ordinary skill execution does not invoke SEF engineering.

For every new or changed candidate, keep active files unchanged, review the complete resulting package (physical or logical), then present one exact deployment proposal. Resolve the authorized review route and cadence from the installation policy; immediate origin, another private destination, a scheduled digest or a verified on-demand native review may be selected. The authorized human can approve, reject, request changes or defer; no response does not authorize installation. A material FAIL or readiness gap blocks deployment submission. On hosts without suitable verified native staging, provide a safe non-active working copy or exact patch/file contents; only an authorized human installs. The shared [candidate delivery rules](../references/skill-standard.md#candidate-delivery-and-human-approval) govern evidence, proposal identity, stale updates and post-approval verification.

### Setup and review preferences

Setup/Configure is an administration procedure rather than an engineering workflow. After discovery, the authorized owner confirms the standing scope for autonomous Create/Update, destinations for design questions/reports/deployment review, timing and reviewer authority. The host persists the policy outside the Git-managed package using a verified conditional or serialized owner save tied to the approved base, verifies capabilities, and makes policy available to relevant contexts. Ordinary execution does not load SEF. Authorized standalone inspection remains available before setup, but publishing the report requires separate verified authorization; Create/Update defer if applicable governance is missing or unsafe. The [runtime governance contract](../references/governance.md) is authoritative; load [Setup](../references/governance-setup.md) and [scheduled review](../references/governance-digests.md) only when applicable. Default preference changes do not replace an existing proposal's effective assignment; explicitly migrate exact IDs without modifying candidate identity/evidence or approval status, subject to current authorization. A digest is a reconciled view of native pending state, not another queue. Required safety warnings use a currently authorized route, and withdrawals never wait for a digest.

## Active versions and pending candidates

Two lifecycle requirements were approved after the independent counter-review of the core candidate. They were added in v0.2.0 and are retained under v0.3.0 configurable D1 routing, D2 minimal integration and the one-meta-skill architecture. Follow [Active Version Only and One Pending Candidate](../references/skill-standard.md#active-versions-and-pending-candidates). An unapproved new invoice-generator remains unavailable for normal skill execution; an update leaves the approved deployed version usable. Ordinary work may continue independently of the draft. Even if the draft is still in context, do not operationally use it. After authorized approval and verified application, refresh the active skill rather than use old cached instructions.

Before creating/updating, inspect both active skills and pending candidates by name and functional scope. Repeated invoice tasks without material new learning retain the same pending ID, with no second approval request. For an optional improvement to a still-current eligible proposal, prepare and validate the revision first; retain the old proposal if the revision fails and the old one remains eligible. If the authorized reviewer requests changes to the proposal or it becomes stale, unsafe or otherwise blocked, verify authorized withdrawal first, then prepare and validate the replacement; warn the reviewer to withhold approval and defer if withdrawal cannot be verified. Resume on positive evidence of prior withdrawal of the exact proposal, not mere absence from the queue. In both branches preserve the original operation, authority and effective assignment under current authorization, check fresh active/pending state and submit a new ID only for a validated replacement after verified withdrawal. Do not create a new skill under an alias for the same need. If the pending state is inaccessible, incomplete or conflicting, defer the affected engineering rather than bypass it. A native queue check is not an atomic uniqueness guarantee. Preserve the effective assignment (retained or expressly migrated), subject to current authorization; test concurrency and failure cases before enabling autonomous staging.


The authoritative rules for delivery, pending reconciliation and active-version isolation are in the [skill standard](../references/skill-standard.md). Native enforcement and actual host isolation must be verified separately.

## Example: invoice automation

Suppose an operator wants an agent to prepare customer invoices from approved business data.

| Stage | Example |
| --- | --- |
| Create | Clarify required inputs, customer and tax rules, invoice numbering, output format, missing data behavior and whether issuing an invoice is authorized. Agree on the design, then build a candidate using only confirmed tool contracts. |
| Validate | Check resource references, required rules and tool permissions; propose synthetic valid and invalid inputs, rounding checks and assertions that no real invoice is issued. Execute safe tests only when the environment supports them. |
| Update | Add multi-currency support after confirming exchange-rate and rounding rules. Preserve existing single-currency behavior and rerun relevant tests. |

A multi-step business process does not automatically need multiple skills. Split responsibilities only when it improves cohesion, independent reuse, testing or maintainability. Keep stable domain knowledge in focused references, templates in assets, deterministic calculations in scripts when justified, and credentials and mutable business data outside the portable package.

An agent's memory can inform engineering decisions, but required business rules and dependencies should not remain implicit in that memory. Document or reference them through authorized resources.

## Evidence and readiness

A format check does not demonstrate business correctness. A simulation does not establish actual host behavior. Author-side review is not independent review. Missing evidence is reported rather than silently converted into a pass.

See the [validation checklist](../references/validation-checklist.md) and [acceptance scenarios](../tests/acceptance.md) for the detailed guidance.
