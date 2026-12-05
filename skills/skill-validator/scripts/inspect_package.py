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


def external_metadata(data, name):
    errors = []
    if not isinstance(data, dict):
        return ["Missing or invalid frontmatter"]
    permitted = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    if set(data) - permitted:
        errors.append("Unsupported external frontmatter field")
    n = data.get("name")
    if (not isinstance(n, str) or not 1 <= len(n) <= 64 or n != name
            or n.startswith("-") or n.endswith("-") or "--" in n
            or n != n.lower() or any(not (c == "-" or c.isalnum()) for c in n)):
        errors.append("Invalid external name or directory mismatch")
    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
        errors.append("Invalid description")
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


def links(inv, required_paths=(), budget=None):
    """Check literal inline Markdown links, excluding fenced examples."""
    defects = []
    complete = True
    required_paths = set(required_paths)
    def issue(path, location, detail, code=None):
        # Procedure links and explicit resource paths are conservatively material.
        kind = code or ("procedure_reference_missing" if path == "SKILL.md" else "ancillary_reference_missing")
        defects.append(dict(code=kind, evidence=ev(location, detail)))
    for path, raw in sorted(inv.files.items()):
        if not path.endswith(".md"):
            continue
        if budget:
            try:
                budget.charge(max(1, len(raw)//16), len(raw))
            except WorkLimit:
                return defects, False
        try:
            text = raw.decode("utf-8")
        except UnicodeError:
            issue(path, path, "Unreadable Markdown", "procedure_reference_missing" if path == "SKILL.md" else "ancillary_reference_missing")
            continue
        fence = None
        for line_no, line in enumerate(text.splitlines(), 1):
            if len(line) > 8192:
                complete = False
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
                if len(defects) >= 64:
                    return defects, False
    return defects[:64], complete


def dependencies(manifest, request, identity, budget=None):
    """Walk exact-version graph from the root; optional absence is distinct."""
    if not manifest:
        return unknown("Validated dependency declarations unavailable."), unknown("Package identity/declarations unavailable.")
    catalog = request.get("catalog")
    entries = {} if catalog is None else {
        (e["name"], e["version"]): e for e in catalog["entries"]}
    complete = bool(catalog and catalog["complete"])
    if catalog and len(entries) != len(catalog["entries"]):
        return (unknown("Duplicate catalog identity; context must be corrected.", [ev("catalog", "Duplicate entries.", "context")], "invalid_context"),
                unknown("Ambiguous catalog identity.", [ev("catalog", "Duplicate entries.", "context")], "invalid_context"))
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
    if collision:
        overlap = check(False, "Same name/version has a different digest in catalog.", "catalog", "catalog_identity_conflict", "context")
    elif not complete:
        overlap = unknown("Complete catalog scope unavailable; conflict absence cannot be established.")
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
    except UnsupportedData:
        parse_state = "unsupported"
    except (KeyError, ValueError, UnicodeError):
        parse_state = "invalid"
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
        for key in ("FMT-002", "FMT-008"):
            put(key, unknown("Local parsing unsupported; metadata not assessed.", [ev("SKILL.md", "Unsupported safe representation.")], "unsupported_format"))
    else:
        put("FMT-002", check(parse_state == "valid" and not external and ascii_ok and bool(body.strip()),
                              "SEF ASCII name, valid frontmatter and nonempty procedure required.", "SKILL.md", "local_format_invalid"))
        put("FMT-008", check(parse_state == "valid" and not external, "Local optional field constraints checked; authorization needs semantic review.", "SKILL.md", "metadata_invalid"))
    if len(body.splitlines()) + offset > 500:
        limitations.append("SKILL.md exceeds 500 lines; review signal only.")
    if official["status"] != "passed":
        limitations.append(official["detail"])

    # Evidence locations are caller declarations bound by the request digest.
    # Only package-relative paths covered by inventory may be read.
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
        if pointer is None:
            return None, "absent", ev(loc, "Evidence explicitly declared absent.", source)
        if (pointer.startswith("/") or "\\" in pointer or ":" in pointer or
                any(p in ("", ".", "..") for p in pointer.split("/"))):
            return None, "unsupported", ev(loc, "External or unsafe evidence pointer not followed.", source)
        if pointer not in files:
            return None, "missing" if key in explicit or handoff else "unknown", ev(loc, "Evidence path not in the hashed inventory.", source)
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
            selected[key] = (None,"conflict",ev("evidence_paths/" + key,"Conflicting contract selection.","context"))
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
    duplicate_versions_ok = bool(manifest and all(
        metadata.get(key, manifest[field]) == manifest[field]
        for key, field in (("framework-version", "framework_version"),
                           ("standards-version", "standards_version"))))
    manifest_ok = bool(manifest and duplicate_versions_ok and manifest["name"] == n and manifest["version"] == v
                       and valid_version(v) and valid_version(manifest["framework_version"])
                       and valid_version(manifest["standards_version"])
                       and all(valid_version(d["version"]) for d in manifest["dependencies"])
                       and all(valid_version(d["version"]) for d in manifest["shared_resources"]))
    if manifest_art["status"] != OK:
        put("CON-006", manifest_art)
    elif parse_state == "unsupported":
        put("CON-006", unknown("Manifest parsed, but discovery metadata agreement cannot be established.", [ev("SKILL.md", "Unsupported safe metadata representation.")], "metadata_agreement_unavailable"))
    elif not manifest_ok:
        put("CON-006", check(False, "Manifest version syntax or duplicated discovery metadata inconsistent.", "manifest.yaml", "manifest_metadata_mismatch"))
    elif manifest["standards_version"] != request["audit_standards_version"]:
        put("CON-006", unknown("Declared standards differ from selected audit baseline; no migration assumed.", [ev("manifest.yaml", "Audit baseline mismatch.")], "unsupported_standards_baseline"))
        limitations.append("Declared standards differ from selected bundled audit baseline; no migration assumed.")
    else:
        put("CON-006", check(True, "Manifest schema and duplicated discovery metadata agree.", "manifest.yaml"))
    if not manifest:
        limitations.append("No valid SEF manifest; selected audit standards still applied.")
    try:
        changelog = files.get("CHANGELOG.md", b"").decode("utf-8")
        incidents = files.get("INCIDENTS.md", b"").decode("utf-8")
    except UnicodeError:
        changelog, incidents = "", ""
    versions = re.findall(r"(?m)^#{1,4}\s+\[?([0-9][0-9A-Za-z.+-]*)\]?\s*(?:[—–-]\s*)?(\d{4}-\d{2}-\d{2})", changelog)
    def valid_date(value):
        try:
            return date.fromisoformat(value).isoformat() == value
        except ValueError:
            return False
    versions_valid = bool(versions and all(valid_version(x) and valid_date(d) for x, d in versions)
                          and len({x for x, _ in versions}) == len(versions))
    raw_manifest = parsed.get("manifest.yaml")
    raw_version = raw_manifest.get("version") if isinstance(raw_manifest, dict) else None
    if parse_state == "unsupported" or manifest_art["status"] == UNKNOWN:
        put("FMT-003", unknown("Version agreement not assessable from unavailable metadata.", code="version_evidence_unavailable"))
    else:
        put("FMT-003", check(bool(valid_version(v) and raw_version == v and versions_valid and versions[0][0] == v),
                             "Discovery version, manifest version and latest dated changelog must agree.", "CHANGELOG.md", "version_mismatch"))
    if versions_valid and versions[-1][0] == "1.0.0" and incidents.strip():
        put("MNT-001", check(True, "Initial version record and current incident tracker present; history authenticity requires review.", "CHANGELOG.md"))
    else:
        missing_records = []
        if not versions_valid or versions[-1][0] != "1.0.0":
            missing_records.append(ev("CHANGELOG.md", "Valid initial version entry missing."))
        if not incidents.strip():
            missing_records.append(ev("INCIDENTS.md", "Readable incident tracker missing."))
        put("MNT-001", outcome(FAIL, "Initial record or incident tracker missing.", missing_records, "maintenance_record_missing"))
    required = ("SKILL.md", "manifest.yaml", "CHANGELOG.md", "INCIDENTS.md")
    absent = [p for p in required if not files.get(p, b"").strip()]
    if absent:
        result = outcome(FAIL, "Missing or empty mandatory root artifacts.",
                         [ev(p, "Required artifact absent or empty.") for p in absent], "missing_required_file")
        if cases_art["status"] != OK:
            result["parts"] = [dict(result), cases_art]
        put("ARC-001", result)
    elif cases_art["status"] != OK:
        put("ARC-001", cases_art)
    else:
        put("ARC-001", check(True, "Mandatory root artifacts and selected proposed evaluation evidence present.", "SKILL.md"))
    handoff = request.get("candidate_handoff")
    handoff_ok = not handoff or (handoff["identity"] == identity and manifest is not None
        and handoff["dependencies"] == manifest["dependencies"])
    if parse_state == "unsupported":
        put("CON-007", unknown("Content digest available, but identity metadata could not be parsed.", [ev("SKILL.md","Unsupported metadata.")], "identity_metadata_unavailable"))
    else:
        put("CON-007", check(bool(ascii_ok and observed_name == inv.root.name and valid_version(v) and handoff_ok),
                         "Complete content hash computed; name/version, supplied handoff identity and dependencies must match.", "SKILL.md"))
    shared = manifest["shared_resources"] if manifest else None
    required_paths = [p for p, state, _ in selected.values() if p and state == "selected"]
    required_paths += [x["path"] for x in shared or []]
    try:
        defects, links_complete = links(inv, required_paths, budget)
        if defects:
            grouped = {}
            for item in defects:
                grouped.setdefault(item["code"], []).append(item["evidence"])
            result = outcome(FAIL, "Unresolved or unsafe literal Markdown references.",
                             [d["evidence"] for d in defects], "reference_defects")
            result["parts"] = [outcome(FAIL, "Unresolved or unsafe literal Markdown reference.",
                                       values, code) for code, values in grouped.items()]
            if not links_complete:
                result["parts"].append(unknown("Additional reference scanning unassessed due to supported limits.", code="reference_scan_incomplete"))
            put("FMT-006", result)
        elif not links_complete:
            put("FMT-006", unknown("Literal reference scan incomplete due to supported limits.", code="reference_scan_incomplete"))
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
    if cases:
        ids = [c["id"] for c in cases["cases"]]
        unique = len(set(ids)) == len(ids)
        put("EVA-001", check(True, "Required positive behavior and negative activation cases present.", cases_path))
        put("EVA-002", check(unique, "Case schema valid; case IDs must be unique.", cases_path, "duplicate_case_id"))
    else:
        for key in ("EVA-001", "EVA-002"):
            put(key, cases_art)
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
    if design_art["status"] != OK or cases_art["status"] != OK:
        candidates = [x for x in (design_art, cases_art) if x["status"] != OK]
        result = dict(next((x for x in candidates if x["status"] == FAIL), candidates[0]))
        result["parts"] = candidates
        put("RSK-005", result)
    else:
        critical = bool(design["failure_consequences"] and design["permissions"]
                        and design["design_approval"]
                        and any(c["kind"] == "security" for c in cases["cases"])
                        and any(c["kind"] == "safety" for c in cases["cases"]))
        put("RSK-005", check(critical, "Critical design requires risk/permission/approval evidence and proposed safety/security scenarios.", design_path, "critical_design_missing"))
    return dict(checks=checks, manifest=manifest, design=design, identity=identity,
                official=official, agent_verdict=agent_verdict, limitations=limitations,
                has_scripts=any(p.startswith("scripts/") or p.endswith((".py", ".sh", ".js", ".ts", ".rb", ".ps1", ".bat")) for p in files),
                has_design=bool(design),
                has_schema_files=any(p.endswith(".schema.json") for p in files))
