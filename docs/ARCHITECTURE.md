# Architecture and workflows

[Back to README](../README.md)

## Responsibility boundaries

SEF is an engineering methodology packaged as a single Agent Skills skill. The host remains responsible for model execution, available tools, skill discovery and storage, memory, permission enforcement and native automation or learning mechanisms. SEF does not act as a replacement runtime.

| Layer | Responsibility |
| --- | --- |
| Human operator | Defines business intent, resolves material decisions, authorizes consequential changes and approves release. |
| Host agent (e.g. Hermes) | Provides the context, tools, skill lifecycle mechanisms and execution environment. |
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
| [references/skill-standard.md](../references/skill-standard.md) | Format baseline and local SEF engineering requirements. |
| [references/best-practices.md](../references/best-practices.md) | Guidance for design, tools, permissions, testing and evolution. |
| [references/validation-checklist.md](../references/validation-checklist.md) | Applicable quality dimensions, evidence and result definitions. |
| [assets/SKILL.template.md](../assets/SKILL.template.md) | Adaptable starting point, loaded when useful. |
| [tests/acceptance.md](../tests/acceptance.md) | Development-time acceptance scenarios for the framework. |

Resources are loaded on demand; no separate validator installation, registry, mandatory schema or orchestration engine is required. The workflow documents and references remain the authoritative sources for their respective rules.

## Engineering workflows

```mermaid
flowchart TD
    I["Engineering request"] --> R{"Intent"}
    R -->|Create| C["Requirements and co-design"]
    C --> A["Human design approval"]
    A --> G["Generate candidate"]
    R -->|Validate| X["Inspect existing package"]
    R -->|Update| U["Inspect baseline and assess impact"]
    U --> B["Resolve material changes"]
    B --> M["Modify authorized working copy"]
    G --> V["Validate candidate"]
    M --> V
    X --> V
    V --> E["Record scope, findings and evidence"]
    E --> F{"Material issue or readiness gap?"}
    F -->|Yes| D["Report limitations / draft"]
    F -->|No| O["Deliver scoped result"]
    D -.->|Authorized remediation| M
    O --> P["Separate human deployment decision<br/>for candidate packages only"]
```

This diagram summarizes the normal paths. A read-only Validate request ends with findings and recommendations; it never edits source or authorizes deployment. Creation and update can correct observed defects in the authorized working copy and rerun affected checks. Unsafe access, missing required capabilities or unresolved material requirements stop the affected work.

### Create

Start from an idea, specification or example. Clarify material gaps, agree on the design, generate the candidate and validate it against the confirmed task. Design approval precedes generation; an explicitly approved complete design can satisfy this step.

### Validate

Inspect authorized source without executing untrusted code. Assess structure, functionality, instruction quality, robustness and safety. Distinguish an observed defect from missing evidence and an optional improvement. Run only authorized safe tests in an appropriate isolated context. Report PASS, WARNING or FAIL for the assessed scope, not a universal score or release decision.

### Update

Inspect the original, identify affected contracts, preserve unaffected behavior and modify a separate working copy. A clear small update can authorize a scoped edit; material design or permission changes require explicit approval. Revalidate changed behavior and relevant baseline cases. Keep the original available for rollback, noting that rolling back files cannot undo external side effects.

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
