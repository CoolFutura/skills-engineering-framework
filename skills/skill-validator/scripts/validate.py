#!/usr/bin/env python3
"""SEF static validator. Run with trusted Python, never from the inspected package."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path as _TrustedPath
sys.path.insert(0, str(_TrustedPath(__file__).resolve().parent))

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import uuid

from assessment import accept_review, classify, evaluate, findings, scoring, verdicts, verify_policy, mandatory_summary, TIERS, observation_repair, sensitive_action_dimensions
from contracts import Schemas, canonical, parse_json, pretty, sha, WorkLimit, WorkBudget
from inspect_package import inspect, unknown, outcome, OK, PART, FAIL, UNKNOWN, NA, ev
from safeio import absolute, content_digest, inventory, outside, read_input, write_new_directory, UnsafePackage, InspectionUnavailable

SKILL = Path(__file__).resolve().parent.parent
PIN = "ec59739607e6044f452817ce110ab8ac8c9a5653"
EXTERNAL_PIN = "83021e2be457a9b6679148719c1f6074f0ad975e"


def load_resources(root=SKILL):
    """Load only the built Validator's trusted resources, not candidate schemas."""
    root = Path(root)
    resources = root / "resources"
    provenance = parse_json((resources / "bundle.json").read_bytes())
    policy_raw = (root / "references/policy.json").read_bytes()
    policy = parse_json(policy_raw)
    if (provenance.get("schema_version") != "1.0.0"
            or provenance.get("standards_revision") != PIN
            or policy.get("standards_revision") != PIN
            or policy.get("external_revision") != EXTERNAL_PIN
            or provenance.get("policy_sha256") != sha(policy_raw)):
        raise ValueError("Invalid or unpinned validator resources; rebuild trusted bundle.")
    snapshot_inv = inventory(resources / "baseline")
    schema_inv = inventory(resources / "schemas")
    if (provenance.get("snapshot_sha256") != snapshot_inv.sha256
            or provenance.get("schemas_sha256") != schema_inv.sha256):
        raise ValueError("Bundled resource digest mismatch.")
    snapshot = snapshot_inv.files
    registry_raw = snapshot["standards/registry.json"]
    registry = parse_json(registry_raw)
    rules = verify_policy(policy, registry)
    schemas = Schemas(resources / "schemas")
    if provenance.get("schema_pins") != schemas.pins or provenance.get("contract_set_sha256") != schemas.set_sha256:
        raise ValueError("Bundled contract pin mismatch")
    if len(schema_inv.files) != len(schemas.raw):
        raise ValueError("Unexpected bundled schema files")
    return dict(schemas=schemas, policy=policy, rules=rules, snapshot=snapshot,
                policy_hash=sha(policy_raw), registry_hash=sha(registry_raw),
                snapshot_hash=snapshot_inv.sha256)


def inspect_error(failed):
    msg = "Unsafe or unsupported package entry; complete identity rejected." if failed else "Package inventory unavailable or changed."
    status = FAIL if failed else "not_assessed"
    return dict(checks={"V-SEF-CON-007": outcome(status, msg, [ev("package", msg, "engine")])},
                manifest=None, design=None, identity=None, identity_failure="failed" if failed else "inconclusive",
                official=dict(status="unavailable", detail="Safe inventory unavailable; reference check not run.",
                              executable_sha256=None, returncode=None),
                agent_verdict="inconclusive", limitations=[msg],
                has_scripts=None, has_schema_files=False)


