"""Deterministic checks over immutable in-memory package bytes."""
import hashlib
import os
from pathlib import Path
import posixpath
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

from contracts import frontmatter, parse_data, valid_version, UnsupportedData, WorkBudget, WorkLimit
from datetime import date
from jsonschema import Draft202012Validator
import unicodedata

OK = "compliant"
PART = "partially_compliant"
FAIL = "non_compliant"
UNKNOWN = "not_assessed"
NA = "not_applicable"


def ev(location, detail, source="package"):
    return dict(source=source, location=location[:1024], detail=detail[:2048])


def outcome(status, reason, evidence=(), code=None):
    return dict(status=status, reason=reason[:4096], evidence=list(evidence)[:64],
                code=code or {OK:"verified", PART:"partial_defect", FAIL:"defect",
                              UNKNOWN:"unavailable", NA:"out_of_scope"}[status])


def check(condition, reason, location, code=None, source="package"):
    return outcome(OK if condition else FAIL, reason, [ev(location, reason, source)],
                   code if not condition else "verified")


def unknown(reason, evidence=(), code="unavailable"):
    return outcome(UNKNOWN, reason, evidence, code)


def composite(parts, reason):
    """Retain independently observable propositions, including known defects."""
    states = {p["status"] for p in parts}
    status = FAIL if FAIL in states else PART if PART in states else UNKNOWN if UNKNOWN in states else OK
    ordered = sorted(parts, key=lambda p: {FAIL:0, PART:1, UNKNOWN:2, OK:3}[p["status"]])
    result = outcome(status, reason, [e for p in ordered for e in p["evidence"]])
    result["parts"] = parts
    return result


def reference_result(inv, executable=None):
    """Only caller-selected trusted installed executable; run on isolated bytes."""
    result = dict(status="unavailable", detail="No authorized trusted skills-ref executable selected.",
                  executable_sha256=None, returncode=None)
    if not executable:
        return result
    # Never execute a reference process for inputs already rejected by the safe parser.
    try:
        tool = Path(executable)
        if not tool.is_absolute():
            raise ValueError("Use an absolute trusted executable path")
        tool = tool.resolve(strict=True)
        if tool.is_relative_to(inv.root) or not tool.is_file() or not os.access(tool, os.X_OK):
            raise ValueError("Reference tool is not a trusted external executable")
        result["executable_sha256"] = hashlib.sha256(tool.read_bytes()).hexdigest()
        # Copy only discovery metadata. No candidate code or environment is loaded.
        temp_root = Path("/tmp").resolve(strict=True)
        if temp_root.is_relative_to(inv.root.resolve()):
            raise ValueError("Temporary directory is inside inspected package")
        with tempfile.TemporaryDirectory(prefix="sef-reference-", dir=temp_root) as temp:
            target = Path(temp) / inv.root.name
            target.mkdir()
            if "SKILL.md" in inv.files:
                (target / "SKILL.md").write_bytes(inv.files["SKILL.md"])
            proc = subprocess.run([str(tool), "validate", str(target)], cwd=temp,
                                  env={"PATH": str(tool.parent) + os.pathsep + os.defpath,
                                       "HOME": temp, "LANG": "C.UTF-8",
                                       "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1"},
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, timeout=30, check=False)
        result["returncode"] = proc.returncode
        result["status"] = "passed" if proc.returncode == 0 else (
            "failed" if proc.returncode == 1 else "inconclusive")
        result["detail"] = "Caller-selected trusted reference validator executed on isolated discovery metadata; exit code and executable digest recorded. Source revision must be verified by caller."
    except (OSError, ValueError, subprocess.TimeoutExpired):
        result["status"] = "inconclusive"
        result["detail"] = "Trusted reference invocation could not be completed."
    return result


def required_metadata(data, name):
    """External required fields only; optional fields cannot contaminate them."""
    errors = []
    n = data.get("name")
    if (not isinstance(n, str) or not 1 <= len(n) <= 64 or n != name
            or n.startswith("-") or n.endswith("-") or "--" in n
            or n != n.lower() or any(not (c == "-" or c.isalnum()) for c in n)):
        errors.append("Invalid external name or directory mismatch")
    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
        errors.append("Invalid description")
    return errors


def optional_metadata(data):
    errors = []
    for key in ("license", "allowed-tools", "compatibility"):
        if key in data and not isinstance(data[key], str):
            errors.append("Invalid " + key)
    if "compatibility" in data and isinstance(data["compatibility"], str):
        if not 1 <= len(data["compatibility"]) <= 500:
            errors.append("Invalid compatibility length")
    if "metadata" in data and (not isinstance(data["metadata"], dict) or
            any(not isinstance(k, str) or not isinstance(v, str)
                for k, v in data["metadata"].items())):
        errors.append("Metadata must map strings to strings")
    return errors


def external_metadata(data, name):
    if not isinstance(data, dict):
        return ["Missing or invalid frontmatter"]
    permitted = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    return (required_metadata(data, name) + optional_metadata(data) +
            (["Unsupported external frontmatter field"] if set(data) - permitted else []))


MAX_LINK_EXAMPLES = 8  # per diagnostic class; scanning is bounded separately


