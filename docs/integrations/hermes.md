# Using SEF with Hermes Agent

[Back to README](../../README.md) · [Generic installation](../INSTALLATION.md) · [Roadmap](../ROADMAP.md)

Hermes is SEF's primary motivating use case. SEF is a regular Agent Skills package, not a Hermes plugin, patched runtime or replacement for its native skill management tools.

Hermes provides discovery, skill loading, agent-managed creation and updates, memory and its own approval mechanisms. The v0.3.0 core defines the engineering process for collaborative and bounded autonomous workflows. It does not by itself intercept every native write or guarantee automatic Background Review invocation. The [v0.23.6 source-inspected rollout reference](hermes-rollout-v0.23.6.md) preserves the detailed target-host requirements; autonomous staging must remain disabled where the required safeguards cannot be verified.

The steps below are based on the upstream documentation, not a runtime compatibility certification. Check the behavior and commands against the Hermes version and profile actually installed.

## Option A — Local installation

For a default local Hermes installation, the skills root is normally `~/.hermes/skills/`. Named agents/profiles and custom deployments use their own Hermes home. Determine the actual active home and use its skills directory, not necessarily the shell's default home.

Follow the [generic installation steps](../INSTALLATION.md), using the confirmed root. For a default local installation:

```sh
export SKILLS_ROOT="$HOME/.hermes/skills"
```

Run the copy procedure from a reviewed checkout. Start a fresh session or follow the installed version's refresh procedure, then verify discovery.

## Option B — External, Git-managed skills directory

For a centrally managed or read-only framework, prepare an external directory containing the complete installed package:

```text
/opt/sef-skills/
└── skills-engineering-framework/
    ├── SKILL.md
    ├── LICENSE
    ├── workflows/
    ├── references/
    └── assets/
```

Add the parent directory to the active Hermes profile's `config.yaml`:

```yaml
skills:
  external_dirs:
    - /opt/sef-skills
```

Merge the entry into the existing `skills` settings and preserve other configured directories. Use a directory that Hermes can read. A writable external directory is not automatically protected against edits; use filesystem permissions or a read-only mount if the framework should remain operator-managed.

Keep candidate work in an authorized working area outside active scanned skill roots until release is approved. Avoid loading duplicate SEF installations from local and external roots.

## Option C — Docker deployments

The external-directory approach also works for deployments where Hermes runs inside a container. Prepare the package on the host, in a directory such as `./sef-skills`, then make it available to the Hermes service.

Illustrative Docker Compose service fragment (adapt to your existing service and mount layout):

```yaml
services:
  hermes:
    volumes:
      - ./sef-skills:/opt/sef-skills:ro
```

Keep your existing volumes and configuration. Configure `skills.external_dirs` as in Option B using the **container-visible** path. Edit the configuration for the intended profile on its persistent data volume, not an ephemeral container filesystem. Ensure the container's runtime user can read the mounted package. Apply the Compose/configuration changes using your deployment procedure, then verify discovery from the intended agent.

Do not mount the entire repositories directory or expose credentials merely to install SEF.

## Invoke SEF

Hermes exposes installed skills as slash commands in supported interfaces. After confirming the exact command is available, try a read-only smoke check:

```text
/skills-engineering-framework Review a small authorized sample skill for structure and maintainability. Do not modify it or execute candidate code.
```

Alternatively, explicitly ask Hermes to use the installed `skills-engineering-framework` skill and its Validate workflow. Confirm that the actual skill and references were loaded; a conversational answer alone does not demonstrate discovery.

After discovery, run owner-authorized Setup per the [Setup and Configure reference](../../references/governance-setup.md). Inspect the installed version's available private messaging destinations, native review, profile persistence, scheduling and approval paths; verify foreground/background visibility. Persist confirmed preferences outside SEF through a verified conditional or serialized owner save; do not assume Discord, Telegram or a named channel. If protected persistence is unavailable, defer affected administration and engineering rather than overwriting stale state. If the owner selects a digest, verify actual native scheduling, current per-proposal assignment/due occurrence, exact report availability, receipt coverage and a safe urgent-warning path using the [scheduled-review rules](../../references/governance-digests.md); for on-demand review verify full report access, not only a pending list. No host configuration key or scheduler integration is supplied by the portable package. A capability gap requires explicit alternative approval or deferral. Preserve local settings when syncing SEF.

Once verified, use the [Quick start examples](../../README.md#quick-start) for Create and Update. Grant only the capabilities needed to produce a candidate, and approve deployment separately.

## Native approval controls

Hermes versions supporting `skills.write_approval` can stage native agent-managed skill writes for review. In the active profile's configuration, merge:

```yaml
skills:
  write_approval: true
```

Consult the installed version's documentation and verify the gate before relying on it. Where available, Hermes exposes review commands such as:

```text
/skills pending
/skills diff <id>
/skills approve <id>
/skills reject <id>
```

Review each change and its evidence before approval. Inspect the complete diff through an appropriate surface if messaging output is truncated. The native gate applies to the relevant skill-management operations, not to arbitrary shell/filesystem writes; permissions and deployment isolation remain necessary.

SEF design approval, SEF validation and Hermes write approval are separate controls. Enabling Hermes' native gate does not ensure that an agent used SEF to engineer the proposed change. Do not rely on a truncated or incomplete native diff: verify the exact durable operations, complete candidate and fresh live baseline, and verify application before using the new active version. See the [version-specific native submission guidance](hermes-rollout-v0.23.6.md#native-submission-and-review).

## Core methodology vs. verified host integration

| Scenario | v0.3.0 core methodology | Host integration requirement |
| --- | --- | --- |
| User requests a new skill | Collaborative Create; design approval required unless already approved. | Load SEF and resolve the owner-configured route for user requests. |
| Agent learns a new skill autonomously | Autonomous Create under confirmed standing authority; otherwise propose only. | Verify native creation route, safe complete staging and owner-configured review/delivery. |
| Skill evolves during a conversation | Collaborative or autonomous Update according to origin; preserve the active baseline. | Resolve policy by origin, operation and interaction type; verify pending reconciliation and review. |
| Background self-improvement proposes an update | Autonomous Update under standing authority; defer if capabilities or evidence are missing. | Verify actual automatic Background Review, passive inspection, exact staging and configured authorized review delivery or availability. |

The core methodology and configurable governance are present in v0.3.0; the host-specific policy persistence and delivery/scheduling mechanisms, complete pending discovery/reconciliation, active-version isolation and actual runtime checks remain unverified. Keep pending candidates out of operational execution, and do not stage duplicates or replace proposals outside the shared withdrawal and validation rules. The integration should reuse Hermes' existing routes and review mechanisms rather than duplicate them. Follow the [rollout reference](hermes-rollout-v0.23.6.md), including its personal-Hermes-only authorization and acceptance cases, before enabling autonomous staging. These instructions do not authorize changes to other instances.

For migration, copy only reviewed packages and explicitly documented resources. Identify required business knowledge, tools, data and permissions that live outside the skill, and validate on the receiving profile. Copying skills alone does not migrate all agent memory or external state.

## Upstream references

- [Hermes skills system](https://hermesagent.com/docs/user-guide/features/skills) — discovery, external directories and native write approval.
- [Hermes configuration](https://hermesagent.com/docs/user-guide/configuration) — profile settings and configuration.
- [Hermes profiles / agents](https://hermesagent.com/docs/user-guide/profiles) — separate agent homes.
- [Hermes Docker setup](https://hermesagent.com/docs/user-guide/docker) — deployment considerations.
