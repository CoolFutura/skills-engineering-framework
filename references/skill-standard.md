# Skill standard

This lightweight standard distinguishes the external Agent Skills format from local SEF guidance. The format baseline is the upstream [Agent Skills specification](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/docs/specification.mdx), reviewed at revision 83021e2be457a9b6679148719c1f6074f0ad975e. It is not a claim about the latest revision or a particular host's behavior.

## External format baseline

- A skill is a directory containing a nonempty SKILL.md with valid YAML frontmatter followed by Markdown instructions.
- Required frontmatter: `name` (1–64 characters, lowercase letters/digits/hyphens, no leading, trailing or consecutive hyphens, matching the directory name) and `description` (nonempty, at most 1024 characters, explaining capability and activation context). SEF uses the conservative ASCII naming subset for portability; do not misrepresent that local restriction as a finding of upstream nonconformance where the upstream format permits other lowercase alphanumeric characters.
- Optional upstream fields: `license`, `compatibility` (1–500 characters when present), `metadata` (string keys and string values) and experimental `allowed-tools` (space-delimited string). Experimental metadata does not grant authorization. Do not impose vendor-specific fields on all skills.
- Optional directories include `scripts/`, `references/` and `assets/`; additional directories are permitted. Resources should be focused, use safe relative paths from the skill directory, and exist when required. Keep SKILL.md focused (upstream recommends under 500 lines and about 5000 tokens for instructions). Load other files on demand.
- When a trusted installed `skills-ref` reference checker is available and its use authorized, run `skills-ref validate /path/to/skill-name` on a safely accessible package or isolated copy. Record the checker version/revision and actual result when known. A missing checker or a manual review is not an official checker pass, and its format pass does not prove behavior or host compatibility.

## Local SEF requirements for candidates

1. A clear reusable responsibility, intended activation and exclusions where relevant.
2. Ordered actionable instructions, required inputs, outputs, branches, missing-input/dependency handling, success and stop conditions, and permissions for any consequential action.
3. Complete required resources and actual tool/capability expectations. Document required versus optional dependencies when applicable; stop affected work for missing required capabilities or use an explicitly suitable fallback.
4. Confirmed user requirements and proportionate acceptance cases. A positive behavior case and a negative activation case are the default minimum for a newly created skill; add relevant failure, boundary and safety cases. These may live in the delivery/report instead of the package.
5. Read-only validation with honest evidence, a scoped result and human approval before deployment. No mandatory manifest, changelog, incident file, JSON schema, registry or scoring system. Add them only when their value is demonstrated.

Keep a single authoritative source for each rule or value. For generated packages, use simple optional SemVer metadata (e.g. initial `"0.1.0"` when useful); if versioned, PATCH fixes intended behavior, MINOR adds backward-compatible capability, MAJOR changes an established contract incompatibly. For an unstable 0.x series, clearly disclose breaking changes and the chosen version rather than imply stability. Keep existing version references consistent. Record actual changes in a short changelog or delivery summary; do not fabricate prior history. The framework itself uses a changelog and Git review.

## Portability

Use platform-neutral procedure and resource paths when possible. A generated skill may depend on specific tools, APIs or hosts if the user needs them. Document such dependencies and test in the actual target before claiming interoperability. Format conformity, discovery, automatic activation, authorized tool availability and executed behavior are different things.
