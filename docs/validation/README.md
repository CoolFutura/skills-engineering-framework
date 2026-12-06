# Skill Validator candidate

Build with an authorized trusted Python environment, full Git history including the approved standards revision, and pinned dependencies:

    python -m pip install -r skills/skill-validator/requirements.txt
    python -B scripts/build_validator.py --output /tmp/skill-validator
    SEF_TEST_BUNDLE=/tmp/skill-validator python -B -m unittest discover -s tests -p 'test_validator.py' -v

The built directory is the standalone package; source directory is not a runnable distribution until generated resources are present. See its SKILL.md and references/runtime.md. Build requires no implicit network access; installation of dependencies is separate. Standards and schema snapshots are generated and not checked in as duplicate canonical files.

Review limitations: supported POSIX traversal, literal Markdown links, known trusted schemas, scoped catalog, caller-selected reference executable and independent semantic judgment. No behavioral evaluation executed; proposed cases are not measured results. CI provides actual deterministic evidence when complete. No release, merge or installation authorization implied.

For Phase 03 governance, see [G06 decisions](governance-decisions.md), including the provisional catalog contract and the documented inspection-interface chronology.

## Provisional scoped review catalog

After building the exact candidate, generate an operational catalog outside all supplied packages:

    python -B scripts/build_review_catalog.py \
      --package /tmp/skill-validator \
      --source "Git checkout $(git rev-parse HEAD); scripts/build_validator.py" \
      --scope "Authorized SEF framework review" \
      --pending "Historical standalone Creator V1 package not supplied" \
      --output /tmp/sef-review-catalog

Repeat the package argument for other actual authorized packages. The new directory contains catalog.json (the existing validation-request catalog object). Copy that object into a fresh request and regenerate the review template; changed context invalidates prior semantic review bindings. Default completeness is false. Use --complete only when the caller can substantiate completeness within the explicit relevant scope; it cannot accompany pending items. The utility refuses ambiguous identities, unsupported or unstable inputs and output inside a supplied package. It supports at most 128 packages per operation and a 16 MiB serialized catalog, plus existing per-package inventory and parsing bounds. All packages must be quiescent; no atomic multi-package snapshot is claimed. Sanitize confidential descriptions before sharing. CI self-inspection includes the real partial catalog, not an independent overlap verdict.
