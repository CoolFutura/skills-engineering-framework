"""Deterministic checks over immutable in-memory package bytes."""
import hashlib
import os
from pathlib import Path
import posixpath
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

from contracts import frontmatter, parse_data, valid_version
from datetime import date
import unicodedata

OK = "compliant"
PART = "partially_compliant"
FAIL = "non_compliant"
UNKNOWN = "not_assessed"
NA = "not_applicable"


def ev(location, detail, source="package"):
    return dict(source=source, location=location[:1024], detail=detail[:2048])


def outcome(status, reason, evidence=()):
    return dict(status=status, reason=reason[:4096], evidence=list(evidence)[:64])


def check(condition, reason, location):
    return outcome(OK if condition else FAIL, reason, [ev(location, reason)])


def unknown(reason):
    return outcome(UNKNOWN, reason)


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


def links(inv):
    """Check literal inline Markdown links, excluding fenced examples."""
    defects = []
    for path, raw in sorted(inv.files.items()):
        if not path.endswith(".md"):
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeError:
            defects.append(ev(path, "Unreadable Markdown"))
            continue
        fence = None
        for line_no, line in enumerate(text.splitlines(), 1):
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
            for match in re.finditer(r"\[[^\]\n]+\]\(([^)\n]+)\)", line):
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
                        defects.append(ev(loc, "Unsupported local reference scheme"))
                        continue
                    rel = unquote(parsed.path, errors="strict")
                    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), rel))
                    if (rel.startswith("/") or "\\" in rel or resolved in (".", "..")
                            or resolved.startswith("../") or
                            (resolved not in inv.files and resolved not in inv.directories)):
                        defects.append(ev(loc, "Unresolved or escaping literal Markdown link"))
                except (ValueError, UnicodeError):
                    defects.append(ev(loc, "Malformed literal Markdown link"))
                if len(defects) >= 64:
                    return defects
    return defects[:64]


def dependencies(manifest, request, identity):
    """Walk exact-version graph from the root; optional absence is distinct."""
    if not manifest:
        return unknown("Validated dependency declarations unavailable."), unknown("Package identity/declarations unavailable.")
    catalog = request.get("catalog")
    entries = {} if catalog is None else {
        (e["name"], e["version"]): e for e in catalog["entries"]}
    complete = bool(catalog and catalog["complete"])
    if catalog and len(entries) != len(catalog["entries"]):
        return check(False, "Duplicate catalog identity.", "manifest.yaml"), check(False, "Ambiguous catalog identity.", "manifest.yaml")
    root = (manifest["name"], manifest["version"])
    collision = root in entries and entries[root]["sha256"] != identity["sha256"]
    entries[root] = manifest
    seen, visiting = set(), set()
    missing, invalid, partial = [], [], []
    resolved_versions = {}
    stack = [(root, False)]
    steps = 0
    while stack:
        steps += 1
        if steps > 100000:
            return unknown("Dependency traversal budget exceeded."), unknown("Catalog graph incomplete.")
        key, leaving = stack.pop()
        if leaving:
            visiting.discard(key)
            seen.add(key)
            continue
        if key in visiting:
            invalid.append("Reachable dependency cycle")
            continue
        if key in seen:
            continue
        visiting.add(key)
        if key[0] in resolved_versions and resolved_versions[key[0]] != key[1]:
            invalid.append("Competing transitive versions for a reachable skill")
        resolved_versions[key[0]] = key[1]
        stack.append((key, True))
        ds = entries[key]["dependencies"]
        keys = [(d["name"], d["version"]) for d in ds]
        if len(set(keys)) != len(keys) or len({k[0] for k in keys}) != len(keys):
            invalid.append("Duplicate or competing direct dependency declarations")
        for d in reversed(ds):
            child = (d["name"], d["version"])
            if child in entries:
                stack.append((child, False))
            elif d["required"]:
                (missing if complete else partial).append("Required dependency unresolved")
            elif not complete:
                partial.append("Optional dependency availability unknown")
    if invalid or missing:
        deps = check(False, "; ".join(sorted(set(invalid + missing))), "manifest.yaml")
    elif partial:
        deps = unknown("Incomplete catalog prevents complete reachable dependency resolution.")
    else:
        deps = check(True, "All declared reachable edges resolve or optional absence has a declared fallback; no reachable cycle in scope.", "manifest.yaml")
    if collision:
        overlap = check(False, "Same name/version has a different digest in catalog.", "manifest.yaml")
    elif not complete:
        overlap = unknown("Complete catalog scope unavailable; conflict absence cannot be established.")
    else:
        overlap = outcome(OK, "No conflicting exact name/version digest in declared scope; semantic overlap still requires review.",
                          [ev("catalog", "Declared scope checked: " + catalog.get("scope", "unspecified"), "context")])
    return deps, overlap


