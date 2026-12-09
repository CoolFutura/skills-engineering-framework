# Using SEF with Hermes Agent

[Back to README](../../README.md) · [Generic installation](../INSTALLATION.md) · [Roadmap](../ROADMAP.md)

Hermes is SEF's primary motivating use case. SEF is a regular Agent Skills package, not a Hermes plugin, patched runtime or replacement for its native skill management tools.

Hermes provides discovery, skill loading, agent-managed creation and updates, memory and its own approval mechanisms. SEF supplies the engineering process when invoked. The current candidate does not intercept every native write or automatically apply itself to background self-improvement.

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

SEF design approval, SEF validation and Hermes write approval are separate controls. Enabling Hermes' native gate does not ensure that an agent used SEF to engineer the proposed change.

## Current integration vs. target integration

| Scenario | Current SEF candidate | Target integration direction |
| --- | --- | --- |
| User requests a new skill | Explicitly invoke Create. | Route the request through SEF with appropriate in-conversation design approval. |
| Agent learns a new skill autonomously | No guaranteed interception. | Reuse the native creation route and submit an engineered candidate for review. |
| Skill evolves during a conversation | Explicitly invoke Update. | Route material changes through SEF, review in the originating conversation when appropriate. |
| Background self-improvement proposes an update | No guaranteed interception. | Apply SEF to background proposals and notify an authorized reviewer through a configured management channel. |

These target behaviors are not implemented or guaranteed by v0.1.0. The integration should reuse Hermes' existing routes and review mechanisms rather than duplicate them.

For migration, copy only reviewed packages and explicitly documented resources. Identify required business knowledge, tools, data and permissions that live outside the skill, and validate on the receiving profile. Copying skills alone does not migrate all agent memory or external state.

## Upstream references

- [Hermes skills system](https://hermesagent.com/docs/user-guide/features/skills) — discovery, external directories and native write approval.
- [Hermes configuration](https://hermesagent.com/docs/user-guide/configuration) — profile settings and configuration.
- [Hermes profiles / agents](https://hermesagent.com/docs/user-guide/profiles) — separate agent homes.
- [Hermes Docker setup](https://hermesagent.com/docs/user-guide/docker) — deployment considerations.
