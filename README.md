# Skills Engineering Framework (SEF)

A structured engineering framework for the end-to-end development, validation, packaging, and lifecycle management of AI skills.

**Lightweight SEF — v0.3.0 · MIT license**

SEF helps autonomous agents build and evolve their own capabilities while keeping them reliable, understandable, maintainable and under human control.

Originally motivated by the experience of building business automations with [Hermes Agent](https://github.com/NousResearch/hermes-agent), SEF is designed as a portable Agent Skills package rather than a replacement for the host's skill management system.

**Current status:** the v0.3.0 portable core is complete and merged. Operational integration with Hermes is the next milestone; full host compatibility and production readiness are not yet established.

## Why SEF?

An agent that learns from its own experience can turn recurring tasks into reusable skills. This is especially valuable for professional automations, but it raises a practical engineering problem: as the skill library grows, how can the human still understand, verify, maintain and transfer what the agent has built?

Without consistent engineering practices, skills may accumulate unrelated responsibilities, mix procedures with business rules and mutable data, depend on undocumented tools or agent-specific memory, and evolve without adequate checks for regressions.

A skill that works in one agent's context is not necessarily understandable to its operator or usable by another agent.

SEF addresses these problems by introducing a common engineering methodology and explicit human decision points. The goal is to turn skills into durable, reviewable software assets, without sacrificing the benefits of agent autonomy.

## Who is it for?

SEF is particularly useful for people and teams who:

- Build agents that create and maintain recurring business automations.
- Need reliable, documented procedures and clear boundaries for external actions.
- Want to inspect, improve or transfer skills without relying on the original agent's undocumented context.
- Maintain a growing skill library and want to control consequential changes.

For occasional tasks or simple personal assistance, an ordinary prompt or a lightweight skill may be sufficient. SEF is not intended to add ceremony where it brings no value.

## How it works

SEF is a **meta-skill**: one installable Agent Skills package that guides the engineering of other skills. It follows the [Agent Skills specification](https://agentskills.io/specification) and loads relevant procedures and references on demand.

It does not replace the host agent's native discovery, learning, storage, execution or approval mechanisms. Instead, it supplies the engineering methodology to apply when a skill is created, reviewed or changed. The host orchestrates the workflows; target-host integration readiness is a separate verification step.

![SEF v0.3.0 architecture: host agent, skill engineering, continuous governance and active skill library](docs/diagrams/sef-architecture.svg)

The diagram represents the core engineering methodology and selected shared resources; the complete component map is in the architecture documentation. The final link to the active host skill library is a separate, authorized and verified deployment step. Native staging and delivery depend on the host's actual capabilities; autonomous Hermes integration is not runtime-verified.

### Workflows

| Workflow | Input | Process | Output |
| --- | --- | --- | --- |
| [Create](workflows/create.md) | Idea, requirements or reference skill | Qualify the need, clarify requirements, obtain design approval where required by the mode, generate and validate a complete candidate. | Candidate package and scoped validation evidence. |
| [Validate](workflows/validate.md) | Existing package and intended behavior | Read-only structural, functional, quality, robustness and safety review; safe tests when supported. | PASS, WARNING or FAIL within the assessed scope, findings and next steps. |
| [Update](workflows/update.md) | Existing skill and requested change | Inspect baseline, analyze impact, modify an authorized working copy, revalidate and check relevant regressions. | Updated candidate, change summary and regression evidence. |

Create and Update both use Validate. Every new or changed candidate is fully reviewed before eligible deployment submission. A material FAIL or unresolved material readiness gap blocks submission. Standalone Validate is read-only.

### Collaborative and autonomous modes

The operation (Create, Validate or Update) is independent of the initiating actor and foreground/background context. Explicit user requests are collaborative. Autonomous creation and updates require a confirmed owner-approved standing policy; without it, the agent may propose an opportunity only.

| Origin / workflow | Design checkpoint | Review routing |
| --- | --- | --- |
| User-initiated creation | Required unless a complete design was already approved | Owner-configured user-request route |
| Agent-initiated creation (foreground/background) | Escalate unresolved material decisions; standing authority required | Owner-configured agent-initiated route |
| User-initiated update | Required for significant or material changes | Owner-configured user-request route |
| Agent-initiated update (foreground/background) | Escalate unresolved material decisions; standing authority required | Owner-configured agent-initiated route |

Every eligible candidate needs a separate authorized human deployment decision. No response means no deployment. Routing is a review policy, not a guarantee of native delivery or channel-bound authorization.

### Configure your review experience

After installation, run SEF Setup with the authorized owner. SEF identifies the host's available review, notification, scheduling and approval capabilities and asks how the owner wants to govern creations and updates. Choose separate rules for user and agent initiatives, Create and Update, design questions, validation reports and deployment reviews as needed. Confirm authorized reviewers, standing authority for each autonomous operation and an appropriate private destination.

| Example preference | Review experience (if supported by the host) |
| --- | --- |
| Discord, immediate | User requests in the originating discussion; agent initiatives in a private channel of the owner's choice. |
| Telegram, daily | Consolidated daily digest at an explicitly confirmed time and time zone; each exact candidate still needs individual approval. |
| Native application or CLI | On-demand review of complete candidate evidence and native human decision, without external push notifications. |
| Centralized management | All design questions, validation reports and deployment reviews in one verified private destination, including user-initiated work. |

Preferences are stored in the host profile outside the portable package and can be changed through Configure using a verified conditional or serialized owner save. Existing proposals retain their effective assignment unless expressly migrated; current authorization always applies. No channel name, platform or scheduling feature is assumed. The host must verify the selected path; an unavailable capability is a blocker or requires an explicitly approved fallback. Group notifications, never approvals. See [runtime governance](references/governance.md), [Setup and Configure](references/governance-setup.md) and [scheduled review](references/governance-digests.md).

### Active versions and pending candidates

![Controlled skill evolution: an active version remains available while a candidate awaits human review](docs/diagrams/controlled-skill-evolution.svg)

*Only the approved active version is available for ordinary skill execution. A candidate becomes active only after authorized human approval and verified application.*

Pending, rejected, superseded or unverified skills must not be used in ordinary execution. Check the active library and pending proposals for the same name or functional need before engineering and again before staging. Retain one eligible unchanged proposal; follow the shared withdrawal and validation rules before replacing it. When safe discovery, reconciliation or approval evidence is unavailable, defer affected engineering rather than bypassing safeguards. See [the detailed lifecycle guidance](docs/ARCHITECTURE.md#active-versions-and-pending-candidates) and [the governing standard](references/skill-standard.md#active-versions-and-pending-candidates).

The level of rigor is proportional to complexity and potential consequences. A simple reporting skill should not require the same process as an automation that creates invoices or writes to external systems.

See [Architecture and workflow details](docs/ARCHITECTURE.md) for the component map, lifecycle boundaries and a worked example.

## Install

SEF needs a host that supports loading a local `SKILL.md` together with its referenced resources. It has no mandatory additional runtime engine or Python dependency. Generation, file writes and tests depend on the host's available and authorized tools.

1. Obtain and review a trusted checkout of this repository.
2. Locate the supported skills directory for your agent or profile.
3. Install `SKILL.md`, `workflows/`, `references/`, `assets/` and `LICENSE` together under a directory named exactly `skills-engineering-framework`.
4. Refresh discovery using the host's supported procedure and explicitly invoke SEF.
5. Run owner-authorized Setup, confirm and persist review preferences, and verify the chosen host paths before enabling engineering or autonomous staging. For hosts without an installation hook, invoke Setup manually.

Do not overwrite an existing installation without reviewing and approving the change.

- [Installation and updates — step-by-step](docs/INSTALLATION.md)
- [Hermes integration — local, external and Docker-based installations](docs/integrations/hermes.md)
- [Hermes v0.23.6 integration and rollout reference](docs/integrations/hermes-rollout-v0.23.6.md) — source-inspected, target-host verification pending.

## Quick start

After verifying discovery, invoke SEF explicitly through your host's supported mechanism. For Hermes, use the installed skill's slash command (if exposed) or request SEF by its full name.

**Setup / Configure**

> Use skills-engineering-framework to configure how I want to review skill creations, updates and validation reports. Inspect the available host capabilities first, propose a policy, and ask for confirmation before persisting it.

**Create**

> Use skills-engineering-framework to design and create a skill for preparing customer invoices. Start with requirements and do not issue any real invoices.

**Validate**

> Use skills-engineering-framework to review my existing invoicing skill. Identify implicit memory dependencies, structural problems and missing validation evidence. Do not modify the source.

**Update**

> Use skills-engineering-framework to add multi-currency support to my invoicing skill while preserving existing behavior. Work on a separate candidate and do not deploy it.

Expect focused questions about material unknowns, a proportionate design, and a candidate or review that distinguishes actual evidence from assumptions. You retain the release decision.

## Current limitations

- SEF is instruction-driven. Its effectiveness depends on the underlying model, available context and host capabilities.
- Format checks, static review, simulations and actual runtime tests are different types of evidence. A scoped PASS is not a certification of correctness, security or production readiness.
- Portability is a design objective, not a guarantee. Skills may still require particular tools, permissions, data or host-specific behavior.
- The v0.3.0 core defines collaborative and bounded autonomous engineering, candidate staging and configurable human review policies. It does not itself enforce every native write, provide atomic pending-candidate uniqueness, install a notification/scheduling mechanism, or synchronize Git automatically.
- Hermes v0.23.6 integration has been source-inspected, not runtime-certified. Configured review and delivery (including any chosen scheduled digest), passive target inspection, exact pending-payload review, active-version isolation, queue reconciliation and concurrent staging need target-host verification. Keep affected autonomous staging disabled when safeguards cannot be verified.
- The framework does not schedule or execute business automations, replace the host's memory system, or guarantee regression freedom.

Verify behavior on the intended host before making a readiness claim.

## Roadmap and design philosophy

The v0.3.0 core is deliberately small. The objective is not to accumulate infrastructure but to improve outcomes based on observed usage.

The next priority is completing and verifying Hermes integration, including automatic Background Review, exact candidate approval, persistent governance preferences and the owner's selected review and notification mechanisms. Further development will be guided by real usage.

Beyond that, the main improvement areas are:

- More objective and reproducible validation and regression checks.
- Cross-skill coherence, modularity and dependency analysis.
- Improved portability and migration across agents and profiles.
- Continuous improvement informed by actual execution feedback.
- Reviewable versioning, change traceability and rollback.
- Lower token consumption, execution time and human supervision overhead.

Our guiding principles are human readability and control, proportionate engineering, portability by design, evidence-based validation, native-first integration and progressive complexity.

See the [roadmap and design principles](docs/ROADMAP.md) for priorities, evaluation criteria and the distinction between current functionality and future goals.

## Repository layout

| Component | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Entry point, routing and working rules. |
| [workflows/](workflows/) | Create, Validate and Update procedures. |
| [references/](references/) | Skill standard, best practices, validation checklist, runtime governance and on-demand Setup/digest guidance. |
| [assets/](assets/) | Adaptable SKILL.md template. |
| [tests/acceptance.md](tests/acceptance.md) | Development-time acceptance scenarios; not runtime requirements. |
| [docs/](docs/) | User documentation and integration guidance. |

The runtime package remains one skill, not three separate installed skills or an external orchestrator.

## Contributing

Feedback from real workflows is particularly valuable. Describe the use case, host and model, expected behavior, observed result and a minimal sanitized reproduction. Identify whether evidence comes from static review, simulation or actual isolated execution.

Use dedicated branches and pull requests with human approval before merge. Keep changes proportionate, review relevant [acceptance scenarios](tests/acceptance.md), and do not commit credentials, private records or sensitive raw evaluation data.

See [CHANGELOG.md](CHANGELOG.md) for version history.

## License

[MIT](LICENSE).
