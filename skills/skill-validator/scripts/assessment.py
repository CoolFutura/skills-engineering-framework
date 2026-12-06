"""Policy interpretation, evidence-bound review, deterministic score and gates."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import re

from contracts import canonical, sha, WorkBudget, WorkLimit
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
           "standard_plus", "design_needed", "critical", "sensitive_actions", "workflow_interface"}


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


def evidence_valid(items, inv, request, line_cache=None, budget=None):
    line_cache = {} if line_cache is None else line_cache
    budget = budget or WorkBudget()
    for item in items:
        budget.charge()
        loc = item["location"]
        if item["source"] == "package":
            if loc in inv.files or loc in inv.directories:
                continue
            match = re.fullmatch(r"(.+):([1-9][0-9]*)(?:-([1-9][0-9]*))?", loc)
            if not match or match[1] not in inv.files:
                return False
            try:
                path = match[1]
                if path not in line_cache:
                    raw = inv.files[path]
                    budget.charge(max(1, len(raw)//16), len(raw))
                    line_cache[path] = len(raw.decode("utf-8").splitlines())
                count = line_cache[path]
                start = int(match[2])
                end = int(match[3] or match[2])
            except WorkLimit:
                raise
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
            if loc in ("evidence_paths/design", "evidence_paths/evaluation") and loc.split("/")[1] in request.get("evidence_paths", {}):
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


def accept_review(review, schemas, inv, request, request_hash, policy_hash, policy, budget=None):
    info = dict(status="absent", reviewer=None, relationship=None, sha256=None, detail="No semantic review supplied.")
    if review is None:
        return None, info
    try:
        info["sha256"] = sha(canonical(review))
        schemas.require("semantic-review", review)
        if not review["reviewer"].strip() or review["reviewer"].startswith("REPLACE"):
            raise ValueError("Review template identity not replaced")
        if (inv is None or review["package_sha256"] != inv.sha256
                or review["request_sha256"] != request_hash or review["policy_sha256"] != policy_hash
                or review["contract_set_sha256"] != schemas.set_sha256):
            raise ValueError("Review is not bound to the exact candidate, request and policy.")
        known = {c["id"] for c in policy["controls"] if c["type"] in ("hybrid", "semantic")}
        if not set(review["assessments"]) <= known:
            raise ValueError("Review contains unknown or engine-owned control.")
        condition_ids = {c["id"] for c in policy["controls"] if c["condition"] != "always" and c["type"] != "lifecycle"}
        if not set(review["applicability"]) <= condition_ids:
            raise ValueError("Unknown or nonconditional applicability control.")
        cache, budget = {}, budget or WorkBudget()
        role_fact = review.get("role_confirmation")
        if role_fact and not evidence_valid(role_fact["evidence"], inv, request, cache, budget):
            raise ValueError("Role confirmation evidence not bound.")
        for fact in review["applicability"].values():
            if not evidence_valid(fact["evidence"], inv, request, cache, budget):
                raise ValueError("Applicability evidence not bound.")
        for assessment in review["assessments"].values():
            if assessment["status"] == NA:
                raise ValueError("Only engine-established inapplicability is accepted.")
            if not evidence_valid(assessment["evidence"], inv, request, cache, budget):
                raise ValueError("Review evidence points outside authorized inventory or context.")
        for fact in review["risk"].values():
            if (fact["trigger"] != "unknown" and not fact["evidence"]
                    or not evidence_valid(fact["evidence"], inv, request, cache, budget)):
                raise ValueError("Risk trigger requires valid located evidence.")
        info.update(status="accepted", reviewer=review["reviewer"], relationship=review["reviewer_relationship"],
                    detail="Review contract and evidence locations verified; reviewer relationship is asserted, not authenticated; semantic truth not independently proved.")
        return review, info
    except WorkLimit:
        info.update(status="rejected", detail="Aggregate evidence work budget exhausted; judgments not assessed.")
        return None, info
    except (ValueError, TypeError, KeyError, OverflowError):
        info.update(status="rejected", detail="Review schema, binding, ownership or evidence locations invalid; judgments not used.")
        return None, info


def classify(policy, manifest, review):
    declared = manifest["criticality"] if manifest else None
    tier = TIERS.index(declared) if declared in TIERS else 0
    minimum = 0
    resolved = True
    rationale, evidence, triggers = [], [], {}
    supported = []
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
            supported.append((dimension, level, fact))
    effective = TIERS[max(tier, minimum) if resolved else 2]
    if declared is None:
        assessment = unknown("No validated declared risk tier.")
    elif tier < minimum:
        decisive = [(dimension, fact) for dimension, level, fact in supported if level == minimum]
        primary = [ev("manifest.yaml", "Declared tier " + declared + " is below " + TIERS[minimum] + ".")]
        # Keep at least one source for every tied decisive dimension before
        # adding further examples; unrelated lower-tier facts are not defect evidence.
        decisive_evidence = primary + [fact["evidence"][0] for _,fact in decisive]
        decisive_evidence += [e for _,fact in decisive for e in fact["evidence"][1:]]
        assessment = outcome(FAIL, "Declared tier " + declared + " is below " + TIERS[minimum] +
                             " triggered by " + ", ".join(d for d,_ in decisive) + ".",
                             decisive_evidence, "underdeclared_risk")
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


# These trigger values explicitly describe consequential actions, unlike
# business consequence, data sensitivity, bounded delegation or exposure
# alone. The six-dimensional tier calculation is independent of this routing.
ACTION_TRIGGERS = {
    "external_effects": "external_communication_or_material_external_write",
    "reversibility": "irreversible_or_costly_recovery",
    "autonomy": "unsupervised_consequential_action",
}


def sensitive_action_dimensions(risk):
    return [k for k, v in ACTION_TRIGGERS.items() if risk["triggers"].get(k) == v]


def document_path(item, info):
    """Only an already validated evidence locator into a hashed regular file."""
    if item["source"] != "package":
        return None
    loc = item["location"]
    paths = info.get("file_paths", frozenset())
    if loc in paths:
        return loc
    match = re.fullmatch(r"(.+):([1-9][0-9]*)(?:-([1-9][0-9]*))?", loc)
    return match[1] if match and match[1] in paths else None


def action_scope_evidence(items, info):
    # Role labels, a catalog entry, or directory ancestry alone cannot
    # substantiate the candidate's actual action scope. Context notes can
    # carry separately supplied scoped authorization/environment facts.
    return [e for e in items if document_path(e, info) is not None or
            (e["source"] == "context" and re.fullmatch(r"context_notes/(0|[1-9][0-9]*)", e["location"]))]


def applicability_signal(control, info, risk, role):
    """Positive signals establish obligations, negative signals do not waive them."""
    condition = control["condition"]
    if condition.startswith("lifecycle:"):
        return "routed", "Routed to " + condition.split(":", 1)[1] + "; outside static scope."
    if condition == "always":
        return True, "Applies to every candidate."
    if condition in ROLE_CONDITIONS:
        if role is None:
            return None, "Candidate role unresolved."
        return role in ROLE_CONDITIONS[condition], "Declared/requested role: " + role + "; review actual responsibilities."
    if condition == "workflow_interface":
        return role == "workflow" if role else None, "Workflow-facing obligations depend on actual interfaces, not role alone."
    if condition == "has_scripts":
        return info.get("has_scripts"), "Executable resource inventory is a positive signal, not proof of no need."
    if condition in ("has_shared_resources", "has_shared_schemas"):
        manifest = info.get("manifest")
        if manifest is None:
            return True if (info.get("has_schema_files") or info.get("has_declared_schema")
                            or condition == "has_shared_resources" and info.get("has_declared_resources")) else None, "Resource declarations unavailable; positive inventory/declaration signals retained."
        items = manifest["shared_resources"]
        yes = (any(x["kind"] == "schema" for x in items) if condition == "has_shared_schemas"
               else bool(items)) or info.get("has_schema_files", False)
        return yes, "Declared or present resources are positive signals; need is independently reviewed."
    if condition in ("standard_plus", "design_needed", "critical"):
        floor = 2 if condition == "critical" else 1
        if TIERS.index(risk["known_minimum"]) >= floor:
            return True, "Declared or evidenced risk tier requires control."
        if condition == "design_needed" and info.get("has_design"):
            return True, "Design evidence declared or supplied independently of validity."
        if not risk["resolved"]:
            return None, "Risk unresolved: conservative controls required, applicability not established."
        return False, "Resolved lower tier; review any additional design need."
    if condition == "sensitive_actions":
        if sensitive_action_dimensions(risk):
            return True, "Evidenced risk trigger explicitly describes a consequential action."
        if not risk["resolved"]:
            return None, "Material risk unresolved; retain conservative simulation precautions and assess actual action scope."
        return False, "Risk tier alone does not establish a sensitive action; independent scope evidence is required."
    raise ValueError("Unknown applicability condition")


def applies(control, info, risk, role, review=None):
    signal, reason = applicability_signal(control, info, risk, role)
    if signal == "routed":
        return "routed", reason, []
    if control["condition"] == "always":
        return "applicable", reason, []
    review = review or {}
    fact = review.get("applicability", {}).get(control["id"], {})
    assessment = review.get("assessments", {}).get(control["id"], {})
    evidence = fact.get("evidence", [])
    adverse = assessment.get("status") in (FAIL, PART)
    # RSK-006 requires actual action evidence, not a proxy such as the tier.
    # An explicit consequential-action trigger or adverse assessment is
    # positive evidence and cannot be waived by a conflicting exclusion.
    if control["condition"] == "sensitive_actions":
        scoped = action_scope_evidence(evidence, info)
        direct = [e for k in sensitive_action_dimensions(risk)
                  for e in review.get("risk", {}).get(k, {}).get("evidence", [])]
        if adverse:
            return "applicable", "Reviewer identified an actual applicable defect; " + reason, (assessment.get("evidence", []) + direct + scoped)[:64]
        if signal is True:
            return "applicable", reason, (direct + scoped)[:64]
        if fact.get("decision") == "required" and scoped:
            return "applicable", "Located action evidence establishes need: " + fact["reason"], scoped[:64]
        if (signal is False and fact.get("decision") == "not_required" and scoped
                and review.get("reviewer_relationship") == "independent"):
            return "not_applicable", "Independent located review excludes sensitive actions: " + fact["reason"], scoped[:64]
        return "unresolved", reason + " No sufficient located action-scope decision; do not waive simulation precautions.", scoped[:64]
    # Required or adverse independent evidence cannot be erased by a narrower
    # manifest, role, or inventory. Neither can a negative judgment erase a
    # known positive signal.
    if adverse:
        return "applicable", "Reviewer identified an applicable defect; " + reason, (assessment.get("evidence", []) + evidence)[:64]
    if signal is True or fact.get("decision") == "required":
        return "applicable", reason + (" Independent evidence establishes need: " + fact["reason"] if fact.get("decision") == "required" else ""), evidence
    if signal is None:
        return "unresolved", reason, evidence
    # Negative applicability must be explicitly evidenced and agree with all
    # available signals. Only a declared independent review may exclude.
    role_fact = review.get("role_confirmation") or {}
    role_confirmed = (role_fact.get("role") == role and role is not None and bool(role_fact.get("evidence")))
    role_sensitive = control["condition"] in ROLE_CONDITIONS or control["condition"] == "workflow_interface"
    if (fact.get("decision") == "not_required" and evidence and
            review.get("reviewer_relationship") == "independent" and (not role_sensitive or role_confirmed)):
        return "not_applicable", "Independent scoped evidence supports no obligation: " + fact["reason"], evidence
    return "unresolved", reason + " No supported non-applicability decision.", evidence


def combine(local, semantic):
    states = {local["status"], semantic["status"]}
    # A known shortfall never disappears when the other leg is unknown.
    status = FAIL if FAIL in states else PART if PART in states else UNKNOWN if UNKNOWN in states else OK
    result = outcome(status, "Engine: " + local["reason"] + " | Review: " + semantic["reason"],
                     local["evidence"] + semantic["evidence"])
    result["assessment_complete"] = UNKNOWN not in states
    return result


def observation(value, origin):
    result = dict(origin=origin, status=value["status"], code=value.get("code") or (
        "semantic_defect" if value["status"] in (FAIL, PART) else
        "semantic_unassessed" if value["status"] == UNKNOWN else "semantic_verified"),
        reason=value["reason"][:4096], evidence=value["evidence"][:64])
    for key in ("diagnostic_count","omitted_count","remediation"):
        if key in value:
            result[key] = value[key]
    return result


def leg_observations(value, origin):
    return [observation(item, origin) for item in value.get("parts", [value])]


def evaluate(policy, info, risk, risk_result, request, review):
    role, consistent = role_of(info.get("manifest"), request)
    role_fact = (review or {}).get("role_confirmation") or {}
    confirmed = role_fact.get("role")
    conflict_evidence = []
    if not consistent:
        conflict_evidence = [ev("role", "Requested role conflicts with validated manifest.", "context"),
                             ev("manifest.yaml", "Manifest declares a different role.")]
    if confirmed and role and confirmed != role:
        consistent = False
        conflict_evidence.extend(role_fact.get("evidence", []))
        conflict_evidence.append(ev("manifest.yaml", "Manifest-derived role differs from reviewer confirmation.")
                                 if request["role"] == "unknown" else
                                 ev("role", "Requested role differs from reviewer confirmation.", "context"))
    decisions = dict(info.get("checks", {}))
    decisions["V-SEF-RSK-001"] = risk_result
    results = []
    for c in policy["controls"]:
        ident = c["id"]
        app, why, app_evidence = applies(c, info, risk, role, review)
        assessment = (review or {}).get("assessments", {}).get(ident)
        local = decisions.get(ident, unknown("No safe deterministic result available."))
        sem = assessment or unknown("No located semantic assessment supplied.", code="semantic_unassessed")
        if not consistent and ident == "V-SEF-QUA-001":
            local = unknown("Role evidence conflicts; clarify context without discarding independent qualification observations.",
                            conflict_evidence, "invalid_context")
            result, source = combine(local, sem), "combined"
            obs = leg_observations(local, "engine") + leg_observations(sem, "reviewer")
        elif app in ("routed", "not_applicable"):
            result, source = outcome(NA, why, app_evidence), "routing"
            obs = [observation(result, "routing")]
        elif app == "unresolved":
            result, source = unknown(why, app_evidence, "applicability_unresolved"), "routing"
            obs = [observation(result, "routing")]
        elif c["type"] == "deterministic":
            result, source, obs = local, "engine", leg_observations(local, "engine")
            if ident == "V-SEF-RSK-001" and not risk["resolved"] and local["status"] in (FAIL, PART):
                obs.append(observation(unknown("Other material risk triggers remain unresolved.",
                                               code="risk_unresolved"), "engine"))
        elif c["type"] == "semantic":
            result, source, obs = sem, "reviewer", leg_observations(sem, "reviewer")
        elif c["type"] == "hybrid":
            # Once evidence establishes a resource obligation, an explicit
            # empty declaration is a known missing pin, not a waived check.
            if ident == "V-SEF-RSK-005" and sem["status"] == OK:
                selected_cases = info.get("evaluation_path")
                if not selected_cases or not any(document_path(e, info) == selected_cases for e in sem["evidence"]):
                    # A general design citation or label is not located
                    # evidence of the proposed assertions. Preserve any
                    # independent adverse judgment in the other branches.
                    sem = unknown("Positive Critical coverage assessment must cite the selected hashed case collection and its actual assertions.",
                                  code="critical_coverage_unassessed")
            if ident == "V-SEF-RSK-004" and risk["resolved"] and risk["effective"] == "basic" and not info.get("has_design"):
                # Directory ancestry does not locate the inline design.
                located = [e for e in sem["evidence"] if document_path(e, info) is not None]
                if assessment and sem["status"] != UNKNOWN and located:
                    local = outcome(OK, "Basic requires adequate detail, not a separate typed document; located inline evidence will be judged semantically.", located, "basic_inline_evidence")
                else:
                    local = unknown("Basic design detail requires located independent assessment; separate document absence is not a defect.", code="basic_detail_unassessed")
            if local.get("code") == "no_resource_declaration":
                local = outcome(FAIL, "Applicable shared resource obligation has no declared pin.",
                                local["evidence"], "missing_resource_pin")
            result, source = combine(local, sem), "combined"
            obs = leg_observations(local, "engine") + leg_observations(sem, "reviewer")
        else:
            raise ValueError("Lifecycle control was not routed")
        complete = all(x["status"] != UNKNOWN for x in obs)
        defect = "full" if any(x["status"] == FAIL for x in obs) else (
            "partial" if any(x["status"] == PART for x in obs) else "none")
        for item in obs:
            item["recommendation"] = observation_repair(item, c)
        results.append(dict(id=ident, rule_ids=c["rule_ids"], type=c["type"], stage=c["stage"],
                            mandatory=c["mandatory"], non_derogable=c["non_derogable"],
                            status=result["status"], reason=result["reason"][:4096],
                            evidence=result["evidence"][:64], remediation=(
                                assessment.get("remediation", c["remediation"]) if assessment else c["remediation"]),
                            source=source, applicability=app, applicability_evidence=app_evidence[:64],
                            assessment_complete=complete, known_defect=defect, observations=obs))
    return results


REPAIR_BY_CODE = {
    "dependency_incomplete": "Supply authorized catalog/dependency availability evidence and rerun the affected graph checks.",
    "invalid_context": "Correct or clarify the caller-provided context before repeating the assessment.",
    "applicability_unresolved": "Establish the actual need and scope with located independent evidence.",
    "record_encoding_unsupported": "Provide a supported readable representation of the indicated record; do not edit unrelated records.",
    "handoff_dependencies_unavailable": "Provide validated manifest dependency evidence; do not assume the handoff mismatches.",
    "handoff_metadata_unavailable": "Provide readable discovery identity metadata and repeat this comparison.",
    "handoff_content_mismatch": "Regenerate the handoff for the exact intended candidate or select the correct candidate.",
    "handoff_metadata_mismatch": "Reconcile the asserted handoff field with the observed candidate metadata.",
    "handoff_dependencies_mismatch": "Reconcile handoff dependencies with the actual manifest.",
    "underdeclared_risk": "Raise the declared tier to the supported minimum, or substantiate a narrower risk with evidence.",
    "risk_unresolved": "Resolve the remaining material risk dimensions with located evidence.",
    "critical_risk_analysis_missing": "Complete the formal risk analysis and failure consequences in the selected design evidence.",
    "critical_permissions_missing": "Specify explicit permissions in the selected design evidence.",
    "critical_approval_missing": "Obtain and record explicit design-boundary approval; do not invent approval.",
    "critical_proposed_cases_missing": "Add the missing mandatory base case categories to the selected evaluation evidence.",
    "critical_coverage_unassessed": "Independently assess the proposed behavioral and security assertions against actual risks; cite the selected hashed case document and case IDs.",
    "basic_detail_unassessed": "Locate sufficient Basic design detail in the procedure or another hashed document; review adequacy.",
    "reference_scan_incomplete": "Provide supported readable Markdown or repeat reference inspection under supported scan limits; do not discard observed defects.",
    "version_evidence_unavailable": "Recover the missing comparable version evidence; do not infer a mismatch.",
    "metadata_agreement_unavailable": "Recover comparable discovery metadata before checking agreement.",
    "required_case_category_missing": "Add the missing proposed case category to the selected evaluation collection.",
    "case_fields_invalid": "Correct the indicated assertion-contract fields without changing unrelated case categories.",
    "case_fields_unavailable": "Provide supported case assertion evidence and repeat inspection.",
    "case_categories_unavailable": "Recover the selected case collection or complete its supported inspection.",
    "reference_unavailable": "Provide a trusted supported pinned reference executable or retain an inconclusive format verdict.",
    "missing_required_file": "Provide the indicated required artifact in the next candidate.",
    "missing_required_evidence": "Supply the required evidence at an authorized hashed location.",
    "evidence_location_unresolved": "Clarify the evidence path or representation; do not follow external content.",
    "version_record_invalid": "Provide a valid dated version record in the changelog.",
    "maintenance_record_missing": "Provide the indicated initial record or incident tracker; do not invent history.",
}


def observation_repair(obs, config):
    if obs["status"] in (OK, NA):
        return "No correction required for this observation."
    if obs["origin"] == "reviewer" and obs["status"] in (FAIL, PART) and obs.get("remediation"):
        return obs["remediation"]
    if obs["code"] in REPAIR_BY_CODE:
        return REPAIR_BY_CODE[obs["code"]]
    if obs["status"] == UNKNOWN:
        return ("Complete independent review of this control with located evidence." if obs["origin"] == "reviewer"
                else "Supply or recover evidence for this unassessed proposition and repeat the check.")
    return config["remediation"]


def findings(policy, rules, controls):
    mapping = {c["id"]: c for c in policy["controls"]}
    result = []
    for c in controls:
        rule = rules[c["rule_ids"][0]]
        config = mapping[c["id"]]
        for obs in c["observations"]:
            status = obs["status"]
            if status in (OK, NA):
                continue
            kind = "evidence_gap" if status == UNKNOWN else "defect"
            severity = config["severity"][status]
            severity_reason = "Policy severity for " + status + "; requirement strength assessed separately."
            override = config.get("severity_overrides", {}).get(obs["code"])
            if override and kind == "defect":
                severity, severity_reason = override["severity"], override["reason"]
            evidence = obs["evidence"]
            result.append(dict(control_id=c["id"], rule_ids=c["rule_ids"], severity=severity,
                               normative_strength=rule["strength"],
                               location=evidence[0]["location"] if evidence else "unavailable",
                               evidence=evidence, problem=obs["reason"], severity_reason=severity_reason,
                               recommendation=obs.get("recommendation") or observation_repair(obs, config), kind=kind, origin=obs["origin"],
                               observation_code=obs["code"], limitations=(
                                   ["Missing evidence; this is not proof of noncompliance."] if kind == "evidence_gap"
                                   else ["Other observation(s) remain unassessed."] if not c["assessment_complete"] else [])))
    return result


def is_complete(c):
    # Fallback supports simple arithmetic-only fixture inputs.
    return c.get("assessment_complete", c["status"] != UNKNOWN)


def mandatory_summary(controls):
    required = [c for c in controls if c["mandatory"] and c["status"] != NA]
    return dict(applicable=len(required), assessed=sum(is_complete(c) for c in required),
                compliant=sum(c["status"] == OK and is_complete(c) for c in required),
                unresolved_applicability=sum(c.get("applicability") == "unresolved" for c in required))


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
        relevant = [by_id[i] for i in item["controls"] if by_id[i]["status"] != NA]
        states = [c["status"] for c in relevant]
        complete = bool(relevant) and all(is_complete(c) for c in relevant)
        if not states:
            state, reason = NA, "All associated controls explicitly out of scope."
        elif FAIL in states:
            state, reason = FAIL, "At least one associated control is noncompliant; known failures are retained."
        elif PART in states:
            state, reason = PART, "At least one known partial defect."
        elif UNKNOWN in states:
            state, reason = UNKNOWN, "At least one applicable associated control is unassessed."
        else:
            state, reason = OK, "All applicable associated controls compliant."
        weight = item["weight"]
        if state != NA:
            applicable += weight
            # Incomplete criteria earn zero even when a partial defect is known.
            if complete:
                earned += weight * FACTORS[state]
                assessed += weight
            else:
                reason += " Incomplete assessment; zero credit and no coverage."
        criteria.append(dict(id=item["id"], dimension=item["dimension"], weight=weight,
                             controls=item["controls"], status=state, reason=reason,
                             assessed=complete))
    score = 100 * earned / applicable if applicable else None
    coverage = Fraction(100 * assessed, applicable) if applicable else None
    threshold = max(Fraction(policy["thresholds"][effective]), Fraction(str(minimum or 0)))
    rubric = dict(score=rounded(score), coverage=rounded(coverage), applicable_weight=applicable,
                  assessed_weight=assessed, threshold=float(threshold), criteria=criteria)
    return rubric, score is not None and score >= threshold, coverage is not None and coverage >= 90


def defect_finding(f):
    return f.get("kind", "evidence_gap" if f.get("limitations") else "defect") == "defect"


def stage_verdict(controls, fs, stage):
    ids = {c["id"] for c in controls if c["stage"] == stage}
    if any(f["control_id"] in ids and f["severity"] in ("blocker", "major")
           and defect_finding(f) for f in fs):
        return "failed"
    if any(c["id"] in ids and c["mandatory"] and c["status"] in (FAIL, PART)
           for c in controls):
        return "failed"
    if any(c["id"] in ids and c["mandatory"] and c["status"] != NA and not is_complete(c) for c in controls):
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
    summary = mandatory_summary(controls)
    gate("mandatory_coverage", "passed" if all(is_complete(c) for c in required) else "inconclusive",
         f"Required: 100% of applicable mandatory controls assessed. Observed: {summary['assessed']}/{summary['applicable']}.")
    gate("mandatory_compliance", "failed" if any(c["status"] in (FAIL, PART) for c in required)
         else "inconclusive" if any(not is_complete(c) for c in required) else "passed",
         f"Required: every applicable mandatory control fully compliant. Observed: {summary['compliant']}/{summary['applicable']}.")
    bad = [f for f in fs if f["severity"] in ("blocker", "major")]
    gate("findings", "failed" if any(defect_finding(f) for f in bad)
         else "inconclusive" if bad else "passed", "No unresolved Blocker or Major; no waivers.")
    gate("quality_coverage", "passed" if coverage_ok else "inconclusive", "At least 90% assessed weighted coverage.")
    gate("quality_score", "passed" if score_ok else "failed" if coverage_ok else "inconclusive",
         "Exact score must reach effective tier threshold before rounding.")
    state = "failed" if any(g["status"] == "failed" for g in gates) else (
        "inconclusive" if any(not g["passed"] for g in gates) else "passed")
    return dict(agent_skills=agent, structure=structure, design=design, **{'global': state}), gates