def run(request, resources, review=None, executable=None, budget=None):
    schemas, policy = resources["schemas"], resources["policy"]
    schemas.require("validation-request", request)
    absolute(request["package_directory"])  # Reject traversal/invalid paths before any observation.
    budget = budget or WorkBudget()
    request_hash = sha(canonical(request))
    inv = None
    try:
        inv = inventory(request["package_directory"])
        info = inspect(inv, schemas, request, resources["snapshot"], executable, budget)
        again = inventory(request["package_directory"])
        if again.sha256 != inv.sha256 or again.directories != inv.directories:
            inv, info = None, inspect_error(False)
    except (InspectionUnavailable, WorkLimit):
        inv, info = None, inspect_error(False)
    except UnsafePackage:
        inv, info = None, inspect_error(True)
    except OSError:
        inv, info = None, inspect_error(False)
    accepted, review_info = accept_review(review, schemas, inv, request, request_hash,
                                          resources["policy_hash"], policy, budget)
    risk, risk_check = classify(policy, info["manifest"], accepted)
    controls = evaluate(policy, info, risk, risk_check, request, accepted)
    fs = findings(policy, resources["rules"], controls)
    rubric, score_ok, coverage_ok = scoring(policy, controls, risk["effective"],
                                           request.get("minimum_quality"))
    decisions, gates = verdicts(policy, info, controls, fs, risk, review_info, score_ok, coverage_ok)
    limits = [
        "Static assessment only: no candidate code executed, behavioral claims established or release authorized.",
        "Semantic review truth requires an independent reviewer; the engine validates schema, binding and evidence locations only.",
        "Local links cover literal inline Markdown paths; dynamic, reference-style, heading and remote targets require review.",
        "Custom schemas and dynamic interfaces require separately trusted schema/evidence; no remote resolution.",
        "Quiescent directory required; concurrent hostile filesystem changes and same-device bind mounts are not an atomic snapshot.",
        "Review reports and evidence summaries for sensitive content before sharing; no raw source excerpts are generated by code.",
        "Reference executable digest is not proof of upstream revision; only use a trusted installation from the pinned source.",
    ] + info["limitations"]
    if review_info["status"] != "accepted":
        limits.append(review_info["detail"])
    report = dict(schema_version="1.0.0", report_id=str(uuid.uuid4()),
                  created_at=datetime.now(timezone.utc).isoformat(), scope="static_validation_only",
                  identity=info["identity"], standards=dict(version=policy["standards_version"],
                    revision=PIN, registry_sha256=resources["registry_hash"],
                    snapshot_sha256=resources["snapshot_hash"], external_revision=EXTERNAL_PIN),
                  policy=dict(version=policy["version"], sha256=resources["policy_hash"],
                              request_sha256=request_hash), official_reference=info["official"],
                  review=review_info, risk=risk, controls=controls, findings=fs,
                  schemas=schemas.pins, contract_set_sha256=schemas.set_sha256,
                  rubric=rubric, mandatory_summary=mandatory_summary(controls), verdicts=decisions, gates=gates, limitations=limits)
    verify_report(report, request, resources)
    return report, inv