def links(inv, required_paths=(), budget=None):
    """Check literal inline Markdown links, excluding fenced examples."""
    defects = {}
    complete = True
    unscanned = []
    def gap(path, detail):
        if len(unscanned) < MAX_LINK_EXAMPLES:
            unscanned.append(ev(path, detail))
    required_paths = set(required_paths)
    def issue(path, location, detail, code=None):
        # Separate the bounded evidence sample from the total observed count.
        kind = code or ("procedure_reference_missing" if path == "SKILL.md" else "ancillary_reference_missing")
        group = defects.setdefault(kind, dict(count=0, evidence=[]))
        group["count"] += 1
        if len(group["evidence"]) < max(1, MAX_LINK_EXAMPLES):
            group["evidence"].append(ev(location, detail))
    for path, raw in sorted(inv.files.items()):
        if not path.endswith(".md"):
            continue
        if budget:
            try:
                budget.charge(max(1, len(raw)//16), len(raw))
            except WorkLimit:
                gap(path, "Work budget prevents scanning this and remaining Markdown files.")
                return defects, False, unscanned
        try:
            text = raw.decode("utf-8")
        except UnicodeError:
            complete = False
            gap(path, "Markdown encoding unsupported; literal references not scanned.")
            continue
        fence = None
        for line_no, line in enumerate(text.splitlines(), 1):
            if budget:
                try:
                    budget.charge()
                except WorkLimit:
                    gap(f"{path}:{line_no}", "Work budget prevents further literal reference scanning.")
                    return defects, False, unscanned
            if len(line) > 8192:
                complete = False
                gap(f"{path}:{line_no}", "Line exceeds supported literal-link scan length.")
                continue  # Bound supported literal-link scanning; do not claim coverage.
            marker = re.match(r"^\s*(\x60{3,}|~{3,})", line)
            if marker:
                mark = marker[1]
                if fence is None:
                    fence = mark
                elif mark[0] == fence[0] and len(mark) >= len(fence):
                    fence = None
                continue
            if fence:
                continue
            line = re.sub(r"\x60[^\x60]*\x60", "", line)
            for match in re.finditer(r"\[[^\[\]\n]+\]\(([^)\n]+)\)", line):
                if budget:
                    try:
                        budget.charge()
                    except WorkLimit:
                        gap(f"{path}:{line_no}", "Work budget prevents further literal reference scanning.")
                        return defects, False, unscanned
                target = match.group(1).strip()
                if target.startswith("<") and ">" in target:
                    target = target[1:target.index(">")]
                else:
                    target = target.split(' "', 1)[0].split(" '", 1)[0]
                loc = f"{path}:{line_no}"
                try:
                    parsed = urlsplit(target)
                    if parsed.scheme in ("http", "https", "mailto") or (not parsed.path and not parsed.netloc):
                        continue
                    if parsed.scheme or parsed.netloc:
                        issue(path, loc, "Unsupported local reference scheme", "escaping_reference")
                        continue
                    rel = unquote(parsed.path, errors="strict")
                    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), rel))
                    if (rel.startswith("/") or "\\" in rel or resolved in (".", "..")
                            or resolved.startswith("../")):
                        issue(path, loc, "Escaping literal Markdown link", "escaping_reference")
                    elif resolved not in inv.files and resolved not in inv.directories:
                        issue(path, loc, "Unresolved literal Markdown link",
                              "required_reference_missing" if resolved in required_paths else None)
                except (ValueError, UnicodeError):
                    issue(path, loc, "Malformed literal Markdown link")
    return defects, complete, unscanned


def dependencies(manifest, request, identity, budget=None):
    """Walk exact-version graph from the root; optional absence is distinct."""
    if not manifest:
        return unknown("Validated dependency declarations unavailable."), unknown("Package identity/declarations unavailable.")
    catalog = request.get("catalog")
    entries, ambiguous = {}, set()
    for entry in catalog["entries"] if catalog else []:
        key = (entry["name"], entry["version"])
        if key in entries:
            ambiguous.add(key)
        entries[key] = entry
    for key in ambiguous:
        del entries[key]
    complete = bool(catalog and catalog["complete"])
    root = (manifest["name"], manifest["version"])
    collision = root in entries and entries[root]["sha256"] != identity["sha256"]
    owners = {(e["name"], e["version"]): ("catalog/entries/" + str(n), "context")
              for n, e in enumerate(catalog["entries"] if catalog else [])}
    owners[root] = ("manifest.yaml", "package")
    def edge(key, detail):
        location, source = owners[key]
        return ev(location, detail, source)
    entries[root] = manifest
    seen, visiting = set(), set()
    missing, invalid, partial = [], [], []
    context_gaps = ([ev("catalog", "Duplicate catalog identity; ambiguous entries excluded from graph resolution.", "context")] if ambiguous else [])
    resolved_versions = {}
    stack = [(root, False, root)]
    steps = 0
    while stack:
        steps += 1
        try:
            if budget:
                budget.charge()
        except WorkLimit:
            partial.append(ev("catalog" if catalog else "manifest.yaml", "Dependency graph work budget exhausted.", "context" if catalog else "package"))
            break
        if steps > 100000:
            partial.append(ev("catalog" if catalog else "manifest.yaml", "Dependency traversal cap exceeded.", "context" if catalog else "package"))
            break
        key, leaving, via = stack.pop()
        if leaving:
            visiting.discard(key)
            seen.add(key)
            continue
        if key in visiting:
            invalid.append(edge(via, "Reachable dependency cycle"))
            continue
        if key in seen:
            continue
        visiting.add(key)
        if key[0] in resolved_versions and resolved_versions[key[0]] != key[1]:
            invalid.append(edge(via, "Competing transitive versions for a reachable skill"))
        resolved_versions[key[0]] = key[1]
        stack.append((key, True, via))
        ds = entries[key]["dependencies"]
        keys = [(d["name"], d["version"]) for d in ds]
        if len(set(keys)) != len(keys) or len({k[0] for k in keys}) != len(keys):
            invalid.append(edge(key, "Duplicate or competing direct dependency declarations"))
        if budget:
            try:
                budget.charge(len(ds))
            except WorkLimit:
                partial.append(edge(key, "Dependency edge budget exhausted."))
                break
        for d in reversed(ds):
            child = (d["name"], d["version"])
            if child in entries:
                stack.append((child, False, key))
            elif child in ambiguous:
                partial.append(edge(key, "Dependency points to an ambiguous catalog identity."))
            elif d["required"]:
                (missing if complete else partial).append(edge(key, "Required dependency unresolved"))
            elif not complete:
                partial.append(edge(key, "Optional dependency availability unknown"))
    if invalid or missing:
        deps = outcome(FAIL, "Known reachable dependency defects.", invalid + missing, "dependency_defect")
        if partial:
            deps["parts"] = [dict(deps), unknown("Other reachable dependency evidence incomplete.", partial, "dependency_incomplete")]
    elif partial:
        deps = unknown("Incomplete catalog or work budget prevents complete reachable dependency resolution.", partial, "dependency_incomplete")
    else:
        deps = check(True, "All declared reachable edges resolve or optional absence has a declared fallback; no reachable cycle in scope.", "manifest.yaml")
    if context_gaps:
        context_gap = unknown("Duplicate catalog identity; correct the ambiguous caller context.", context_gaps, "invalid_context")
        deps = composite(deps.get("parts", [deps]) + [context_gap], "Reachable dependency observations and catalog ambiguity assessed separately.")
    if collision:
        overlap = check(False, "Same name/version has a different digest in catalog.", "catalog", "catalog_identity_conflict", "context")
        if context_gaps:
            overlap = composite([overlap, context_gap], "Known identity conflict and other catalog ambiguity.")
    elif context_gaps:
        overlap = context_gap
    elif not complete:
        located = ([ev("catalog", "Accessible catalog entries examined: " + str(len(catalog["entries"])) +
                       "; declared scope incomplete. No conflicting root identity observed among unambiguous entries; other packages and semantic overlap remain pending.", "context")]
                   if catalog is not None else [])
        overlap = unknown("Complete catalog scope unavailable; conflict absence cannot be established.", located)
    else:
        overlap = outcome(OK, "No conflicting exact name/version digest in declared scope; semantic overlap still requires review.",
                          [ev("catalog", "Declared scope checked: " + catalog.get("scope", "unspecified"), "context")])
    return deps, overlap


