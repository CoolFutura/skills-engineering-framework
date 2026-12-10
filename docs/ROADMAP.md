# Roadmap and design philosophy

[Back to README](../README.md)

## Vision

SEF aims to make the capabilities developed by autonomous agents reliable, understandable, maintainable, portable where practical, and governed by humans.

The framework should improve the quality of a growing skill ecosystem without rebuilding the host's existing skill-management machinery. The objective is not to maximize process, infrastructure or autonomy for its own sake.

## Design principles

| Principle | Implication |
| --- | --- |
| Human-centric engineering | Skills should be understandable and maintainable by humans, not just interpretable by the model that created them. |
| Human governance | Preserve explicit authority for consequential decisions, permission changes and release. |
| Proportionate engineering | Match the depth of design and validation to actual complexity, impact and uncertainty. |
| Portability by design | Make required business rules, resources, dependencies and environment assumptions explicit; minimize undocumented reliance on profile memory. |
| Evidence over assumptions | Distinguish observed behavior, static checks, simulation, actual execution and untested claims. |
| Native-first integration | Reuse host lifecycle, storage, execution and approval mechanisms rather than reimplementing them. |
| Progressive complexity | Introduce new components only when recurring observed problems justify them. |
| Efficiency | Control token costs, latency and unnecessary human intervention without hiding material uncertainty. |

## Current baseline — v0.3.0 governance core candidate

One meta-skill, three workflows (Create, Validate, Update), shared engineering references and a template. The core covers collaborative and bounded autonomous engineering, mode-aware design approval, complete physical or logical candidate validation, owner-configured review routing and notification cadence, one pending candidate per skill or equivalent functional need, and active-version-only execution as procedural requirements. No mandatory registry, scoring system, formal risk tiers, separate orchestrator or Python engine. Host enforcement and readiness are separate verification steps.

The earlier infrastructure-first approach was deliberately replaced with this lightweight baseline. Historical specifications and the unreleased validator candidate remain on [archive/pre-lightweight-main](https://github.com/CoolFutura/skills-engineering-framework/tree/archive/pre-lightweight-main) and [archive/pre-lightweight-validator](https://github.com/CoolFutura/skills-engineering-framework/tree/archive/pre-lightweight-validator). They are not additional requirements for the current MVP.

## Next priority — Complete and verify Hermes lifecycle integration

The v0.3.0 core defines the intended behavior, including the installation governance interview and profile-specific preferences. The next priority is target-host verification and the smallest necessary host-specific integration while preserving native skill management.

- Support user-initiated creation, autonomous creation, conversational updates and background updates.
- Verify protected owner policy persistence (including concurrent changes), effective proposal assignments and current authorization in foreground/background. Support configured decision/review routes, immediate notifications, scheduled digests with occurrence/receipt reconciliation or on-demand review only when actual host capabilities allow. Load the short governance contract for engineering; administrative and scheduled-delivery references only as applicable.
- Reuse native approval and notification mechanisms where available; avoid a redundant runtime or notification infrastructure.
- Preserve the distinction between engineering a candidate and authorizing its release.
- Verify that denied, incomplete or failed proposals cannot be treated as approved within the intended integration path.

Host notification/scheduling, policy persistence integration and report association are not implemented as runtime services by the core. Verify passive target inspection, complete pending discovery and reconciliation, exact payload/baseline equivalence, active-version isolation and concurrent staging/approval before enabling affected autonomous staging. Use the [version-specific rollout reference](integrations/hermes-rollout-v0.23.6.md) and acceptance scenarios T01–T24; source inspection is not runtime evidence. Keep the personal-Hermes-only authorized rollout scope; other deployments require separate authorization. These are integration targets, not a claim of native enforcement or verified runtime behavior.

## Further improvement areas

The following are proposed directions beyond the next integration milestone, not committed releases or dates.

| Area | Desired outcome | Evidence to evaluate progress |
| --- | --- | --- |
| Validation reliability | More objective, reproducible assessments and stronger behavioral/non-regression checks. | Repeatable fixtures, comparable runs, known-defect detection and clearly scoped results. |
| Cross-skill engineering | Better cohesion, fewer conflicts and redundant responsibilities, explicit dependencies. | Documented conflicts and dependency gaps identified and resolved without unnecessary fragmentation. |
| Portability and migration | Reduced implicit reliance on the original profile, memory and runtime. | Controlled transfer to another profile with documented prerequisites and comparable acceptance outcomes. |
| Continuous improvement | Derive useful changes from execution feedback, incidents and corrections. | Traceable proposals linked to actual observations, verified improvements and reviewed regression results. |
| Lifecycle management | Reviewable versioning, change history, Git workflows and practical rollback. | Reproducible candidate revisions, reviewed diffs and recoverable previous packages. |
| Engineering efficiency | Reduce token usage, latency and supervision burden while preserving quality. | Comparable task-level measurements, material question counts and quality checks before/after changes. |

These are evaluation criteria, not established metrics or measured results.

## How we decide what to build

Start with real automations and record concrete failures, recurring friction and evidence gaps. Identify the smallest intervention that addresses the observed problem. Test it against representative cases and measure its effect on quality and operational overhead. Keep what helps, simplify or remove what does not.

Prefer host features or focused deterministic checks when they solve a demonstrated problem. Avoid introducing a registry, scoring model, orchestration service or mandatory documentation layer merely because it might become useful.

The long-term direction is to move from engineering individual skills toward engineering coherent skill ecosystems, with controlled continuous improvement. The pace and complexity of that evolution should be justified by real usage.

See [CHANGELOG.md](../CHANGELOG.md) for implemented changes and the README for current limitations.