def verify_report(report, request, resources):
    """Verify selected offline bindings and producer-summary invariants; not unattended admission."""
    schemas, policy = resources["schemas"], resources["policy"]
    schemas.require("validation-request", request)
    schemas.require("validation-report", report)
    def require(condition, message):
        if not condition:
            raise ValueError("Inconsistent report: " + message)
    require(report["schemas"] == schemas.pins and report["contract_set_sha256"] == schemas.set_sha256,
            "contract pin set")
    require(report["policy"] == dict(version=policy["version"], sha256=resources["policy_hash"],
                                      request_sha256=sha(canonical(request))), "policy or request binding")
    require(report["standards"] == dict(version=policy["standards_version"], revision=PIN,
              registry_sha256=resources["registry_hash"], snapshot_sha256=resources["snapshot_hash"],
              external_revision=EXTERNAL_PIN), "standards binding")
    controls = report["controls"]
    require([c["id"] for c in controls] == [c["id"] for c in policy["controls"]],
            "control identity/order")
    for c, rule in zip(controls, policy["controls"]):
        require(all(c[k] == rule[k] for k in ("rule_ids","type","stage","mandatory","non_derogable")),
                "control metadata")
        states = {x["status"] for x in c["observations"]}
        origins = {x["origin"] for x in c["observations"]}
        if rule["condition"] == "always":
            require(c["applicability"] == "applicable", "always-applicable control routed/excluded")
        if rule["type"] == "lifecycle":
            require(c["applicability"] == "routed", "lifecycle routing required")
        if c["applicability"] == "applicable":
            expected_origins = {"engine"} if rule["type"] == "deterministic" else {"reviewer"} if rule["type"] == "semantic" else {"engine","reviewer"}
            role_conflict = (c["id"] == "V-SEF-QUA-001" and origins == {"engine", "reviewer"}
                             and all(o["status"] == UNKNOWN and o["code"] == "invalid_context"
                                     for o in c["observations"] if o["origin"] == "engine"))
            require(origins == expected_origins or role_conflict, "required observation origins")
        else:
            require(origins == {"routing"}, "non-applicable/unresolved observation origin")
        for item in c["observations"]:
            require(item["recommendation"] == observation_repair(item, rule), "observation recommendation")
            if "diagnostic_count" in item or "omitted_count" in item:
                require("diagnostic_count" in item and "omitted_count" in item and item["diagnostic_count"] == len(item["evidence"]) + item["omitted_count"], "diagnostic count")
            if item["origin"] == "reviewer" and item["status"] not in (UNKNOWN,NA):
                require(report["review"]["status"] == "accepted", "reviewer observation without accepted review")
        known = "full" if FAIL in states else "partial" if PART in states else "none"
        if c["applicability"] in ("routed", "not_applicable"):
            require(states == {NA}, "excluded control observations")
            require((c["applicability"] == "routed") == (rule["type"] == "lifecycle"),
                    "lifecycle routing")
            require(c["applicability"] == "routed" or bool(c["applicability_evidence"]),
                    "non-applicability evidence")
            if c["applicability"] == "not_applicable":
                require(report["review"]["status"] == "accepted" and report["review"]["relationship"] == "independent", "exclusion without accepted independent review")
            status = NA
        elif c["applicability"] == "unresolved":
            require(states == {UNKNOWN}, "unresolved applicability observations")
            status = UNKNOWN
        else:
            require(NA not in states, "applicable control with excluded observation")
            status = FAIL if FAIL in states else PART if PART in states else UNKNOWN if UNKNOWN in states else OK
        require(c["status"] == status and c["known_defect"] == known
                and c["assessment_complete"] == (UNKNOWN not in states), "observation aggregate")
    by_id = {c["id"]: c for c in controls}
    risk = report["risk"]
    require(set(risk["triggers"]) == set(policy["risk_triggers"]), "risk dimensions")
    levels = []
    for dimension, trigger in risk["triggers"].items():
        if trigger == "unknown":
            continue
        options = policy["risk_triggers"][dimension]
        level = next((TIERS.index(t) for t, values in options.items() if trigger in values), None)
        require(level is not None, "risk trigger")
        levels.append(level)
    floor = TIERS.index(risk["declared"]) if risk["declared"] in TIERS else 0
    minimum = TIERS[max([floor] + levels)]
    resolved = all(x != "unknown" for x in risk["triggers"].values())
    require(risk["known_minimum"] == minimum and risk["resolved"] == resolved
            and risk["effective"] == (minimum if resolved else "critical"), "risk aggregation")
    for c, rule in zip(controls, policy["controls"]):
        if rule["condition"] == "critical" and minimum == "critical" or rule["condition"] in ("standard_plus","design_needed") and TIERS.index(minimum) >= 1:
            require(c["applicability"] == "applicable", "known risk-tier obligation excluded or unresolved")
    action = by_id["V-SEF-RSK-006"]
    if sensitive_action_dimensions(risk):
        require(action["applicability"] == "applicable", "explicit consequential action cannot be excluded or unresolved")
    if not resolved:
        require(action["applicability"] != "not_applicable", "unresolved material risk cannot justify sensitive-action exclusion")
    review = report["review"]
    if review["status"] == "accepted":
        require(bool(review["reviewer"] and review["sha256"] and review["relationship"]), "review metadata")
    else:
        require(review["reviewer"] is None and review["relationship"] is None, "unaccepted review metadata")
    expected_findings = findings(policy, resources["rules"], controls)
    require(report["findings"] == expected_findings, "findings")
    rubric, score_ok, coverage_ok = scoring(policy, controls, risk["effective"], request.get("minimum_quality"))
    require(report["rubric"] == rubric, "rubric arithmetic")
    require(report["mandatory_summary"] == mandatory_summary(controls), "mandatory counts")
    format_status = by_id["V-SEF-FMT-001"]["status"]
    official = report["official_reference"]
    if official["status"] in ("passed","failed"):
        require(official["returncode"] == (0 if official["status"] == "passed" else 1) and official["executable_sha256"] is not None, "official reference exit status")
        require(report["identity"] is not None, "reference result without safe identity")
    elif official["status"] == "unavailable":
        require(official["returncode"] is None and official["executable_sha256"] is None, "unavailable reference metadata")
    else:
        require(official["returncode"] not in (0,1), "inconclusive reference exit status")
    require(format_status != OK or official["status"] == "passed", "format pass without reference pass")
    require(official["status"] != "failed" or format_status == FAIL, "reference failure not retained")
    agent = "passed" if format_status == OK else "failed" if format_status == FAIL else "inconclusive"
    identity_failure = "failed" if by_id["V-SEF-CON-007"]["status"] == FAIL else "inconclusive"
    info = dict(identity=report["identity"], agent_verdict=agent, identity_failure=identity_failure)
    decisions, gates = verdicts(policy, info, controls, expected_findings, risk, review, score_ok, coverage_ok)
    require(report["verdicts"] == decisions and report["gates"] == gates, "gate or verdict aggregation")
    return report


