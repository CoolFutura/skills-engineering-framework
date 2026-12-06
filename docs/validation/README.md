# Skill Validator candidate

Build with an authorized trusted Python environment, full Git history including the approved standards revision, and pinned dependencies:

    python -m pip install -r skills/skill-validator/requirements.txt
    python -B scripts/build_validator.py --output /tmp/skill-validator
    SEF_TEST_BUNDLE=/tmp/skill-validator python -B -m unittest discover -s tests -p 'test_validator.py' -v

The built directory is the standalone package; source directory is not a runnable distribution until generated resources are present. See its SKILL.md and references/runtime.md. Build requires no implicit network access; installation of dependencies is separate. Standards and schema snapshots are generated and not checked in as duplicate canonical files.

Review limitations: supported POSIX traversal, literal Markdown links, known trusted schemas, scoped catalog, caller-selected reference executable and independent semantic judgment. No behavioral evaluation executed; proposed cases are not measured results. CI provides actual deterministic evidence when complete. No release, merge or installation authorization implied.

For Phase 03 governance, see [G06 decisions](governance-decisions.md), including the provisional catalog contract and the documented inspection-interface chronology.
