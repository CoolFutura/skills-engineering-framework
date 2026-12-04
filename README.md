# Skills Engineering Framework

A professional, agent-agnostic framework for designing, creating, validating, evaluating, releasing and maintaining AI agent skills.

A skill is a reusable executable procedure, not an expertise guide. The framework combines collaborative user discovery, procedural purity, explicit contracts, risk-based quality control and maintainability. Generated skills may use the technologies their users need.

## Start here

- [Functional and technical specification](SPECIFICATION.md): architecture and normative direction.
- [Roadmap](docs/ROADMAP.md): implementation phases and completion criteria.
- [Architecture decisions](docs/adr/): nine accepted decision records.
- [Changelog](CHANGELOG.md) and [incident tracker](INCIDENTS.md): framework maintenance.
- [MIT license](LICENSE).

## Architecture

Four independently usable meta-skills are planned: Creator (co-design and generation), Validator (static compliance), Updater (controlled evolution), Evaluator (behavioral evidence). External workflows orchestrate creation and maintenance. Shared versioned standards and schemas support all four. A project catalog derives its state from manifests and evidence; releases require human approval.

## Status

Architecture baseline and phase-02 shared standards candidate merged; phase-03 implementation depends on review and integration of the separate standards-consolidation correction. The earlier standalone Creator V1 was delivered separately and is not yet integrated into this repository. Runtime interoperability, evaluation adapters, release automation and full lifecycle implementation are not yet verified. No install command or production readiness claim is made.

## Contributions

The Product Owner governs major decisions. Use dedicated branches and pull requests; human approval is required before merge. Record architectural decisions in ADRs, update relevant changelog and incident records, and provide applicable evidence. Never commit secrets or raw confidential test data.

MIT licensed. Repository visibility and public release are separate decisions.

## Shared standards

See [Shared Engineering Standards](standards/README.md) for the candidate common rules and deterministic checks.
