"""Policy interpretation, evidence-bound review, deterministic score and gates."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import re

from contracts import canonical, sha
from inspect_package import OK, PART, FAIL, UNKNOWN, NA, outcome, check, unknown, ev

TIERS = ("basic", "standard", "critical")
DIMENSIONS = {
    "purpose_scope_discoverability": 10, "procedural_quality": 15,
    "input_output_contracts": 15, "separation_of_concerns": 10,
    "reliability_error_handling": 10, "safety_permissions": 10,
    "context_efficiency": 10, "evaluability": 10,
    "maintainability_traceability": 5, "dependency_environment_fit": 5,
}
FACTORS = {OK: Fraction(1), PART: Fraction(1, 2), FAIL: Fraction(0), UNKNOWN: Fraction(0)}
ROLE_CONDITIONS = {
    "meta_or_workflow": {"creator", "validator", "evaluator", "updater", "installer", "workflow"},
    "framework_meta": {"creator", "validator", "evaluator", "updater"},
    "authoring": {"creator", "updater"},
    "authoring_or_release": {"creator", "updater", "workflow"},
    "release_or_validator": {"workflow", "validator"},
    "evaluator_or_release": {"evaluator", "workflow"},
    "release_or_installer": {"installer", "workflow"},
    "creator": {"creator"}, "validator": {"validator"}, "evaluator": {"evaluator"},
    "updater": {"updater"}, "installer": {"installer"}, "workflow": {"workflow"},
}
SPECIAL = {"always", "has_scripts", "has_shared_resources", "has_shared_schemas",
           "standard_plus", "critical", "sensitive_actions"}


def verify_policy(policy, registry):
    rules = {r["id"]: r for r in registry["rules"]}
    controls = policy["controls"]
    ids = {c["id"] for c in controls}
    mapped = [r for c in controls for r in c["rule_ids"]]
    if (policy["version"] != "1.0.0" or policy["standards_version"] != registry["standards_version"]
            or len(rules) != 101 or len(registry["rules"]) != 101
            or len(ids) != len(controls) or len(mapped) != len(set(mapped))
            or set(mapped) != set(rules)):
        raise ValueError("Policy/registry coverage or identity mismatch")
    for c in controls:
        r = rules[c["rule_ids"][0]]
        mandatory = r["strength"] in ("MUST", "MUST NOT")
        if (c["id"] != "V-" + r["id"] or c["mandatory"] != mandatory
                or c["non_derogable"] != mandatory
                or c["type"] not in ("semantic", "hybrid", "deterministic", "lifecycle")
                or c["condition"] not in ROLE_CONDITIONS.keys() | SPECIAL
                and not c["condition"].startswith("lifecycle:")):
            raise ValueError("Invalid control policy")
    totals = Counter()
    seen = set()
    for c in policy["criteria"]:
        if (c["id"] in seen or not c["controls"] or not set(c["controls"]) <= ids
                or type(c["weight"]) is not int or c["weight"] <= 0):
            raise ValueError("Invalid criterion policy")
        seen.add(c["id"])
        totals[c["dimension"]] += c["weight"]
    if (dict(totals) != DIMENSIONS or policy["thresholds"] != dict(basic=80, standard=85, critical=90)
            or policy["minimum_coverage"] != 90
            or policy["coefficients"] != {OK: 1, PART: 0.5, FAIL: 0, UNKNOWN: 0}):
        raise ValueError("Policy deviates from approved scoring parameters")
    return rules


def evidence_valid(items, inv, request):
    for item in items:
        loc = item["location"]
        if item["source"] == "package":
            if loc in inv.files or loc in inv.directories:
                continue
            match = re.fullmatch(r"(.+):([1-9][0-9]*)(?:-([1-9][0-9]*))?", loc)
            if not match or match[1] not in inv.files:
                return False
            try:
                count = len(inv.files[match[1]].decode("utf-8").splitlines())
                start = int(match[2])
                end = int(match[3] or match[2])
            except (ValueError, UnicodeError):
                return False
            if not 1 <= start <= end <= count:
                return False
        elif item["source"] == "context":
            if loc == "role":
                continue
            if loc == "catalog" and request["catalog"] is not None:
                continue
            if loc == "candidate_handoff" and request.get("candidate_handoff") is not None:
                continue
            m = re.fullmatch(r"(context_notes|catalog/entries)/(0|[1-9][0-9]*)", loc)
            if not m:
                return False
            values = request["context_notes"] if m[1] == "context_notes" else (
                request["catalog"]["entries"] if request["catalog"] else [])
            if int(m[2]) >= len(values):
                return False
        else:
            # A reviewer cannot manufacture engine evidence.
            return False
    return True


def accept_review(review, schemas, inv, request, request_hash, policy_hash, policy):
    info = dict(status="absent", reviewer=None, relationship=None, sha256=None, detail="No semantic review supplied.")
    if review is None:
        return None, info
    try:
        info["sha256"] = sha(canonical(review))
        schemas.require("semantic-review", review)
        if not review["reviewer"].strip() or review["reviewer"].startswith("REPLACE"):
            raise ValueError("Review template identity not replaced")
        if (inv is None or review["package_sha256"] != inv.sha256
                or review["request_sha256"] != request_hash or review["policy_sha256"] != policy_hash):
            raise ValueError("Review is not bound to the exact candidate, request and policy.")
        known = {c["id"] for c in policy["controls"] if c["type"] in ("hybrid", "semantic")}
        if not set(review["assessments"]) <= known:
            raise ValueError("Review contains unknown or engine-owned control.")
        for assessment in review["assessments"].values():
            if assessment["status"] == NA:
                raise ValueError("Only engine-established inapplicability is accepted.")
            if not evidence_valid(assessment["evidence"], inv, request):
                raise ValueError("Review evidence points outside authorized inventory or context.")
        for fact in review["risk"].values():
            if (fact["trigger"] != "unknown" and not fact["evidence"]
                    or not evidence_valid(fact["evidence"], inv, request)):
                raise ValueError("Risk trigger requires valid located evidence.")
        info.update(status="accepted", reviewer=review["reviewer"], relationship=review["reviewer_relationship"],
                    detail="Review contract and evidence locations verified; reviewer relationship is asserted, not authenticated; semantic truth not independently proved.")
        return review, info
    except (ValueError, TypeError, KeyError, OverflowError):
        info.update(status="rejected", detail="Review schema, binding, ownership or evidence locations invalid; judgments not used.")
        return None, info


def classify(policy, manifest, review):
    declared = manifest["criticality"] if manifest else None
    tier = TIERS.index(declared) if declared in TIERS else 0
    minimum = 0
    resolved = True
    rationale, evidence, triggers = [], [], {}
    for dimension, options in policy["risk_triggers"].items():
        fact = review["risk"].get(dimension) if review else None
        trigger = fact["trigger"] if fact else "unknown"
        triggers[dimension] = trigger
        level = next((TIERS.index(t) for t, choices in options.items() if trigger in choices), None)
        if level is None or not fact or not fact["evidence"]:
            resolved = False
            rationale.append(dimension + ": material trigger unresolved; conservative Critical controls.")
        else:
            minimum = max(minimum, level)
            rationale.append(dimension + ": " + trigger + " — " + fact["reason"][:1800])
            evidence.extend(fact["evidence"])
    effective = TIERS[max(tier, minimum) if resolved else 2]
    if declared is None:
        assessment = unknown("No validated declared risk tier.")
    elif tier < minimum:
        assessment = outcome(FAIL, "Declared tier is below a supported risk trigger.", evidence or [ev("manifest.yaml", "Declared tier too low.")])
    elif not resolved:
        assessment = unknown("Material risk triggers unresolved; Critical controls applied.")
    else:
        assessment = outcome(OK, "Declared tier meets highest evidenced trigger.", evidence)
    return (dict(declared=declared, effective=effective, resolved=resolved,
                 known_minimum=TIERS[max(tier, minimum)],
                 rationale=rationale, triggers=triggers, evidence=evidence[:96]), assessment)


def role_of(manifest, request):
    declared = manifest["kind"] if manifest else None
    role = request["role"]
    if declared and role not in ("unknown", declared):
        return None, False
    if role == "unknown":
        role = declared
    return (None if role in (None, "unknown") else role), True


def applies(control, info, risk, role):
    condition = control["condition"]
    if condition.startswith("lifecycle:"):
        return False, "Routed to " + condition.split(":", 1)[1] + "; outside static scope."
    if condition == "always":
        return True, "Applies to every candidate."
    if condition in ROLE_CONDITIONS:
        if role is None:
            return None, "Candidate role unresolved; cannot establish non-applicability."
        return role in ROLE_CONDITIONS[condition], "Applicability determined by declared/requested role " + role + "."
    if condition == "has_scripts":
        return info.get("has_scripts"), "Determined by complete script inventory."
    if condition in ("has_shared_resources", "has_shared_schemas"):
        manifest = info.get("manifest")
        if manifest is None:
            return None, "Shared resource declarations unavailable."
        items = manifest["shared_resources"]
        if condition == "has_shared_schemas":
            yes = any(x["kind"] == "schema" for x in items) or info.get("has_schema_files", False)
        else:
            yes = bool(items) or info.get("has_schema_files", False)
        return yes, "Determined by manifest pins and schema inventory."
    if condition in ("standard_plus", "critical"):
        floor = 1 if condition == "standard_plus" else 2
        if TIERS.index(risk["known_minimum"]) >= floor:
            return True, "Declared or evidenced risk tier requires control."
        if not risk["resolved"]:
            return None, "Risk unresolved: conservative controls required, but applicability not established."
        return TIERS.index(risk["effective"]) >= floor, "Effective risk tier."
    if condition == "sensitive_actions":
        t = risk["triggers"]
        yes = (t["external_effects"] not in ("none", "unknown")
               or t["reversibility"] == "irreversible_or_costly_recovery"
               or t["data_sensitivity"] == "sensitive_personal_secret_or_regulated"
               or t["financial_exposure"] == "material_financial_exposure")
        if yes:
            return True, "Evidenced sensitive-effect trigger."
        if not risk["resolved"]:
            return None, "Sensitive effects cannot be excluded; conservative controls required."
        return False, "No supported sensitive-effect trigger."
    raise ValueError("Unknown applicability condition")


def combine(local, semantic):
    # Known failure is never masked by missing evidence.
    statuses = {local["status"], semantic["status"]}
    if FAIL in statuses:
        status = FAIL
    elif UNKNOWN in statuses:
        status = UNKNOWN
    elif PART in statuses:
        status = PART
    else:
        status = OK
    return outcome(status, "Engine: " + local["reason"] + " | Review: " + semantic["reason"],
                   local["evidence"] + semantic["evidence"])


def evaluate(policy, info, risk, risk_result, request, review):
    role, consistent = role_of(info.get("manifest"), request)
    decisions = dict(info.get("checks", {}))
    decisions["V-SEF-RSK-001"] = risk_result
    results = []
    for c in policy["controls"]:
        ident = c["id"]
        applicable, why = applies(c, info, risk, role)
        assessment = (review or {}).get("assessments", {}).get(ident)
        local = decisions.get(ident, unknown("No safe deterministic result available."))
        sem = assessment or unknown("No located semantic assessment supplied.")
        if not consistent and ident == "V-SEF-QUA-001":
            local = check(False, "Requested role conflicts with manifest role.", "manifest.yaml")
            result, source = local, "engine"
        elif applicable is False:
            result, source = outcome(NA, why), "routing"
        elif applicable is None:
            result, source = unknown(why), "routing"
        elif c["type"] == "deterministic":
            result, source = local, "engine"
        elif c["type"] == "semantic":
            result, source = sem, "reviewer"
        elif c["type"] == "hybrid":
            result, source = combine(local, sem), "combined"
        else:
            raise ValueError("Lifecycle control was not routed")
        results.append(dict(id=ident, rule_ids=c["rule_ids"], type=c["type"], stage=c["stage"],
                            mandatory=c["mandatory"], non_derogable=c["non_derogable"],
                            status=result["status"], reason=result["reason"],
                            evidence=result["evidence"][:64], remediation=(
                                assessment.get("remediation", c["remediation"]) if assessment else c["remediation"]),
                            source=source))
    return results


def findings(policy, rules, controls):
    mapping = {c["id"]: c for c in policy["controls"]}
    result = []
    for c in controls:
        status = c["status"]
        if status in (OK, NA):
            continue
        rule = rules[c["rule_ids"][0]]
        severity = mapping[c["id"]]["severity"][status]
        # Literal broken references can be required despite FMT-006 being SHOULD.
        # Escaping links and invalid resource targets are structural defects.
        if (c["id"] == "V-SEF-FMT-006" and status == FAIL
                and c["reason"].startswith("Engine: Broken/escaping literal Markdown links.")):
            severity = "major"
        result.append(dict(control_id=c["id"], rule_ids=c["rule_ids"], severity=severity,
                           normative_strength=rule["strength"],
                           location=c["evidence"][0]["location"] if c["evidence"] else "unavailable",
                           evidence=c["evidence"], problem=c["reason"],
                           severity_reason="Policy severity for " + status + "; requirement strength assessed separately.",
                           recommendation=c["remediation"], limitations=(
                               ["Missing evidence; this is not proof of noncompliance."] if status == UNKNOWN else [])))
    return result


def rounded(value):
    if value is None:
        return None
    return float((Decimal(value.numerator) / Decimal(value.denominator)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP))


def scoring(policy, controls, effective, minimum=None):
    by_id = {c["id"]: c for c in controls}
    criteria = []
    applicable = assessed = 0
    earned = Fraction(0)
    for item in policy["criteria"]:
        states = [by_id[i]["status"] for i in item["controls"] if by_id[i]["status"] != NA]
        if not states:
            state, reason = NA, "All associated controls explicitly out of scope."
        elif FAIL in states:
            state, reason = FAIL, "At least one associated control is noncompliant; known failures are retained."
        elif UNKNOWN in states:
            state, reason = UNKNOWN, "At least one applicable associated control is unassessed."
        elif PART in states:
            state, reason = PART, "All assessed; at least one partially compliant."
        else:
            state, reason = OK, "All applicable associated controls compliant."
        weight = item["weight"]
        if state != NA:
            applicable += weight
            earned += weight * FACTORS[state]
            if UNKNOWN not in states:
                assessed += weight
        criteria.append(dict(id=item["id"], dimension=item["dimension"], weight=weight,
                             controls=item["controls"], status=state, reason=reason,
                             assessed=bool(states) and UNKNOWN not in states))
    score = 100 * earned / applicable if applicable else None
    coverage = Fraction(100 * assessed, applicable) if applicable else None
    threshold = max(Fraction(policy["thresholds"][effective]), Fraction(str(minimum or 0)))
    rubric = dict(score=rounded(score), coverage=rounded(coverage), applicable_weight=applicable,
                  assessed_weight=assessed, threshold=float(threshold), criteria=criteria)
    return rubric, score is not None and score >= threshold, coverage is not None and coverage >= 90


def stage_verdict(controls, fs, stage):
    ids = {c["id"] for c in controls if c["stage"] == stage}
    if any(f["control_id"] in ids and f["severity"] in ("blocker", "major")
           and not f["limitations"] for f in fs):
        return "failed"
    if any(c["id"] in ids and c["mandatory"] and c["status"] in (FAIL, PART)
           for c in controls):
        return "failed"
    if any(c["id"] in ids and c["mandatory"] and c["status"] == UNKNOWN for c in controls):
        return "inconclusive"
    return "passed"


def verdicts(policy, info, controls, fs, risk, review_info, score_ok, coverage_ok):
    structure = stage_verdict(controls, fs, "structure")
    design = stage_verdict(controls, fs, "design")
    gates = []
    def gate(ident, status, reason):
        gates.append(dict(id=ident, passed=status == "passed", status=status, reason=reason))
    agent = info["agent_verdict"]
    gate("safe_identity", "passed" if info.get("identity") else info.get("identity_failure", "inconclusive"), "Complete safe package identity required.")
    gate("agent_skills", agent, "External reference and local format result; not certification.")
    gate("structure", structure, "Applicable structural controls.")
    gate("design", design, "Applicable design controls.")
    gate("risk_resolved", "passed" if risk["resolved"] else "inconclusive", "All material risk dimensions must be evidenced.")
    gate("semantic_review", "passed" if review_info["status"] == "accepted" else "inconclusive", "Bound semantic review required.")
    gate("review_independence", "passed" if review_info["status"] == "accepted"
         and review_info.get("relationship") == "independent" else "inconclusive",
         "Reviewer must declare independence from authorship; declaration is not authenticated.")
    required = [c for c in controls if c["mandatory"] and c["status"] != NA]
    gate("mandatory_coverage", "passed" if all(c["status"] != UNKNOWN for c in required) else "inconclusive",
         "100% of applicable mandatory controls assessed.")
    gate("mandatory_compliance", "failed" if any(c["status"] in (FAIL, PART) for c in required)
         else "inconclusive" if any(c["status"] == UNKNOWN for c in required) else "passed",
         "Every applicable mandatory control fully compliant.")
    bad = [f for f in fs if f["severity"] in ("blocker", "major")]
    gate("findings", "failed" if any(not f["limitations"] for f in bad)
         else "inconclusive" if bad else "passed", "No unresolved Blocker or Major; no waivers.")
    gate("quality_coverage", "passed" if coverage_ok else "inconclusive", "At least 90% assessed weighted coverage.")
    gate("quality_score", "passed" if score_ok else "failed" if coverage_ok else "inconclusive",
         "Exact score must reach effective tier threshold before rounding.")
    state = "failed" if any(g["status"] == "failed" for g in gates) else (
        "inconclusive" if any(not g["passed"] for g in gates) else "passed")
    return dict(agent_skills=agent, structure=structure, design=design, **{'global': state}), gates