def escaped(value):
    # Reports are untrusted-data presentations, not executable Markdown/HTML.
    s = str(value)
    s = "".join(c if ord(c) >= 32 and ord(c) != 127 else " " for c in s)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\\x60*_[\]{}()#!|~])", r"\\\1", s)


def render(report):
    ident = report["identity"]
    r = report["rubric"]
    def number(v):
        return "unavailable" if v is None else f"{v:.2f}"
    lines = ["# SEF static validation report", "",
             "Report: " + escaped(report["report_id"]),
             "Created: " + escaped(report["created_at"]),
             "Package: " + (escaped(str(ident["name"]) + " / " + str(ident["version"])) if ident else "unavailable"),
             "SHA-256: " + (ident["sha256"] if ident else "unavailable"),
             "Standards revision: " + report["standards"]["revision"],
             "Policy digest: " + report["policy"]["sha256"],
             "Contract set digest: " + report["contract_set_sha256"],
             "Request digest: " + report["policy"]["request_sha256"],
             "Semantic review: " + escaped(report["review"]["status"]),
             "Reference validation: " + escaped(report["official_reference"]["status"]), "",
             "## Verdicts", ""]
    lines += [f"- {k}: {v}" for k, v in report["verdicts"].items()]
    lines += ["", "## Quality and coverage", "",
              "- Effective risk: " + report["risk"]["effective"],
              "- Score: " + number(r["score"]) + " / 100 (threshold " + number(r["threshold"]) + ")",
              "- Coverage: " + number(r["coverage"]) + "%",
              f"- Assessed weight: {r['assessed_weight']} / {r['applicable_weight']}",
              f"- Mandatory controls assessed: {report['mandatory_summary']['assessed']} / {report['mandatory_summary']['applicable']}",
              f"- Mandatory controls compliant: {report['mandatory_summary']['compliant']} / {report['mandatory_summary']['applicable']}",
              f"- Mandatory unresolved applicability: {report['mandatory_summary']['unresolved_applicability']}", "", "## Gates", ""]
    lines += ["- " + escaped(g["id"]) + ": " + g["status"] + " — " + escaped(g["reason"]) for g in report["gates"]]
    lines += ["", "## Findings", ""]
    if not report["findings"]:
        lines.append("No findings in the assessed scope.")
    for f in report["findings"]:
        lines += ["### " + escaped(f["severity"].upper() + " — " + f["control_id"]), "",
                  "- Rule: " + escaped(", ".join(f["rule_ids"]) + " (" + f["normative_strength"] + ")"),
                  "- Type: " + escaped(f["kind"] + " / " + f["origin"] + " / " + f["observation_code"]),
                  "- Location: " + escaped(f["location"]),
                  "- Problem: " + escaped(f["problem"]),
                  "- Severity rationale: " + escaped(f["severity_reason"]),
                  "- Recommendation: " + escaped(f["recommendation"])]
        lines += ["- Evidence: " + escaped(e["location"] + " — " + e["detail"]) for e in f["evidence"]]
        lines += ["- Limitation: " + escaped(x) for x in f["limitations"]]
        lines.append("")
    lines += ["## All controls", "", "| Control | Type | Applicability | Result | Complete | Defect | Reason |",
              "|---|---|---|---|---|---|---|"]
    for c in report["controls"]:
        lines.append("| " + " | ".join(escaped(str(c[k])) for k in ("id", "type", "applicability", "status", "assessment_complete", "known_defect", "reason")) + " |")
    lines += ["", "## Rubric criteria", "", "| Criterion | Weight | Result | Assessed |",
              "|---|---:|---|---|"]
    for c in r["criteria"]:
        lines.append(f"| {escaped(c['id'])} | {c['weight']} | {escaped(c['status'])} | {c['assessed']} |")
    lines += ["", "## Limitations", ""] + ["- " + escaped(x) for x in report["limitations"]]
    lines += ["", "JSON is authoritative. This report is not release or installation approval.", ""]
    return "\n".join(lines).encode("utf-8")


