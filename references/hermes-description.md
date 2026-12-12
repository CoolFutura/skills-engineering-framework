# Hermes v0.23.6 — description and native root writes

Load only for engineering targeting Hermes v0.23.6. Verify the installed version and effective `skills.index_desc_limit` (default 60); retain the SEF budget of 60 even for legacy descriptions. Never raise the profile limit to pass a candidate. Other targets use their verified limits.

## Exact description check

Rewrite, not truncate: retain the trigger and essential disambiguation; move secondary details/exclusions into the body without changing behavior. Include corrections in the Update diff. Example: `Prepare numbered agendas from ordered meeting topics.` with explicit body exclusions for meeting scheduling and note summarization. Propose positive and near-miss activation cases.

Resolve the trusted installed SEF asset, Hermes interpreter and absolute v0.23.6 `hermes_yaml.py` path independently of the candidate. From an authorized trusted working directory outside candidate code:

```sh
/verified/hermes/python -I -B /verified/sef/assets/check-hermes-description.py /verified/hermes/hermes_yaml.py < /verified/non-active/candidate/SKILL.md
```

Use exact UTF-8 bytes (reconstruct logical candidates from the fresh baseline and all operations). The helper uses native strict `hermes_yaml.safe_load` with existing ruamel, not PyYAML or the lenient discovery parser. Both the physical YAML fragment and native strict slice must decode to nonempty strings of at most 60 code points, without trimming. Malformed YAML, duplicate keys rejected by Hermes and non-string values fail.

Require exit 0 **and** JSON `status=PASS`, `limit=60`, `length` and `native_untrimmed_length` within 1–60, and SHA-256 matching the exact expected bytes. Exit 1/FAIL is a defect; exit 2/UNASSESSED, missing/malformed/inconsistent receipt or mismatched identity blocks readiness. An equivalent authorized check must use the same verified strict host parser, both slices, type/length constraints and byte identity. No estimates, previews, dependency installs, candidate code or permission expansion. Defer eligible submission when unavailable (including restricted Background Review).

Validate remains read-only; return defects to Create/Update, correct and revalidate the exact full candidate. Changed bytes invalidate receipts. A description PASS alone is not full structural, functional or activation evidence.

## Ordered-root preflight (before staging)

Construct actual operations only after correction. Use at most one operation writing the real root SKILL.md per skill, including aliases:

- Create: put the exact final reviewed `content` in the initial `create`, followed by necessary support operations in the same batch. Never create an invalid root and rely on a later repair.
- Update: prefer one full replacement (`patch` with `content`, no `old_string`, `new_string` or `file_path`). One targeted root patch is allowed only if its result is deterministically established using verified native matching semantics against the fresh baseline. Otherwise use full replacement. Correct any over-budget legacy root in that one write, even for support-only requests; zero root writes is allowed only for a compliant unchanged root.

Verify resolved targets, operation shapes/order, full inventory and baseline. Check the actual create/replacement content or deterministically established single root result; require the receipt to match the reviewed final bytes. Support operations must be representable and must not reach the root. If this form cannot safely represent the candidate, defer native staging; never split dependent approvals or submit a root-write chain.

After staging and again before approval, inspect the complete durable ordered payload (not just the potentially misleading native preview); recheck root-write restriction, byte identity and shared baseline/package/governance requirements. On mismatch or unverifiable payload, block approval and follow shared withdrawal/recovery rules. Only the currently authorized human under the effective assignment may approve; verify actual application afterwards. This is procedural, not a native interception hook.

## Development tests

```sh
SEF_HERMES_YAML=/verified/hermes/hermes_yaml.py /verified/hermes/python -m unittest discover -s tests -p 'test_hermes_description.py' -v
```

Run from a reviewed checkout with the provisioned interpreter; tests are not part of the installed package.
