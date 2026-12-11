# Hermes v0.23.6 — candidate description and native root writes

Load only for engineering targeting Hermes v0.23.6, not ordinary skill execution. Confirm the installed version, actual target and effective `skills.index_desc_limit` (native default 60); this SEF policy retains 60, including the experiment and unchanged legacy descriptions. Never raise the profile limit to pass a candidate. Other hosts/versions use their verified limits.

## Exact description check

Draft a short trigger-first description; retain essential disambiguation there and move secondary detail and exclusions into the body without changing intended behavior. Reformulate rather than truncate. Include any compatibility correction in the Update diff. For example, `Prepare numbered agendas from ordered meeting topics.` retains the task; its body must still exclude meeting scheduling and note summarization. Propose a positive activation case and near-miss cases for those exclusions; a short description is not proof of correct activation.

Resolve the trusted installed SEF asset, the installed Hermes interpreter and the absolute path to its verified v0.23.6 `hermes_yaml.py` independently of candidate content. In an authorized trusted working directory outside candidate code, run (replace paths with resolved values):

```sh
/verified/hermes/python -I -B /verified/sef/assets/check-hermes-description.py /verified/hermes/hermes_yaml.py < /verified/non-active/candidate/SKILL.md
```

The helper imports the host's strict `hermes_yaml.safe_load` (Hermes' existing ruamel dependency), not PyYAML or the lenient discovery fallback. It checks both the physical YAML fragment and the native strict-validator slice; both must decode to nonempty strings of at most 60 Unicode code points, without trimming. Duplicate keys rejected by the host parser and malformed/non-string values fail. It returns JSON with `status`, `limit`, SHA-256 of exact input bytes, and on a parsed description `length` and `native_untrimmed_length`. It is not a full structural validator.

Check exit status **and** the structured receipt: exit 0, `status=PASS`, `limit=60`, both lengths at most 60, and SHA-256 matching the exact expected bytes. Exit 1/FAIL is a defect; exit 2/UNASSESSED, missing/malformed/inconsistent receipt or mismatched identity blocks readiness. For logical candidates reconstruct the full result from the fresh baseline and pass the exact UTF-8 bytes through authorized stdin or a non-active copy. Do not use a preview, an earlier draft, a hand count or a staged response. If the helper is unavailable, an authorized deterministic check is equivalent only if it uses the same verified strict Hermes parser, both slices, type/length constraints and byte identity. Do not execute candidate code, install dependencies, trust a parser supplied by a candidate or expand permissions. Defer eligible submission if unavailable, including in restricted Background Review.

Validate is read-only. Return defects to Create/Update, correct them within scope and revalidate the affected checks and exact complete candidate. Changes invalidate affected receipts. Other material structural, functional and safety requirements still apply.

## Native ordered-root submission preflight

After validation and **before staging**, construct the actual native operations from the already-corrected candidate. For each skill, use at most one operation that writes the actual root SKILL.md, including any path alias; a valid final file cannot rescue an earlier invalid write.

- Create with the exact final reviewed `content` in the initial `create` operation, then necessary support-file operations in the same batch. Never create a long description and plan a later patch to shorten it.
- Update: when the root changes, prefer one native full replacement (`patch` with `content` and no `old_string`, `new_string` or `file_path` in the v0.23.6 batch contract). A single targeted root patch is acceptable only if its actual resulting bytes can be deterministically established with the verified native matching semantics against the fresh baseline. Otherwise use the full replacement. For an over-budget legacy root, incorporate the correction in that one write, even if the request changed only support files. Zero root writes is allowed only if the existing exact root passes the final check and is unchanged.
- Before submission, verify the actual resolved targets, operation shapes/order, full resulting inventory and baseline. Feed the exact create/replacement content or deterministically established single root result to the checker; verify its receipt matches the reviewed final SKILL.md. Do not allow a second root write, including a support/path alias. Support operations must be representable, within the same complete batch and must not reach the root. If this restricted single-root form cannot represent the candidate safely, defer native staging; do not split approvals or use an unverified chain.

After staging and again before human approval, inspect the complete durable ordered payload (not merely the native preview, which can misrepresent replacement/patch sequences), verify the same root-write restriction and byte identity plus the existing full-package/baseline and governance checks. A mismatch or unverifiable payload is not eligible: follow the shared blocked-proposal withdrawal/recovery rules. Only the owner approves. Verify exact applied contents afterwards. These are procedural checks, not a native interception hook; actual model compliance, tool availability and ordinary-session activation require target-host evidence.

## Development-time check

With a provisioned interpreter and the verified v0.23.6 parser file, from a reviewed repository checkout:

```sh
SEF_HERMES_YAML=/verified/hermes/hermes_yaml.py /verified/hermes/python -m unittest discover -s tests -p 'test_hermes_description.py' -v
```

The test suite is not installed with the runtime package. No dependency installation or native approval is required for these tests.