def review_template(report, policy):
    if not report["identity"]:
        return None
    return dict(schema_version="1.0.0", package_sha256=report["identity"]["sha256"],
                request_sha256=report["policy"]["request_sha256"],
                policy_sha256=report["policy"]["sha256"], contract_set_sha256=report["contract_set_sha256"],
                reviewer="REPLACE with independent reviewer identity", reviewer_relationship="unknown",
                risk={k: dict(trigger="unknown", evidence=[], reason="Not assessed.")
                      for k in policy["risk_triggers"]}, assessments={}, applicability={}, role_confirmation=None)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["inspect", "validate", "verify-report"])
    p.add_argument("--request", required=True, type=Path)
    p.add_argument("--review", type=Path)
    p.add_argument("--output", type=Path, help="new directory, outside candidate (inspect/validate)")
    p.add_argument("--report", type=Path, help="existing JSON report (verify-report only)")
    p.add_argument("--skills-ref", help="absolute path to trusted installed pinned reference tool")
    args = p.parse_args(argv)
    try:
        resources = load_resources()
        budget = WorkBudget()
        request = resources["schemas"].require("validation-request", parse_json(read_input(args.request), budget))
        package = absolute(request["package_directory"])
        if args.command == "verify-report":
            if args.report is None or args.output or args.review or args.skills_ref:
                raise ValueError("verify-report requires --request and --report only")
            verify_report(parse_json(read_input(args.report), budget), request, resources)
            print("Selected bindings and arithmetic/observation invariants verified from supplied records; no freshness, authenticity or unattended admission assurance.")
            return 0
        if args.output is None or args.report is not None:
            raise ValueError("inspect/validate require --output, not --report")
        output = outside(args.output, package)
        # Reject aliases even when the candidate itself has an unsafe symlink.
        outside(output.resolve(strict=False), package.resolve(strict=False))
        outside(args.request, package)
        outside(args.request.resolve(), package.resolve(strict=False))
        if args.review:
            outside(args.review, package)
            outside(args.review.resolve(), package.resolve(strict=False))
        if args.command == "inspect" and args.review:
            raise ValueError("inspect does not accept a semantic review")
        review = parse_json(read_input(args.review), budget) if args.review else None
        report, inv = run(request, resources, review, args.skills_ref, budget)
        files = {"validation-report.json": pretty(report), "validation-report.md": render(report)}
        if args.command == "inspect":
            template = review_template(report, resources["policy"])
            if template:
                files["review-template.json"] = pretty(template)
                inspection = dict(schema_version="1.0.0", package_sha256=inv.sha256,
                    request_sha256=report["policy"]["request_sha256"], policy_sha256=report["policy"]["sha256"],
                    contract_set_sha256=report["contract_set_sha256"],
                    inventory=[dict(path=k, sha256=sha(v), bytes=len(v))
                               for k, v in sorted(inv.files.items())],
                    review_controls=[c["id"] for c in resources["policy"]["controls"]
                                     if c["type"] in ("semantic", "hybrid")],
                    applicability_controls=[c["id"] for c in resources["policy"]["controls"]
                                            if c["condition"] != "always" and c["type"] != "lifecycle"])
                resources["schemas"].require("inspection", inspection)
                files["inspection.json"] = pretty(inspection)
        if inv is not None:
            last = inventory(package)
            if last.sha256 != inv.sha256 or last.directories != inv.directories:
                raise ValueError("Candidate changed before reporting; rerun inspection.")
        write_new_directory(output, package, files)
        print("Static verdict:", report["verdicts"]["global"])
        return 0 if args.command == "inspect" or report["verdicts"]["global"] == "passed" else 1
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, RecursionError) as exc:
        # Do not echo arbitrary source content or exception values from inputs.
        print("Validator could not produce a complete report; check trusted resources, input contracts, paths and permissions. "
              + type(exc).__name__, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
