# Skills Engineering Framework

A structured engineering framework for the end-to-end development, validation, packaging, and lifecycle management of AI skills.

**Lightweight MVP — v0.1.0 candidate.** One Agent Skills package, three workflows, no mandatory runtime dependencies beyond the host agent's ability to read and deliver files. Use it to co-design and create a skill, review an existing skill, or update one without losing its intended behavior.

## Install

1. Locate your agent's supported Agent Skills directory using its documentation. The host must support loading a SKILL.md and its local resources; file writes and tool execution depend on its actual capabilities and authorization.
2. Copy the following from this repository into a directory named exactly `skills-engineering-framework` under that location: `SKILL.md`, `workflows/`, `references/`, `assets/`, and `LICENSE`. README and CHANGELOG may accompany the package; tests are development material and are not needed at runtime.
3. Do not overwrite an existing installation silently. Review the source and changes, authorize the installation/update, and follow the host's discovery/reload procedure.
4. Verify discovery and explicitly invoke the skill. No universal installation command, automatic activation, or host-specific compatibility is asserted.

For example, from a checked-out repository, after setting `SKILLS_ROOT` to an existing authorized host skill directory, a POSIX shell user can copy a fresh package:

```sh
(
  set -eu
  : "${SKILLS_ROOT:?Set SKILLS_ROOT to your host's skills directory}"
  test -d "$SKILLS_ROOT"
  dest="$SKILLS_ROOT/skills-engineering-framework"
  test ! -e "$dest" && test ! -L "$dest" || { echo "Destination already exists; review before updating." >&2; exit 1; }
  mkdir "$dest"
  cp SKILL.md LICENSE "$dest/"
  cp -R workflows references assets "$dest/"
)
```

If a copy fails, inspect the incomplete destination before retrying. Do not delete or overwrite files automatically.

## Use

- Create: "Use SEF to design and create a skill that prepares a weekly operations report."
- Validate: "Use SEF to review this skill directory against its intended requirements."
- Update: "Use SEF to add an optional CSV output to this skill without breaking its existing behavior."

The agent asks only for material missing decisions, proposes a proportionate design, and returns a candidate package or review. A scoped review is not an installation, release decision, or guarantee of behavior.

## Layout

- [SKILL.md](SKILL.md): entry point and routing.
- [Create](workflows/create.md), [Validate](workflows/validate.md), [Update](workflows/update.md): on-demand procedures.
- [Skill standard](references/skill-standard.md), [Best practices](references/best-practices.md), [Validation checklist](references/validation-checklist.md): shared guidance.
- [Template](assets/SKILL.template.md): adaptable starting point.
- [Acceptance scenarios](tests/acceptance.md): development-time checks and evidence.
- [Changelog](CHANGELOG.md) and [MIT license](LICENSE).

## Scope and governance

The v0.1.0 design deliberately replaces the earlier infrastructure-first roadmap. The user approved this simplification on 2026-12-06. It does not import the old schemas, scoring system, registry, separate orchestrator, formal risk tiers or mandatory Python engine. Historical work remains on [archive/pre-lightweight-main](https://github.com/CoolFutura/skills-engineering-framework/tree/archive/pre-lightweight-main) and [archive/pre-lightweight-validator](https://github.com/CoolFutura/skills-engineering-framework/tree/archive/pre-lightweight-validator) (the archived PR #4 candidate, not an accepted release). Those archived rules are historical, not additional MVP requirements.

Use Git branches and pull requests with human approval before merge. Do not commit credentials, private records, or sensitive raw evaluation data. Add abstractions or automation only when real use demonstrates a need. Test on the intended host before making a host-specific readiness claim.
