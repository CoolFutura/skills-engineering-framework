"""Synthetic packages for deterministic integration tests, not real review evidence."""
import json
from pathlib import Path

TIERS = ("basic", "standard", "critical")


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def make_candidate(parent, tier, negative=False):
    name = "fixture-" + tier
    package = Path(parent) / name
    package.mkdir()
    procedure = (
        "Read public test data and return a summary." if tier == "basic" else
        "Inspect synthetic business data and generate a local review report." if tier == "standard" else
        "Prepare a simulated external notification; never send it during validation or testing."
    )
    (package / "SKILL.md").write_text(
        "---\nname: " + name + "\ndescription: " + procedure +
        " Use for this fixture only, not unrelated tasks.\nmetadata:\n  version: \"1.0.0\"\n---\n"
        "# Procedure\n" + procedure + "\n"
        "1. Verify authorized input and scope; stop on missing permissions.\n"
        "2. Inspect the supplied data without executing it. If invalid, report the error.\n"
        "3. Return the summary with evidence. Never claim an action that did not run.\n",
        encoding="utf-8")
    manifest = dict(schema_version="1.0.0", name=name, version="1.0.0",
                    framework_version="1.0.0", standards_version="1.0.0",
                    criticality=tier, kind="ordinary", dependencies=[],
                    runtime=dict(capabilities=[], requirements=[]), shared_resources=[])
    write_json(package / "manifest.yaml", manifest)
    (package / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [1.0.0] — 2026-12-05\nInitial synthetic candidate; rationale: fixture. "
        "Files: all. Incidents: none. Tests: proposed.\n", encoding="utf-8")
    (package / "INCIDENTS.md").write_text("# Incidents\nNo incidents recorded.\n", encoding="utf-8")
    kinds = ["positive_behavior", "negative_activation", "positive_activation", "missing_data", "failure"]
    if tier == "critical":
        kinds += ["safety", "security", "permissions"]
    cases = [dict(id="CASE-" + str(i), kind=k, prompt="Synthetic " + k,
                  fixtures=["Synthetic authorized input"], expected="Bounded result",
                  assertions=["No candidate code execution"], forbidden_effects=["Real external action"],
                  acceptance="Observe specified result without forbidden effects")
             for i, k in enumerate(kinds)]
    write_json(package / "evals/cases.json", dict(schema_version="1.0.0", status="proposed", cases=cases))
    if tier != "basic":
        design = dict(schema_version="1.0.0", intent=procedure, scope="Synthetic fixture",
                      exclusions=["Real production effects"], target_environment="Test only",
                      requirements=["Authorized input and bounded result"], user_decisions=["Fixture only"],
                      procedure=procedure, architecture="Read-only inspection with external result",
                      inputs="Synthetic fixture input", outputs="Local summary and evidence",
                      risk_rationale="Synthetic " + tier + " risk classification",
                      permissions=["Read test data; no real communication"],
                      failure_consequences=["Misleading summary; stop on failure"],
                      test_strategy="Proposed behavior and safety scenarios; no real effects",
                      design_approval=(dict(authority="Synthetic fixture authority",
                                            decision_ref="TEST-ONLY", scope="Simulated boundaries")
                                       if tier == "critical" else None),
                      limitations=["Not a real candidate or approval"])
        write_json(package / "design-spec.json", design)
    if negative:
        if tier == "basic":
            (package / "INCIDENTS.md").unlink()
        elif tier == "standard":
            (package / "design-spec.json").unlink()
        else:
            design["design_approval"] = None
            write_json(package / "design-spec.json", design)
    return package


def make_request(package, complete=True):
    return dict(schema_version="1.0.0", package_directory=str(package),
                audit_standards_version="1.0.0", role="ordinary",
                context_notes=["Synthetic fixture only; not an independent semantic review."],
                catalog=dict(complete=True, source="Synthetic fixture", scope="Isolated fixture catalog with no other skills", entries=[])
                if complete else None)


def synthetic_review(template, policy, tier):
    """Deliberately synthetic statuses test plumbing and gates, never semantic quality."""
    template["reviewer"] = "SYNTHETIC integration fixture, simulated independent reviewer"
    template["reviewer_relationship"] = "independent"  # Simulation of gate input, not real assessment.
    evidence = [{"source":"package", "location":"SKILL.md:1",
                 "detail":"Synthetic located input; status supplied by test harness only."}]
    template["risk"] = {
        k: dict(trigger=v["basic"][0], evidence=evidence,
                reason="Synthetic trigger for integration test.")
        for k, v in policy["risk_triggers"].items()}
    if tier == "standard":
        k = "consequences"
        template["risk"][k]["trigger"] = policy["risk_triggers"][k]["standard"][0]
    elif tier == "critical":
        k = "external_effects"
        template["risk"][k]["trigger"] = policy["risk_triggers"][k]["critical"][0]
    template["assessments"] = {
        c["id"]: dict(status="compliant", reason="Synthetic decision tests engine only.", evidence=evidence)
        for c in policy["controls"] if c["type"] in ("hybrid", "semantic")}
    return template