def inspect(inv, schemas, request, trusted_snapshot, executable=None):
    files = inv.files
    checks, limitations = {}, []
    def put(key, value):
        checks["V-SEF-" + key] = value
    data, body, offset = None, "", 0
    try:
        data, body, offset = frontmatter(files["SKILL.md"])
    except (KeyError, ValueError, UnicodeError, RecursionError):
        pass
    external = external_metadata(data, inv.root.name)
    official = reference_result(inv, executable) if data is not None else dict(
        status="unavailable", detail="Reference check not run on discovery metadata rejected by the safe parser.",
        executable_sha256=None, returncode=None)
    if external or official["status"] == "failed":
        put("FMT-001", check(False, "; ".join(external) or "Reference validator rejected metadata.", "SKILL.md"))
        agent_verdict = "failed"
    elif official["status"] != "passed":
        put("FMT-001", outcome(UNKNOWN, "Local external-format subset passed; official check unavailable or inconclusive.",
                               [ev("SKILL.md", "Local field checks passed.")]))
        agent_verdict = "inconclusive"
    else:
        put("FMT-001", check(True, "Local external-format checks and reference invocation passed.", "SKILL.md"))
        agent_verdict = "passed"
    put("FMT-007", check(True, official["detail"], "SKILL.md")
        if official["status"] in ("passed", "failed", "unavailable") else unknown(official["detail"]))
    ascii_ok = bool(data and isinstance(data.get("name"), str) and
                    re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["name"]))
    put("FMT-002", check(not external and ascii_ok and bool(body.strip()),
                          "SEF ASCII name, valid frontmatter and nonempty procedure required.", "SKILL.md"))
    put("FMT-008", check(not external, "Local optional field constraints checked; authorization needs semantic review.", "SKILL.md"))
    if not external and data and data.get("name") != unicodedata.normalize("NFKC", data["name"]):
        limitations.append("External name normalization differs; local SEF ASCII rule remains separate.")
    if len(body.splitlines()) + offset > 500:
        limitations.append("SKILL.md exceeds 500 lines; review signal only.")
    if official["status"] != "passed":
        limitations.append(official["detail"])

    known = {"manifest.yaml": "skill-manifest", "design-spec.json": "design-spec",
             "evals/cases.json": "evaluation-spec"}
    parsed, malformed, unsupported = {}, [], []
    for path, raw in sorted(files.items()):
        if not path.endswith((".json", ".yaml", ".yml")):
            continue
        try:
            value = parse_data(path, raw)
            parsed[path] = value
            if path in known and schemas.errors(known[path], value):
                malformed.append(ev(path, "Does not satisfy the applicable trusted schema."))
            if isinstance(value, dict) and "$schema" in value and raw not in schemas.raw.values():
                unsupported.append(ev(path, "Custom schema not trusted for execution; applicability needs review."))
        except (ValueError, RecursionError):
            malformed.append(ev(path, "Invalid or unsupported JSON/YAML."))
    def valid(path):
        return path in parsed and not schemas.errors(known[path], parsed[path])
    manifest = parsed["manifest.yaml"] if valid("manifest.yaml") else None
    design = parsed["design-spec.json"] if valid("design-spec.json") else None
    cases = parsed["evals/cases.json"] if valid("evals/cases.json") else None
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
                       and manifest["standards_version"] == request["audit_standards_version"]
                       and all(valid_version(d["version"]) for d in manifest["dependencies"])
                       and all(valid_version(d["version"]) for d in manifest["shared_resources"]))
    put("CON-006", check(manifest_ok, "Manifest schema, versions, selected standards and discovery consistency required.", "manifest.yaml"))
    if not manifest:
        limitations.append("No valid SEF manifest; selected audit standards still applied.")
    elif manifest["standards_version"] != request["audit_standards_version"]:
        limitations.append("Declared standards differ from selected bundled audit baseline; no migration assumed.")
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
    put("FMT-003", check(bool(manifest_ok and versions_valid and versions[0][0] == v),
                         "Discovery version, manifest and latest dated changelog must agree.", "CHANGELOG.md"))
    put("MNT-001", check(bool(manifest_ok and versions_valid and versions[0][0] == v
                              and versions[-1][0] == "1.0.0" and incidents.strip()),
                         "Initial version 1.0.0, current version record and incident tracker required.", "CHANGELOG.md"))
    required = ("SKILL.md", "manifest.yaml", "CHANGELOG.md", "INCIDENTS.md", "evals/cases.json")
    absent = [p for p in required if not files.get(p, b"").strip()]
    put("ARC-001", outcome(FAIL if absent else OK,
                           "Missing or empty mandatory artifacts." if absent else "Mandatory root and evaluation files present.",
                           [ev(p, "Required artifact absent or empty.") for p in absent] or
                           [ev("SKILL.md", "Required artifact set present.")]))
    handoff = request.get("candidate_handoff")
    handoff_ok = not handoff or (handoff["identity"] == identity and manifest is not None
        and handoff["dependencies"] == manifest["dependencies"])
    put("CON-007", check(bool(ascii_ok and observed_name == inv.root.name and valid_version(v) and handoff_ok),
                         "Complete content hash computed; name/version, supplied handoff identity and dependencies must match.", "SKILL.md"))
    defects = links(inv)
    put("FMT-006", outcome(FAIL if defects else OK,
                           "Broken/escaping literal Markdown links." if defects else "Literal local Markdown links resolve; dynamic paths and loading strategy need review.",
                           defects or [ev("SKILL.md", "Literal links checked.")]))
    # A declared $schema on an instance is not itself a schema. Arbitrary schema
    # resources or instance declarations remain unassessed unless bytes match a
    # trusted local schema. Never resolve a candidate-provided URI.
    if malformed:
        put("CON-010", outcome(FAIL, "Malformed data or failed trusted schema validation.", malformed))
    elif unsupported:
        put("CON-010", outcome(UNKNOWN, "Custom schema validation requires a separately trusted applicable schema.", unsupported))
    else:
        put("CON-010", check(True, "JSON/YAML parsed; known applicable contracts validated. Other applicability requires review.", "manifest.yaml"))
    if cases:
        ids = [c["id"] for c in cases["cases"]]
        unique = len(set(ids)) == len(ids)
        put("EVA-001", check(True, "Required positive behavior and negative activation cases present.", "evals/cases.json"))
        put("EVA-002", check(unique, "Case schema valid; case IDs must be unique.", "evals/cases.json"))
    else:
        for key in ("EVA-001", "EVA-002"):
            put(key, check(False, "Required proposed evaluation cases missing or invalid.", "evals/cases.json"))
    deps, overlap = dependencies(manifest, request, identity)
    put("ARC-004", deps)
    put("QUA-004", overlap)
    if not request.get("catalog") or not request["catalog"]["complete"]:
        limitations.append("Catalog scope incomplete; no absence-of-conflict assertion.")
    shared = manifest["shared_resources"] if manifest else None
    if shared is not None:
        failures, unresolved = [], []
        schema_paths = {s["path"] for s in shared if s["kind"] == "schema"}
        undeclared = [p for p in files if p.endswith(".schema.json") and p not in schema_paths]
        if undeclared:
            failures.extend(ev(p, "Schema file has no declared exact shared schema pin.") for p in undeclared[:64])
        seen_resources = set()
        for item in shared:
            path = item["path"]
            key = (item["kind"], item["name"])
            if key in seen_resources:
                failures.append(ev("manifest.yaml", "Duplicate shared resource declaration."))
            seen_resources.add(key)
            if path not in files and path not in inv.directories:
                failures.append(ev("manifest.yaml", "Declared shared resource not present."))
                continue
            if item["kind"] == "schema":
                if item["name"] not in schemas.raw or item["version"] != "1.0.0":
                    unresolved.append(ev(path, "Unsupported shared schema version/name."))
                elif files.get(path) != schemas.raw[item["name"]]:
                    failures.append(ev(path, "Shared schema differs from trusted exact version."))
            elif item["kind"] == "standards":
                prefix = path.rstrip("/") + "/"
                expected = {prefix + p: b for p, b in trusted_snapshot.items()}
                actual = {p: b for p, b in files.items() if p.startswith(prefix)}
                if item["version"] != request["audit_standards_version"] or actual != expected:
                    failures.append(ev("manifest.yaml", "Standards snapshot differs from pinned audit baseline."))
            else:
                unresolved.append(ev(path, "No trusted version inventory for this shared resource type."))
        pin_status = (outcome(FAIL, "Shared resource integrity/identity mismatch.", failures) if failures
                      else outcome(UNKNOWN, "Some resource pins lack trusted version evidence.", unresolved) if unresolved
                      else check(True, "Declared shared standards and schemas match trusted copies.", "manifest.yaml"))
        put("ARC-007", pin_status)
        schema_items = [s for s in shared if s["kind"] == "schema"]
        if schema_items or undeclared:
            put("CON-011", pin_status)
        else:
            put("CON-011", unknown("No declared shared schemas; applicability determined by inventory and review."))
    else:
        put("ARC-007", unknown("Shared resource declarations unavailable."))
        put("CON-011", unknown("Shared schema declarations unavailable."))
    put("RSK-004", check(bool(design), "Standard/Critical requires valid written design specification.", "design-spec.json"))
    critical = bool(design and design["failure_consequences"] and design["permissions"]
                    and design["design_approval"] and cases
                    and any(c["kind"] == "security" for c in cases["cases"])
                    and any(c["kind"] == "safety" for c in cases["cases"]))
    put("RSK-005", check(critical, "Critical design requires risk/permission/approval evidence and proposed safety/security scenarios.", "design-spec.json"))
    return dict(checks=checks, manifest=manifest, design=design, identity=identity,
                official=official, agent_verdict=agent_verdict, limitations=limitations,
                has_scripts=any(p.startswith("scripts/") for p in files),
                has_schema_files=any(p.endswith(".schema.json") for p in files))
