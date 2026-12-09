# Skills Engineering Framework

A structured engineering framework for the end-to-end development, validation, packaging, and lifecycle management of AI skills.

**Lightweight SEF — v0.2.0 core candidate.** One Agent Skills package, three workflows, no mandatory new runtime dependencies. Supports collaborative skill engineering and bounded autonomous learning, with complete candidate validation and a separate human deployment decision. Host integration readiness is a separate verification step.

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

The initiating actor determines the mode and review destination, independently of operation and execution context. For explicit creation, approve the design first; a complete already approved design suffices. For a clear minor user update, no extra design ceremony is needed. Under an owner-approved standing policy, an agent can design and validate a bounded candidate from evidence in a foreground discussion or background review, escalating only material unresolved decisions. Without standing authority, propose opportunities only. Standalone Validate is read-only. Ordinary skill execution does not invoke SEF engineering.

For every new or changed candidate, keep active files unchanged, review the complete resulting package (physical or logical), then present one exact deployment proposal. User-initiated work stays in the originating discussion; agent-initiated work goes to the configured private skills-management destination. The authorized human can approve, reject, request changes or defer; no response does not authorize installation. A material FAIL or readiness gap blocks deployment submission. On hosts without suitable verified native staging, provide a safe non-active working copy or exact patch/file contents; only an authorized human installs. The shared [candidate delivery rules](references/skill-standard.md#candidate-delivery-and-human-approval) govern evidence, proposal identity, stale updates and post-approval verification.

### Active versions and pending proposals (owner-approved extension)

Two lifecycle requirements were approved after the independent counter-review of the core candidate. They extend the v0.2.0 scope without changing D1 routing, D2 minimal integration or the one-meta-skill architecture. Follow [Active Version Only and One Pending Candidate](references/skill-standard.md#active-versions-and-pending-candidates). An unapproved new invoice-generator remains unavailable for normal skill execution; an update leaves the approved deployed version usable. Ordinary work may continue independently of the draft. Even if the draft is still in context, do not operationally use it. After authorized approval and verified application, refresh the active skill rather than use old cached instructions.

Before creating/updating, inspect both active skills and pending candidates by name and functional scope. Repeated invoice tasks without material new learning retain the same pending ID, with no second approval request. For an optional improvement to a still-current eligible proposal, prepare and validate the revision first; retain the old proposal if the revision fails and the old one remains eligible. If the authorized reviewer requests changes to the proposal or it becomes stale, unsafe or otherwise blocked, verify authorized withdrawal first, then prepare and validate the replacement; warn the reviewer to withhold approval and defer if withdrawal cannot be verified. Resume on positive evidence of prior withdrawal of the exact proposal, not mere absence from the queue. In both branches preserve the original operation, authority and destination, check fresh active/pending state and submit a new ID only for a validated replacement after verified withdrawal. Do not create a new skill under an alias for the same need. If the pending state is inaccessible, incomplete or conflicting, defer the affected engineering rather than bypass it. A native queue check is not an atomic uniqueness guarantee. Preserve the original review destination and test concurrency and failure cases before enabling autonomous staging.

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

## Hermes integration — reference v0.23.6 (not runtime-verified)

This is deployment guidance outside the portable runtime. The approved target is personal Hermes only; no Cassia or Recipes changes. Reference host: [Hermes v0.23.6](https://github.com/NousResearch/hermes-agent/tree/v0.23.6). Confirm the actual installed version, profile, source/installation permissions and supported tools before configuring. These instructions describe the required behavior, not an installed notification plugin or a hard filesystem sandbox.

| Origin / workflow | Design checkpoint | Deployment review |
| --- | --- | --- |
| Explicit user creation | Required unless a complete design was already approved | Original discussion |
| Autonomous creation (foreground/background) | Only for material unresolved decisions; standing authority required | Configured private skills-management destination |
| Explicit user update | Required only for significant/material changes | Original discussion |
| Autonomous update (foreground/background) | Only for material unresolved decisions; standing authority required | Configured private skills-management destination |

The host orchestrates all four workflows. Background Review is a native context, not another SEF workflow. For background updates, distinguish loading trusted SEF from passive inspection of the target and its complete package. Logical validation is suitable for a restricted fork, not a substitute for relevant real evidence. The target must be read as original files, not activated. If background review cannot load SEF, safely stage the complete candidate or deliver review evidence, defer; never grant generic terminal or filesystem writing to make it work.

### Profile setup (owner-authorized, after upgrade)

Merge these keys into the existing configuration without overwriting unrelated settings:

```yaml
auxiliary:
  background_review:
    enabled: true
skills:
  write_approval: true
curator:
  enabled: true
  consolidate: false
  prune_builtins: false
```

Preserve deterministic archival, disable LLM consolidation. Use the existing owner-controlled Git synchronization procedure and restrictive permissions. After the authorized upgrade, verify the native lock for SEF itself. For the previously reported personal container only, after confirming container/user/binary:

```sh
sudo docker exec -u 10000:10000 hermes /opt/hermes/bin/hermes curator lock skills-engineering-framework
sudo docker exec -u 10000:10000 hermes /opt/hermes/bin/hermes curator status
```

Native lock protects inspected agent surfaces, not arbitrary privileged writes; owner Git updates remain possible. Adapt the following global policy into the existing SOUL.md, without replacing identity or granting standing authority unless the owner confirms it:

> SEF (skills-engineering-framework) is the mandatory standard for all skill creation, review and modification, including self-improvement and Background Review. Load SEF and the relevant workflow and references before engineering. Use collaborative mode for explicit user requests and autonomous mode for established, bounded learning only under the owner's confirmed standing authorization. Resolve material decisions with the human; never invent authority. Validate the complete candidate before approval-gated native submission. Do not directly alter active skill files or bypass approval. Present user-initiated proposals in their originating discussion and agent-initiated proposals through the configured skills-management destination. If capabilities or evidence are missing, defer or report a blocked draft. Do not modify SEF, self-approve, or invoke SEF during ordinary skill execution. During ordinary work, use only the currently deployed, human-authorized skill version, never pending/rejected/superseded or unverified instructions or resources even if in context. If no approved skill is available, work independently within authorized capabilities or explain the limitation. Refresh the actual active contents after verified approval/application; do not use stale cached versions. Before Create/Update, check the active library and existing pending proposals for the same name or functional need; retain an unchanged proposal and ID only while eligible, revise only with material justification or explicit authorization, and follow SEF's withdrawal timing: optional improvement to an eligible proposal may be validated first; a request by the authorized reviewer to revise that proposal, drift or another blocking condition requires verified withdrawal before preparing/revalidating a replacement. If withdrawal cannot be verified, warn the authorized reviewer to withhold approval and defer affected engineering. Never stage a replacement without validation and verified withdrawal; resume on positive proof of prior withdrawal of that exact proposal, with fresh state and authority checks. If safe discovery or reconciliation is unavailable, defer affected engineering and do not create a duplicate.

Prefer on-demand loading for token efficiency. Confirm actual automatic Background Review sees this policy and loads the entry point, workflow and resources even when its native prompt encourages edits. Test different-model routing separately if used; do not assume cached same-model prompt inheritance. If testing requires preload, add SEF to existing skills.auto_load entries, preserving them. Preloading is not enforcement. Use /refine as a manual smoke test, not proof of automatic review. If compliance fails, diagnose and defer/disable the autonomous skill-writing path while preserving unrelated memory behavior where supported; no preemptive core fork.

### Native submission and review

Use the installed skill_manage contract, not invented tools. One complete validated candidate is one operations batch (maximum 20; delete must be sole operation). Create and support-file writes are supported; support writes are restricted to references/, templates/, scripts/ and assets/. Do not split dependent operations, omit required unsupported files or use skills.create_dir as staging (it is an active discovery path). Defer or use the authorized portable draft fallback if a candidate cannot be represented. For an update, freshly inspect the complete target inventory and contents via an authorized passive reader; record the actual content identity and reconstruct/review the full result first. A skill version alone is not a baseline. In the inspected Hermes v0.23.6 source ([skills_tool.py](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/tools/skills_tool.py#L634-L716)), skill_view of a target may preprocess content or ensure declared dependencies; do not assume the tool is a passive reader. Verify a read-only file path (the [background review code](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/agent/background_review.py#L1224-L1238) has a file-read path) that returns original contents and is recognized by the native fresh-read guard. Test with inert synthetic fixtures and observe no dependency installation, active rendering or file write. If passive inspection or native recognition is not available, defer affected staging rather than activating the target or bypassing the guard.

Check the active approval gate before enabling autonomous staging. Verify staged status, actual pending ID, durable record and unchanged active files. The tagged source can return a pending record despite persistence failure and fail open on approval module import failure; treat either as an integration blocker, not permission to write directly. Native queue is profile-scoped, not a universal file-write guard. In the inspected v0.23.6 [pending store](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/approval/write_approval.py#L77-L108), stage_write allocates a fresh ID for every submission without checking matching pending candidates; list_pending can skip unreadable records. The native create handler's active-name check on application is not pending deduplication. Use the existing native queue as the source of truth; verify a narrow authorized passive way to obtain a complete relevant inventory and exact candidate scope (including batch operations) in foreground and Background Review. Do not assume a user-facing command is an agent-callable tool or an unreadable/skipped queue record means no conflict. Reuse verified native access and withdrawal where sufficient; a minimal scoped integration may be needed after inspection. Do not give the fork broad filesystem or terminal access for this purpose, or modify native queue files directly. Check immediately before and after submission and before approval; test repeated requests, aliases, revision/withdrawal and concurrent submissions/approval races. There is no verified atomic check-and-stage uniqueness constraint. If safe serialization or reconciliation is not available, keep affected autonomous staging disabled; do not silently leave multiple approvable proposals. The authorized human uses native commands:

```text
/skills pending
/skills diff <id>
/skills approve <id>
/skills reject <id>
```

Use the full native diff through authorized CLI/dashboard or inspect the authorized pending JSON. Messaging truncation is not the only limitation: the inspected v0.23.6 [patch application](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/tools/skill_manager_tool.py#L733-L740) accepts a full content rewrite, whereas the [pending preview renderer](https://github.com/NousResearch/hermes-agent/blob/a6d60eda2aa6d0bf59189a79647ca8e35600a141/approval/write_approval.py#L328-L347) handles patch string replacement and may not faithfully display the full rewrite. Another interface using the same renderer is not proof of completeness. Persisted records live under $HERMES_HOME/pending/skills/<id>.json (verify actual profile path; reported personal container /opt/data/pending/skills/). Before approval, check the exact durable operations and complete resulting package against the reviewed candidate and freshly compare the full live baseline with the reviewed baseline, including unchanged dependencies. Reconstruct the expected result from the authorized payload without applying it if the preview is not faithful; if equivalence is unverifiable, defer approval. For an authorized review decision requesting changes, or a stale, unsafe or otherwise blocked proposal, verify withdrawal/rejection before preparing, reconstructing or revalidating the replacement; warn the authorized reviewer and defer if withdrawal is not verifiable. For an optional improvement to an eligible proposal, validate the revision first and withdraw only before replacement staging. Verify positive proof of any earlier withdrawal (ID and payload), recheck live and pending state, and never infer withdrawal from an absent ID. Test targeted patches and full rewrites separately. This is a procedural check, not an existing whole-package baseline lock. After approval check resulting files and any application/rollback errors. Verify how the actual gateway/session discovers and reloads active skill instructions (including an existing conversation with cached old/draft contents); pending candidates must never enter ordinary skill execution, and failed/partial application must not be reported or used as a new active version. Use the global policy and host-supported refresh/fresh-session mechanism as appropriate; no context isolation or cache invalidation guarantee is asserted from configuration alone. Test batch failure/rollback in an authorized isolated fixture. Do not routinely bulk-approve or self-approve.

### Messaging and notification gap (D1 routing / D2 minimal)

Configure an exact platform/server/channel or chat ID for a private skills-management destination, plus owner-authorized reviewer IDs/roles; never store personal IDs or secrets in portable files. User-initiated design questions and deployment proposals stay in the originating discussion; foreground and background agent-initiated proposals and unresolved material decisions go to management, including later revisions/clarifications. If the original user discussion is unavailable, defer or obtain an authorized safe destination. Reviewers need sufficient sanitized evidence without reopening the source conversation. Authorized recovery through native commands remains permitted; routing is not a strict per-channel approval gate. Restrict pending diff and approval access at the gateway.

**Integration incomplete:** tagged source inspection established that the general Discord home channel is not skill-only routing, native background notifications can suppress staged writes (the required proposal_staged marker is absent in the inspected write gate), and the native pending record does not hold a full SEF report, initiating intent or delivery marker. Do not repurpose the global home channel or assume automatic delivery. Verify existing native messaging/plugin capabilities on the upgraded instance first. background_review.extra_tools (under auxiliary) only whitelists existing parent tools, not a new tool. If insufficient, choose the smallest verified host-specific notification tool/plugin/hook outside SEF core. It must use actual origin/context, safe destination/reviewer scope, exact pending ID and concise review evidence; report confirmed delivery or failure and associate evidence with the pending ID using existing host storage/transport where suitable. No second queue, custom approval UI, broad background permissions, generic orchestration service or core fork.

On delivery/report failure, leave the proposal unapplied, record failure safely, block deployment and reject/withdraw if an authorized safe mechanism exists; use native pending review for authorized recovery. Never fall back to publishing autonomous content in the originating discussion without permission. Manual pending inspection is recovery, not fulfillment of the notification requirement. The delivery mechanism and report association are not selected or implemented by this core candidate; verify target capabilities before choosing them.

### Integration acceptance and rollout

1. Review the core PR; merge only by owner approval. Synchronize exact merged revision to personal Hermes and verify configuration, gate, lock and queue in an authorized synthetic test scope.
2. Confirm active profile, version, standing authorization, platform/destination, reviewer scope, original-context delivery, verified passive target inspection/fresh-read recognition, complete authorized pending discovery/reconciliation, active-version refresh/isolation, and verified notification integration. Test both foreground origins and actual automatic Background Review, including failures.
3. Execute [acceptance cases](tests/acceptance.md) T01–T17 with exact version, candidate/ID, before/after state and real evidence. Include actual pending/active isolation (same conversation and new session), repeated autonomous learning, alias overlap, approved revisions, missing queue access and concurrent foreground/background staging. Do not claim messaging readiness until dedicated routing, passive inspection, exact proposal review, active-version isolation and pending reconciliation work; no unreviewed deployment. Do not change other instances.

Reference source: [Background Review](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/agent/background_review.py), [skill manager](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/tools/skill_manager_tool.py), [batch](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/tools/skill_manager_batch.py), [pending store](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/approval/write_approval.py), [approval commands](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/hermes_cli/write_approval_commands.py), [gateway](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/gateway/run_turn_runner.py), [Curator](https://github.com/NousResearch/hermes-agent/blob/v0.23.6/agent/curator.py). Source-inspected behavior is not a VPS runtime test.
