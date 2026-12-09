# Installation and updates

[Back to README](../README.md) · [Hermes-specific guide](integrations/hermes.md)

## Prerequisites

- A host agent that supports local Agent Skills packages and can load referenced files.
- Access to a trusted revision of this repository (Git credentials may be required if access is restricted).
- Authorization to write to the selected skills directory. The agent needs appropriate read access; creating candidate skills and running tests require additional host capabilities and permissions.

SEF has no mandatory separate runtime engine, dependency installation or service. Git and a POSIX-compatible shell are used below only to obtain and copy the package.

## 1. Obtain and review the source

From a suitable working directory:

```sh
git clone https://github.com/CoolFutura/skills-engineering-framework.git
cd skills-engineering-framework
git rev-parse HEAD
```

Review the source and record the selected commit. For reproducible deployments, check out an explicitly reviewed revision rather than automatically deploying every change to the default branch.

## 2. Locate the host's skills directory

Consult the documentation for your host and select the intended profile or workspace. Set `SKILLS_ROOT` to an existing, authorized directory that the host actually scans.

For example, on a default local Hermes installation, after confirming the path:

```sh
export SKILLS_ROOT="$HOME/.hermes/skills"
```

Do not use this default blindly for named profiles, custom homes or containers. See the [Hermes guide](integrations/hermes.md) for those cases.

## 3. Install the complete package

Run this from the reviewed checkout. It deliberately refuses to overwrite an existing destination:

```sh
(
  set -eu
  : "${SKILLS_ROOT:?Set SKILLS_ROOT to your host's skills directory}"
  test -d "$SKILLS_ROOT"
  dest="$SKILLS_ROOT/skills-engineering-framework"
  test ! -e "$dest" && test ! -L "$dest" || {
    echo "Destination already exists; review before updating." >&2
    exit 1
  }
  mkdir "$dest"
  cp SKILL.md LICENSE "$dest/"
  cp -R workflows references assets "$dest/"
)
```

The installed layout should be:

```text
skills-engineering-framework/
├── SKILL.md
├── LICENSE
├── workflows/
├── references/
└── assets/
```

README and CHANGELOG may accompany the package. User docs and development-time tests are not required at runtime. Do not copy the repository's Git metadata, unrelated files or historical archives into the installed package.

If the copy fails, inspect the incomplete destination before retrying. Do not delete or overwrite files automatically.

## 4. Verify discovery and invocation

1. Use the host's supported discovery/refresh procedure, starting a fresh session or restarting the relevant service if required.
2. Check that the selected agent can find the skill named `skills-engineering-framework` and its local resources.
3. Explicitly ask the agent to use the framework for a read-only review of a small authorized sample skill.
4. Confirm that it identifies the Validate workflow, reads the relevant references and produces a scoped report without editing or executing the sample.

A discovery check is not proof of correct engineering behavior. Run relevant acceptance cases in an isolated environment before relying on SEF for important automations.

## 5. Configure governance with the owner

After verifying discovery, invoke SEF Setup using the host's supported mechanism (manual invocation if no installation hook is available). For example:

> Use skills-engineering-framework to run Setup for this installation. Inspect supported review and delivery capabilities; propose my governance preferences and ask for approval before persisting them.

The [Setup and Configure procedure](../references/governance-setup.md) covers separate standing authority for autonomous Create/Update, authorized destinations/reviewers, immediate versus scheduled or on-demand review, and failure recovery. Select only supported or explicitly unverified choices. Persist the confirmed policy in existing owner-controlled host/profile storage outside the installed SEF package, using a verified conditional or serialized owner save tied to the confirmed base. Do not rely on read-back alone for concurrent changes; rebase/reconfirm on conflict or defer if safe persistence is unavailable. Verify read-back, access in relevant contexts and persistence after refresh/restart. Confirm actual review, approval and scheduling/delivery capabilities before enabling affected engineering paths. If setup is incomplete, allow otherwise authorized read-only inspection; publish reports only through separately verified authorized paths and defer affected Create/Update; do not assume a platform or channel. Ordinary tasks need no SEF onboarding.

## Updating SEF

SEF does not automatically update its installation. Fetch and review the proposed revision separately, inspect differences and preserve the current installed package outside scanned skill roots. After explicit approval, stage a complete replacement and switch to it using your host's deployment procedure. Avoid partial in-place updates that mix revisions.

Refresh discovery and repeat the smoke check. Preserve the installation's separate governance policy; on upgrade from fixed routing explicitly confirm and verify preferences before resuming engineering. Verify the approved policy survives the update, that existing pending proposal routes remain valid (or are explicitly migrated), and that rollback is compatible with current safeguards. Keep the previous reviewed package for rollback; a file rollback does not undo external actions.

For a Git-managed external directory, review the new commit before switching the revision or refreshing the staged package. A Git pull alone is not validation, approval or deployment verification.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| SEF not discovered | Correct profile, scanned directory, exact directory and skill name, readable permissions, skill enablement and refresh. |
| Referenced workflows missing | Install the entire package, preserving relative paths; copying only SKILL.md is insufficient. |
| Agent cannot create a candidate | Verify authorized write capabilities; ask for exact named file contents if writing is unavailable. |
| Agent cannot execute tests | Request a scoped review or explicitly labeled simulation; do not treat it as a runtime test. |
| Review policy missing or unsafe | Run Setup/Configure with the authorized owner; verify persisted policy, route and capabilities before enabling affected engineering. |
| Duplicate skill name | Identify the copy selected by the host and resolve the conflict deliberately. |

No universal installer, automatic activation or compatibility guarantee is asserted.