def inspect(inv, schemas, request, trusted_snapshot, executable=None, budget=None):
    files = inv.files
    budget = budget or WorkBudget()
    checks, limitations = {}, []
    def put(key, value):
        checks["V-SEF-" + key] = value
    data, body, offset = None, "", 0
    parse_state = "valid"
    try:
        data, body, offset = frontmatter(files["SKILL.md"], budget)
    except (UnsupportedData, UnicodeError):
        parse_state = "unsupported"
    except (KeyError, ValueError):
        parse_state = "invalid"
    delimiter_defect = False
    if "SKILL.md" in files and parse_state == "invalid":
        # A readable missing/unclosed delimiter is a known format defect,
        # independent of whether the optional external process was invoked.
        try:
            discovery_lines = files["SKILL.md"].decode("utf-8").splitlines()
            delimiter_defect = not discovery_lines or discovery_lines[0] != "---" or "---" not in discovery_lines[1:]
        except UnicodeError:
            pass
    external = external_metadata(data, inv.root.name) if data is not None else []
    official = reference_result(inv, executable) if data is not None else dict(
        status="unavailable", detail="Reference check not run on discovery rejected by the safe parser.",
        executable_sha256=None, returncode=None)
    if parse_state != "valid":
        # The safe local profile can reject representations that the external
        # parser may accept. No official check was executed in that case.
        missing = "SKILL.md" not in files
        if missing:
            put("FMT-001", check(False, "Required SKILL.md missing.", "SKILL.md", "missing_required_file"))
            agent_verdict = "failed"
        elif delimiter_defect:
            put("FMT-001", check(False, "Required discovery frontmatter delimiter missing or unclosed.", "SKILL.md", "external_format_invalid"))
            agent_verdict = "failed"
        else:
            put("FMT-001", unknown("External format not established by the safe local parser.",
                                   [ev("SKILL.md", "Reference check not run.")],
                                   "unsupported_format" if parse_state == "unsupported" else "external_unverified"))
            agent_verdict = "inconclusive"
    elif external or official["status"] == "failed":
        put("FMT-001", check(False, "; ".join(external) or "Reference validator rejected metadata.",
                             "SKILL.md", "external_format_invalid"))
        agent_verdict = "failed"
    elif official["status"] != "passed":
        put("FMT-001", unknown("Local external-format subset passed; official check unavailable or inconclusive.",
                               [ev("SKILL.md", "Local field checks passed.")], "reference_unavailable"))
        agent_verdict = "inconclusive"
    else:
        put("FMT-001", check(True, "Local external-format checks and reference invocation passed.", "SKILL.md"))
        agent_verdict = "passed"
    if executable and official["returncode"] is None:
        put("FMT-007", unknown(official["detail"], code="reference_not_executed"))
    else:
        put("FMT-007", outcome(OK, official["detail"], [ev("SKILL.md", official["detail"])])
            if official["status"] in ("passed", "failed", "unavailable") else unknown(official["detail"]))
    ascii_ok = bool(data and isinstance(data.get("name"), str) and
                    re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["name"]))
    if parse_state == "unsupported":
        put("FMT-002", unknown("Local parsing unsupported; required fields not assessed.", [ev("SKILL.md", "Unsupported safe representation.")], "unsupported_format"))
    else:
        required_errors = required_metadata(data, inv.root.name) if data is not None else ["Invalid frontmatter"]
        put("FMT-002", check(parse_state == "valid" and not required_errors and ascii_ok and bool(body.strip()),
                              "SEF ASCII name, valid frontmatter, required description and nonempty procedure required.", "SKILL.md", "local_format_invalid"))
    if parse_state != "valid":
        put("FMT-008", unknown("Optional field constraints cannot be assessed without readable frontmatter.",
                               [ev("SKILL.md", "Optional fields unavailable.")], "unsupported_format"))
    else:
        optional_errors = optional_metadata(data)
        put("FMT-008", check(not optional_errors,
                              "; ".join(optional_errors) or "Local optional field constraints checked; authorization needs semantic review.",
                              "SKILL.md", "metadata_invalid"))
    if len(body.splitlines()) + offset > 500:
        limitations.append("SKILL.md exceeds 500 lines; review signal only.")
    if official["status"] != "passed":
        limitations.append(official["detail"])

    # Evidence locations are caller declarations bound by the request digest.
    # Only package-relative paths covered by inventory may be read.
    selection_origins = {}
    def choice(key, default):
        explicit = request.get("evidence_paths", {})
        handoff = request.get("candidate_handoff")
        if key in explicit and handoff and explicit[key] != handoff[key]:
            return None, "conflict", ev("candidate_handoff", "Conflicting evidence declarations.", "context")
        if key in explicit:
            pointer, source = explicit[key], "context"
            loc = "evidence_paths/" + key
        elif handoff:
            pointer, source, loc = handoff[key], "context", "candidate_handoff"
        else:
            pointer, source, loc = default, "package", default
        selection_origins[key] = ev(loc, "Selected " + key + " evidence location.", source)
        if pointer is None:
            if default in files:
                return None, "conflict", ev(loc, "Absence declaration conflicts with conventional artifact in inventory.", source)
            return None, "absent", ev(loc, "Separate artifact explicitly declared absent.", source)
        if (pointer.startswith("/") or "\\" in pointer or ":" in pointer or
                any(p in ("", ".", "..") for p in pointer.split("/"))):
            return None, "unsupported", ev(loc, "External or unsafe evidence pointer not followed.", source)
        if pointer not in files:
            return pointer, "missing" if key in explicit or handoff else "unknown", ev(loc, "Evidence path not in the hashed inventory.", source)
        if not pointer.endswith((".json", ".yaml", ".yml")):
            return None, "unsupported", ev(pointer, "Alternative representation needs independent evidence; not parsed.")
        return pointer, "selected", ev(pointer, "Declared hashed evidence path.")

    selected = {"manifest": ("manifest.yaml", "selected" if "manifest.yaml" in files else "missing",
                              ev("manifest.yaml", "Mandatory manifest.")),
                "design": choice("design", "design-spec.json"),
                "evaluation": choice("evaluation", "evals/cases.json")}
    kinds = {"manifest": "skill-manifest", "design": "design-spec", "evaluation": "evaluation-spec"}
    # One file cannot silently be interpreted under only the last of two
    # distinct selected contracts.
    selections = [p for p,state,_ in selected.values() if p and state == "selected"]
    for key,(path,state,evidence) in list(selected.items()):
        if path and selections.count(path) > 1 and key != "manifest":
            origin = selection_origins[key]
            selected[key] = (None, "conflict", ev(origin["location"], "Conflicting contract selection for " + key + ".", origin["source"]))
    known = {p: kinds[k] for k,(p,state,_) in selected.items() if p and state == "selected"}
    parsed, invalid_paths, unsupported_paths = {}, set(), set()
    malformed, unsupported = [], []
    for path, raw in sorted(files.items()):
        if not path.endswith((".json", ".yaml", ".yml")):
            continue
        try:
            value = parse_data(path, raw, budget)
            if path in known:
                parsed[path] = value
                if isinstance(value, dict) and value.get("schema_version") not in (None, schemas.versions[known[path]]):
                    unsupported_paths.add(path)
                    unsupported.append(ev(path, "Unsupported contract version; no migration assumed."))
                elif schemas.errors(known[path], value):
                    invalid_paths.add(path)
                    malformed.append(ev(path, "Does not satisfy the applicable trusted schema."))
            if isinstance(value, dict) and "$schema" in value and raw not in schemas.raw.values():
                unsupported.append(ev(path, "Untrusted schema or schema declaration not executed; evidence unresolved."))
            # Unrelated parse trees are immediately discarded.
        except UnsupportedData:
            unsupported_paths.add(path)
            unsupported.append(ev(path, "Unsupported or resource-bounded structured representation."))
            if isinstance(budget, WorkBudget) and (budget.units < 0 or budget.byte_limit < 0):
                limitations.append("Structured inspection aggregate budget exhausted; remaining structured data unassessed.")
                break
        except ValueError:
            invalid_paths.add(path)
            malformed.append(ev(path, "Invalid JSON/YAML."))
    def artifact(key):
        p, state, evidence = selected[key]
        if state in ("absent", "missing"):
            return None, outcome(FAIL, "Required evidence explicitly absent or declared path missing.", [evidence], "missing_required_evidence")
        if state != "selected":
            return None, unknown("Evidence representation or location unresolved; no external pointer followed.", [evidence], "evidence_location_unresolved")
        if p in unsupported_paths or (p not in parsed and p not in invalid_paths):
            return None, unknown("Selected evidence could not be assessed.", [evidence], "unsupported_evidence")
        if p in invalid_paths:
            return None, outcome(FAIL, "Selected evidence violates the trusted contract.", [ev(p, "Invalid structured evidence.")], "invalid_evidence")
        return parsed[p], outcome(OK, "Selected evidence passed its trusted contract.", [evidence])
    manifest, manifest_art = artifact("manifest")
    design, design_art = artifact("design")
    cases, cases_art = artifact("evaluation")
    design_path = selected["design"][0] or "design-spec.json"
    cases_path = selected["evaluation"][0] or "evals/cases.json"
    n = data.get("name") if data else None
    v = data.get("metadata", {}).get("version") if data and isinstance(data.get("metadata"), dict) else None
    observed_name = n if isinstance(n, str) and 1 <= len(n) <= 64 else None
    observed_version = v if isinstance(v, str) and 1 <= len(v) <= 128 else None
    identity = inv.identity(observed_name, observed_version)
    metadata = data.get("metadata", {}) if isinstance(data, dict) else {}
    metadata = metadata if isinstance(metadata, dict) else {}
    # A validated manifest is a separate proposition from agreement between
    # independently interpretable discovery and manifest values.
    if manifest_art["status"] != OK:
        put("CON-006", manifest_art)
    else:
        agreement = [manifest_art]
        if parse_state != "valid":
            agreement.append(unknown("Discovery metadata agreement cannot be established.",
                                     [ev("SKILL.md", "Discovery metadata unavailable.")], "metadata_agreement_unavailable"))
        else:
            fields = [("name", n, manifest["name"],
                       isinstance(n, str) and 1 <= len(n) <= 64 and bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", n))),
                      ("version", v, manifest["version"], valid_version(v))]
            if isinstance(data.get("metadata"), dict):
                for key, field in (("framework-version", "framework_version"),
                                   ("standards-version", "standards_version")):
                    if key in metadata:
                        fields.append((key, metadata[key], manifest[field], valid_version(metadata[key])))
            elif "metadata" in data:
                agreement.append(unknown("Optional duplicated version values cannot be read from invalid metadata.",
                                         [ev("SKILL.md", "Metadata is not a mapping.")], "metadata_agreement_unavailable"))
            for key, discovery, declared, comparable in fields:
                if comparable:
                    agreement.append(outcome(OK if discovery == declared else FAIL,
                        "Discovery and manifest " + key + (" agree." if discovery == declared else " disagree."),
                        [ev("SKILL.md", "Discovery " + key + " inspected."), ev("manifest.yaml", "Manifest " + key + " inspected.")],
                        "verified" if discovery == declared else "manifest_metadata_mismatch"))
                else:
                    agreement.append(unknown("Discovery " + key + " not comparable; no mismatch inferred.",
                                             [ev("SKILL.md", "Invalid or missing comparable value.")], "metadata_agreement_unavailable"))
        if manifest["standards_version"] != request["audit_standards_version"]:
            agreement.append(unknown("Declared standards differ from selected audit baseline; no migration assumed.",
                                     [ev("manifest.yaml", "Audit baseline mismatch.")], "unsupported_standards_baseline"))
            limitations.append("Declared standards differ from selected bundled audit baseline; no migration assumed.")
        put("CON-006", composite(agreement, "Manifest contract and independent duplicated-field comparisons."))
    if not manifest:
        limitations.append("No valid SEF manifest; selected audit standards still applied.")
    def record(path):
        if path not in files:
            return "", "missing"
        try:
            return files[path].decode("utf-8"), "readable"
        except UnicodeError:
            return "", "unsupported"

    changelog, change_state = record("CHANGELOG.md")
    incidents, incident_state = record("INCIDENTS.md")
    # Keep every version heading, including a heading with an invalid/missing
    # date, so a newer malformed entry cannot make an intact initial entry disappear.
    headings = re.findall(r"(?m)^#{1,4}[ \t]+\[?([0-9][0-9A-Za-z.+-]*)\]?[ \t]*(?:[—–-][ \t]*)?([^\n]*)$", changelog)
    versions = []
    for version, suffix in headings:
        dated = re.match(r"(\d{4}-\d{2}-\d{2})(?:\s|$)", suffix.strip())
        versions.append((version, dated[1] if dated else ""))
    def valid_date(value):
        try:
            return date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False
    def valid_record(record):
        return valid_version(record[0]) and valid_date(record[1])
    versions_valid = bool(versions and all(valid_record(x) for x in versions)
                          and len({x for x, _ in versions}) == len(versions))
    raw_manifest = parsed.get("manifest.yaml")
    supported_manifest = (isinstance(raw_manifest, dict) and "manifest.yaml" not in unsupported_paths
                          and raw_manifest.get("schema_version") == schemas.versions["skill-manifest"])
    raw_version = raw_manifest.get("version") if supported_manifest else None
    latest_version = versions[0][0] if versions and valid_record(versions[0]) else None
    version_parts = []
    if parse_state != "valid":
        version_parts.append(unknown("Discovery version unavailable.", [ev("SKILL.md", "Version not readable.")], "version_evidence_unavailable"))
    elif not valid_version(v):
        version_parts.append(check(False, "Discovery version absent or invalid.", "SKILL.md", "version_invalid"))
    else:
        version_parts.append(check(True, "Discovery version syntax valid.", "SKILL.md"))
    if supported_manifest:
        version_parts.append(check(valid_version(raw_version), "Supported manifest version syntax must be valid.",
                                   "manifest.yaml", "version_invalid"))
    else:
        version_parts.append(unknown("Manifest version unavailable under the supported contract.",
                                     [ev("manifest.yaml", "No independently interpretable version.")], "version_evidence_unavailable"))
    if change_state == "unsupported":
        version_parts.append(unknown("Changelog text encoding unsupported.",
                                     [ev("CHANGELOG.md", "Cannot read UTF-8 changelog.")], "record_encoding_unsupported"))
    else:
        version_parts.append(check(versions_valid, "Valid dated changelog version records required.",
                                   "CHANGELOG.md", "version_record_invalid"))

    peers = [("SKILL.md", v if parse_state == "valid" and valid_version(v) else None),
             ("manifest.yaml", raw_version if supported_manifest and valid_version(raw_version) else None),
             ("CHANGELOG.md", latest_version if change_state == "readable" else None)]
    for i, (left, first) in enumerate(peers):
        for right, second in peers[i+1:]:
            evidence = [ev(left, "Version peer inspected." if first is not None else "Comparable version unavailable."),
                        ev(right, "Version peer inspected." if second is not None else "Comparable version unavailable.")]
            if first is None or second is None:
                version_parts.append(unknown("Version comparison unavailable between " + left + " and " + right + ".",
                                             evidence, "version_evidence_unavailable"))
            else:
                version_parts.append(outcome(OK if first == second else FAIL,
                                             "Comparable versions " + ("agree." if first == second else "disagree."),
                                             evidence, "verified" if first == second else "version_mismatch"))
    put("FMT-003", composite(version_parts, "Independent discovery, manifest and changelog version checks."))

    initial = (unknown("Changelog encoding unsupported.", [ev("CHANGELOG.md", "Cannot read UTF-8.")], "record_encoding_unsupported")
               if change_state == "unsupported" else
               check(bool(versions and versions[-1][0] == "1.0.0" and valid_record(versions[-1])),
                     "Valid dated initial version record required; history authenticity requires review.",
                     "CHANGELOG.md", "maintenance_record_missing"))
    tracker = (unknown("Incident tracker encoding unsupported.", [ev("INCIDENTS.md", "Cannot read UTF-8.")], "record_encoding_unsupported")
               if incident_state == "unsupported" else
               check(bool(incidents.strip()), "Readable incident tracker required.", "INCIDENTS.md", "maintenance_record_missing"))
    put("MNT-001", composite([initial, tracker], "Initial version and incident tracker assessed independently."))
    # Delivery, required categories, assertion fields and whole-contract
    # conformity answer different questions. Do not copy schema failure into
    # unrelated controls. Interpret fields only in the supported contract.
    raw_cases = parsed.get(selected["evaluation"][0])
    supported_cases = (isinstance(raw_cases, dict) and selected["evaluation"][0] not in unsupported_paths
                       and raw_cases.get("schema_version") == schemas.versions["evaluation-spec"])
    proposed = raw_cases.get("cases") if supported_cases else None
    if supported_cases:
        delivery = check(isinstance(proposed, list) and bool(proposed), "Readable proposed case collection must be delivered.",
                         cases_path, "case_collection_missing")
    elif selected["evaluation"][1] in ("absent", "missing"):
        delivery = cases_art
    elif isinstance(raw_cases, dict):
        # A missing or unsupported contract identifier does not prove that
        # a readable collection is absent. Its interpretation is unresolved.
        delivery = unknown("Evaluation contract semantics unavailable; delivery not established.",
                           cases_art["evidence"], "unsupported_evidence")
    elif cases_art["status"] == FAIL:
        # A selected malformed file is unusable as a case collection, but
        # does not prove individual categories or assertion fields absent.
        delivery = outcome(FAIL, "Selected evaluation artifact is unusable as a supported case collection.",
                           cases_art["evidence"], "case_collection_unusable")
    else:
        delivery = unknown("Proposed case collection cannot be inspected.", cases_art["evidence"], "unsupported_evidence")

    required = ("SKILL.md", "manifest.yaml", "CHANGELOG.md", "INCIDENTS.md")
    absent = [p for p in required if not files.get(p, b"").strip()]
    if absent:
        result = outcome(FAIL, "Missing or empty mandatory root artifacts.",
                         [ev(p, "Required artifact absent or empty.") for p in absent], "missing_required_file")
        put("ARC-001", composite([result, delivery], "Root artifact and evaluation delivery checks."))
    elif delivery["status"] != OK:
        put("ARC-001", delivery)
    else:
        put("ARC-001", check(True, "Mandatory root artifacts and selected proposed case collection present.", cases_path))
    handoff = request.get("candidate_handoff")
    identity_parts = [outcome(OK, "Complete canonical content identity computed.",
                              [ev("package", "All regular-file bytes hashed.", "engine")])]
    if parse_state != "valid":
        identity_parts.append(unknown("Content digest available, discovery identity metadata unavailable.",
                                      [ev("SKILL.md","Discovery metadata not assessable.")], "identity_metadata_unavailable"))
    else:
        identity_parts.append(check(bool(ascii_ok and observed_name == inv.root.name and valid_version(v)),
                                    "Observed skill name, directory and version must agree.",
                                    "SKILL.md", "identity_metadata_invalid"))
    if handoff:
        expected = handoff["identity"]
        content_keys = ("algorithm","sha256","file_count","byte_count")
        mismatches = [k for k in content_keys if expected[k] != identity[k]]
        identity_parts.append(check(not mismatches,
            "Handoff content assertions match." if not mismatches else "Handoff content differs: " + ", ".join(mismatches),
            "candidate_handoff", "handoff_content_mismatch", "context"))
        for key in ("name","version"):
            if identity[key] is None:
                identity_parts.append(unknown("Handoff " + key + " comparison unavailable.",
                                             [ev("candidate_handoff", "Observed " + key + " unavailable.", "context")],
                                             "handoff_metadata_unavailable"))
            else:
                identity_parts.append(check(expected[key] == identity[key],
                    "Handoff " + key + " must match observed metadata.",
                    "candidate_handoff", "handoff_metadata_mismatch", "context"))
        if manifest is None:
            identity_parts.append(unknown("Handoff dependency comparison unavailable: no validated manifest.",
                                         [ev("manifest.yaml", "Dependency declarations unavailable.")],
                                         "handoff_dependencies_unavailable"))
        else:
            identity_parts.append(check(handoff["dependencies"] == manifest["dependencies"],
                                        "Handoff dependencies must match validated manifest declarations.",
                                        "candidate_handoff", "handoff_dependencies_mismatch", "context"))
    put("CON-007", composite(identity_parts, "Independent content, metadata and handoff identity comparisons."))
    shared = manifest["shared_resources"] if manifest else None
    required_paths = [p for p, state, _ in selected.values() if p and state in ("selected","missing")]
    required_paths += [x["path"] for x in shared or []]
    try:
        defects, links_complete, scan_gaps = links(inv, required_paths, budget)
        if defects:
            parts = []
            for code, group in sorted(defects.items()):
                count = group["count"]
                examples = group["evidence"]
                part = outcome(FAIL, f"{count} observed reference defect(s) of this class; {len(examples)} example(s) retained.",
                               examples, code)
                part["diagnostic_count"] = count
                part["omitted_count"] = count - len(examples)
                parts.append(part)
            if not links_complete:
                parts.append(unknown("Additional reference scanning unassessed due to unreadable text or supported limits.",
                                     scan_gaps, "reference_scan_incomplete"))
            put("FMT-006", composite(parts, "Literal reference defects by class; sample truncation does not truncate counts."))
        elif not links_complete:
            put("FMT-006", unknown("Literal reference scan incomplete due to unreadable text or supported limits.", scan_gaps, "reference_scan_incomplete"))
        else:
            put("FMT-006", check(True, "Literal local Markdown links resolve; dynamic paths and loading strategy need review.", "SKILL.md"))
    except WorkLimit:
        put("FMT-006", unknown("Reference scanning aggregate budget exhausted.", code="work_budget_exhausted"))
    if malformed:
        result = outcome(FAIL, "Malformed data or failed trusted schema validation.", malformed, "invalid_structured_data")
        if unsupported:
            result["parts"] = [dict(result), unknown("Other structured evidence remains unassessed.", unsupported, "unsupported_structured_data")]
        put("CON-010", result)
    elif unsupported:
        put("CON-010", unknown("Some structured data or schema validation not supported by trusted local contracts.", unsupported, "unsupported_structured_data"))
    else:
        put("CON-010", check(True, "JSON/YAML parsed; known applicable contracts validated. Other applicability requires review.", "manifest.yaml"))
    # A schema-invalid list can exceed the normal case bound. Inspect a
    # supported prefix, retaining observed facts and marking the remainder
    # unknown rather than pretending the whole list was checked.
    kinds_present, case_prefix = set(), []
    case_scan_complete = True
    if supported_cases and isinstance(proposed, list):
        for case in proposed[:1000]:
            try:
                budget.charge()
            except WorkLimit:
                break
            case_prefix.append(case)
            if isinstance(case, dict) and isinstance(case.get("kind"), str):
                kinds_present.add(case["kind"])
        case_scan_complete = len(case_prefix) == len(proposed)
        missing_kinds = {"positive_behavior", "negative_activation"} - kinds_present
        if missing_kinds and not case_scan_complete:
            put("EVA-001", unknown("Required categories not fully assessable within supported case scan.",
                                   [ev(cases_path, "Case scan incomplete.")], "case_categories_unavailable"))
        else:
            put("EVA-001", check(not missing_kinds,
                                 "Required positive behavior and negative activation categories present." if not missing_kinds else
                                 "Required proposed case categories missing: " + ", ".join(sorted(missing_kinds)),
                                 cases_path, "required_case_category_missing"))
    elif delivery["status"] == FAIL and (selected["evaluation"][1] in ("absent", "missing") or supported_cases):
        put("EVA-001", outcome(FAIL, "Required proposed case collection absent.", delivery["evidence"], "missing_required_evidence"))
    else:
        put("EVA-001", unknown("Case categories unavailable for inspection.", delivery["evidence"], "case_categories_unavailable"))
    if supported_cases and isinstance(proposed, list) and proposed:
        field_schemas = schemas.schemas["evaluation-spec"]["properties"]["cases"]["items"]["properties"]
        fields = ("id", "prompt", "fixtures", "expected", "assertions", "forbidden_effects", "acceptance")
        validators = {k: Draft202012Validator(field_schemas[k], registry=schemas.registry) for k in fields}
        defects, ids, assessed = [], [], 0
        for i, case in enumerate(case_prefix):
            try:
                budget.charge(len(fields))
            except WorkLimit:
                break
            bad = [k for k in fields if not isinstance(case, dict) or k not in case or not validators[k].is_valid(case[k])]
            if bad and len(defects) < 64:
                defects.append(ev(cases_path, "Case index " + str(i) + ": missing or invalid fields: " + ", ".join(bad)))
            if isinstance(case, dict) and "id" in case and validators["id"].is_valid(case["id"]):
                ids.append(case["id"])
            assessed += 1
        parts = []
        if defects:
            parts.append(outcome(FAIL, "One or more cases have missing/invalid assertion-contract fields.", defects, "case_fields_invalid"))
        elif assessed == len(proposed):
            parts.append(check(True, "Case assertion-contract fields present and structurally valid.", cases_path))
        if assessed != len(proposed):
            parts.append(unknown("Remaining case fields unassessed within supported scan limits.", [ev(cases_path, "Case field scan incomplete.")], "case_fields_unavailable"))
        id_result = check(len(set(ids)) == len(ids), "Readable case IDs must be unique.", cases_path, "duplicate_case_id")
        parts.append(id_result if len(ids) == len(proposed) or id_result["status"] == FAIL else
                     unknown("Uniqueness of all case IDs not established.", [ev(cases_path, "Some IDs unavailable.")], "case_ids_unavailable"))
        put("EVA-002", composite(parts, "Case assertion fields and ID uniqueness checked independently."))
    else:
        put("EVA-002", unknown("No assessable case assertion fields.", delivery["evidence"], "case_fields_unavailable"))
    try:
        deps, overlap = dependencies(manifest, request, identity, budget)
    except WorkLimit:
        deps = unknown("Dependency graph work budget exhausted.", code="work_budget_exhausted")
        overlap = unknown("Catalog inspection incomplete.", code="work_budget_exhausted")
    put("ARC-004", deps)
    put("QUA-004", overlap)
    if not request.get("catalog") or not request["catalog"]["complete"]:
        limitations.append("Catalog scope incomplete; no absence-of-conflict assertion.")
    if shared is not None:
        failures, unresolved, schema_failures, schema_unresolved = [], [], [], []
        schema_paths = {s["path"] for s in shared if s["kind"] == "schema"}
        undeclared = [p for p in files if p.endswith(".schema.json") and p not in schema_paths]
        schema_failures.extend(ev(p, "Schema file has no declared exact shared schema pin.") for p in undeclared[:64])
        seen_resources = set()
        for item in shared:
            path = item["path"]
            key = (item["kind"], item["name"])
            bad = schema_failures if item["kind"] == "schema" else failures
            pending = schema_unresolved if item["kind"] == "schema" else unresolved
            if key in seen_resources:
                bad.append(ev("manifest.yaml", "Duplicate shared resource declaration."))
            seen_resources.add(key)
            if path not in files and path not in inv.directories:
                bad.append(ev("manifest.yaml", "Declared shared resource not present: " + path))
                continue
            if item["kind"] == "schema":
                if item["name"] not in schemas.raw or item["version"] != schemas.versions.get(item["name"]):
                    pending.append(ev(path, "Unsupported shared schema version/name."))
                elif files.get(path) != schemas.raw[item["name"]]:
                    bad.append(ev(path, "Shared schema differs from trusted exact version."))
            elif item["kind"] == "standards":
                prefix = path.rstrip("/") + "/"
                expected = {prefix + p: b for p, b in trusted_snapshot.items()}
                actual = {p: b for p, b in files.items() if p.startswith(prefix)}
                if item["version"] != request["audit_standards_version"]:
                    pending.append(ev(path, "Different standards version; no trusted baseline for comparison."))
                elif actual != expected:
                    bad.append(ev(path, "Standards snapshot differs from pinned audit baseline."))
            else:
                pending.append(ev(path, "No trusted version inventory for this shared resource type."))
        def pins(bad, pending, count, label):
            if bad:
                result = outcome(FAIL, label + " integrity/identity mismatch.", bad, "resource_pin_mismatch")
                if pending:
                    result["parts"] = [dict(result), unknown(label + " includes unresolved pins.", pending, "resource_pin_unverified")]
                return result
            if pending:
                return unknown(label + " pins lack trusted version evidence.", pending, "resource_pin_unverified")
            if not count:
                return unknown("No declared " + label.lower() + " pins; need must be established separately.",
                               [ev("manifest.yaml", "Empty declarations.")], "no_resource_declaration")
            return check(True, "Declared " + label.lower() + " match trusted copies.", "manifest.yaml")
        put("ARC-007", pins(failures + schema_failures, unresolved + schema_unresolved, len(shared), "Shared resources"))
        put("CON-011", pins(schema_failures, schema_unresolved, len(schema_paths), "Shared schemas"))
    else:
        put("ARC-007", unknown("Shared resource declarations unavailable."))
        put("CON-011", unknown("Shared schema declarations unavailable."))
    put("RSK-004", design_art)
    critical_parts = []
    if design_art["status"] != OK:
        critical_parts.append(design_art)
    # A validly parsed but schema-invalid document can still establish a
    # specific omission. Unknown representations cannot establish one.
    raw_design = parsed.get(selected["design"][0])
    if isinstance(raw_design, dict) and selected["design"][0] not in unsupported_paths:
        def present_text(x):
            return isinstance(x, str) and bool(x.strip())
        def present_list(x):
            return isinstance(x, list) and bool(x) and all(present_text(v) for v in x)
        risk_present = present_text(raw_design.get("risk_rationale")) and present_list(raw_design.get("failure_consequences"))
        critical_parts.append(check(risk_present, "Formal risk analysis and consequences required.",
                                    design_path, "critical_risk_analysis_missing"))
        critical_parts.append(check(present_list(raw_design.get("permissions")), "Explicit permissions required.",
                                    design_path, "critical_permissions_missing"))
        approval = raw_design.get("design_approval")
        critical_parts.append(check(isinstance(approval, dict) and all(present_text(approval.get(k))
                                    for k in ("authority","decision_ref","scope")),
                                    "Explicit approval of design boundaries required.",
                                    design_path, "critical_approval_missing"))
    # G06-02: check delivery and the mandatory base behavioral/activation
    # categories mechanically. Security/safety adequacy is a separate
    # semantic judgment over the actual assertions and identified risks,
    # never inferred from the presence or absence of labels.
    if delivery["status"] != OK:
        critical_parts.append(delivery)
    if supported_cases and isinstance(proposed, list):
        missing_kinds = {"positive_behavior", "negative_activation"} - kinds_present
        if missing_kinds and not case_scan_complete:
            critical_parts.append(unknown("Critical base case categories not fully assessable within supported scan.",
                                          [ev(cases_path, "Case scan incomplete.")], "case_categories_unavailable"))
        else:
            critical_parts.append(check(not missing_kinds,
                "Required base behavioral/activation proposals present; actual behavioral and security assertion coverage requires independent review." if not missing_kinds else
                "Required base proposed case categories missing: " + ", ".join(sorted(missing_kinds)),
                cases_path, "critical_proposed_cases_missing"))
    if not critical_parts:
        critical_parts.append(unknown("No assessable Critical design or evaluation evidence."))
    put("RSK-005", composite(critical_parts, "Critical design and proposed evaluation obligations checked separately."))
    raw_manifest = parsed.get("manifest.yaml")
    declarations = raw_manifest.get("shared_resources") if isinstance(raw_manifest, dict) else None
    declared_items = [x for x in declarations if isinstance(x, dict)] if isinstance(declarations, list) else []
    has_declared_script = any(x.get("kind") == "script" for x in declared_items)
    has_declared_schema = any(x.get("kind") == "schema" for x in declared_items)
    present_scripts = any(p.startswith("scripts/") or p.endswith((".py", ".sh", ".js", ".ts", ".rb", ".ps1", ".bat")) for p in files)
    present_schemas = any(p.endswith(".schema.json") for p in files)
    design_declared = (request.get("evidence_paths", {}).get("design") is not None
                       or (handoff is not None and handoff["design"] is not None))
    design_supplied = design_declared or "design-spec.json" in files
    return dict(checks=checks, manifest=manifest, design=design, identity=identity,
                official=official, agent_verdict=agent_verdict, limitations=limitations,
                file_paths=frozenset(files),
                evaluation_path=cases_path if supported_cases and delivery["status"] == OK else None,
                has_scripts=True if present_scripts or has_declared_script else False if manifest else None,
                has_design=design_supplied, design_selection=selected["design"][1],
                has_schema_files=present_schemas, has_declared_schema=has_declared_schema,
                has_declared_resources=bool(declared_items),
                resource_facts=dict(declarations_valid=manifest is not None,
                    script_declared=has_declared_script, script_present=present_scripts,
                    schema_declared=has_declared_schema, schema_present=present_schemas,
                    design_declared=design_declared, design_supplied=design_supplied,
                    design_valid=design is not None))
