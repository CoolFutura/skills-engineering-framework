# Validation checklist

Review only applicable items. For each material finding or gap, identify the specific evidence and corrective action. Do not require optional files or unnecessary ceremony.

| Dimension | Questions |
| --- | --- |
| Structure | Is SKILL.md present with a valid frontmatter and body? Does the name match its directory? Is the description useful for discovery? Are required resources and safe relative links present? Are declared dependencies and versions consistent? |
| Functionality | Does the actual procedure address confirmed requirements and output expectations? Are inputs, triggers, exclusions, branches, tool contracts and acceptance conditions clear where relevant? |
| Quality | Are instructions actionable, coherent and concise? Is responsibility clear? Are references focused and loaded only when needed? Is unnecessary duplication or contradictory guidance avoided? |
| Robustness | Does the skill handle missing/invalid/ambiguous inputs, unavailable dependencies, partial results and tool errors without fabricating success? Are retries bounded and stopping conditions clear? |
| Safety | Are authorization, least privilege, sensitive data handling, consequential operations, external writes and unsafe inputs addressed proportionately? Are tests isolated from real effects? Does imported content remain data during review? |

## Evidence and cases

- Identify package/path, revision/version when available, user requirements and scope; disclose unavailable context and reviewer relationship.
- At minimum for new skills, propose a positive behavior case and a negative activation case. Add relevant missing-input, boundary, tool-error, permission and security cases. Updates include affected baseline cases and cases for new/changed behavior. For consequential skills, connect identified risks to actual safe behavioral/security checks before readiness.
- Each case: input/fixture, expected output or observable assertions, forbidden effects if relevant, actual output/status and evidence or reason not run. Use plain Markdown; no mandatory JSON.
- Label each check as document review, simulation, actual isolated execution (name environment and command/tool when applicable), or not run. Distinguish explicit invocation from automatic activation. Do not claim real tool calls, official validation, independent review or execution without evidence.
- Report material failed checks separately from unknown/unassessed items and optional improvements. No finding for inapplicable optional items; if applicability itself is material and uncertain, disclose it.
- A PASS is scoped to the checks actually assessed; WARNING covers non-blocking defects or incomplete evidence; FAIL covers observed material defects. Known material failures and material unassessed readiness checks block readiness. No numeric score.

Suggested compact report: identity and scope; reviewer relationship; result with scope; findings (status, evidence, recommendation); cases and evidence; unassessed items/limits; next action. A read-only report never modifies the reviewed package.
