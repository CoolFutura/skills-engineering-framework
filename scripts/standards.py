"""Generate/check the canonical registry and build/verify local snapshots."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = {
    "agent-skills-format": "FMT", "design-principles": "DES",
    "architecture": "ARC", "qualification": "QUA",
    "requirement-elicitation": "ELI", "contracts": "CON",
    "rigor-and-risk": "RSK", "maintenance": "MNT",
    "evaluation": "EVA", "quality-rubric": "QLT",
}
REQUIRED = {"README.md", "CHANGELOG.md", "INCIDENTS.md", "sources.md", "VERSION"}
HEADER = re.compile(r"^## (SEF-[A-Z]+-[0-9]{3}) — (.+)$")
RULE = re.compile(r"^(MUST NOT|MUST|SHOULD|MAY) — (.+)$")
SOURCE = re.compile(r"sections ([0-9.,]+); ADR ([0-9,]+)\.")
SECTION = re.compile(r"^#{2,6} ([0-9]+(?:\.[0-9]+)*)(?:\.)? ", re.MULTILINE)
ADR = re.compile(r"ADR-([0-9]{3})-.+\.md")
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def require_file(root, name):
    """Resolve only declared, ordinary files inside an already resolved root."""
    path = root / name
    if not path.is_file():
        raise FileNotFoundError("Missing required file: " + name)
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Symlink or noncanonical path: " + name)
    return path


def standards_paths():
    return {"standards/" + name for name in
            REQUIRED | {d + ".md" for d in DOMAINS} | {"registry.json"}}


def provenance_paths(root):
    paths = {"SPECIFICATION.md", "docs/ROADMAP.md"}
    ids = set()
    for path in sorted((root / "docs" / "adr").glob("ADR-*.md")):
        match = ADR.fullmatch(path.name)
        if not match or match[1] in ids:
            raise ValueError("Invalid or duplicate ADR identifier: " + path.name)
        ids.add(match[1])
        paths.add(path.relative_to(root).as_posix())
    if not {f"{n:03d}" for n in range(1, 10)} <= ids:
        raise ValueError("Missing baseline ADR")
    for name in paths:
        require_file(root, name)
    return paths, ids


def snapshot_paths(root):
    provenance, _ = provenance_paths(root)
    return sorted(standards_paths() | provenance)


def check_document_set(root):
    declared = standards_paths()
    folder = root / "standards"
    for path in folder.rglob("*.md"):
        name = path.relative_to(root).as_posix()
        if name not in declared:
            raise ValueError("Unregistered standards document: " + name)
    for name in REQUIRED:
        path = require_file(root, "standards/" + name)
        if not path.stat().st_size:
            raise ValueError("Empty supporting file: " + name)
        if name.endswith(".md"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("## SEF-") or RULE.fullmatch(line):
                    raise ValueError("Normative rule in support document: " + name)


def check_links(root, paths):
    """Check simple inline local document paths, not anchors or remote URLs."""
    declared = set(paths)
    for name in sorted(declared):
        if not name.endswith(".md"):
            continue
        path = require_file(root, name)
        for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            if Path(unquote(url.path)).is_absolute():
                raise ValueError("Absolute local link: " + link)
            target = (path.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(root) or not target.exists():
                raise ValueError("Broken or external relative link: " + name + ": " + link)
            relative = target.relative_to(root).as_posix()
            if relative not in declared and not (
                target.is_dir() and any(p.startswith(relative + "/") for p in declared)
            ):
                raise ValueError("Link target omitted from snapshot: " + name + ": " + link)


def collect(root=ROOT):
    root = Path(root).resolve()
    check_document_set(root)
    version = require_file(root, "standards/VERSION").read_text(encoding="utf-8").strip()
    if not VERSION.fullmatch(version):
        raise ValueError("Invalid standards version")
    provenance, adr_ids = provenance_paths(root)
    sections = set(SECTION.findall(require_file(root, "SPECIFICATION.md").read_text(encoding="utf-8")))
    rules = {}
    for name, namespace in DOMAINS.items():
        relative = "standards/" + name + ".md"
        content = require_file(root, relative).read_text(encoding="utf-8")
        versions = re.findall(r"^Standards version: (.+)$", content, re.MULTILINE)
        if versions != [version]:
            raise ValueError("Version mismatch: " + name)
        sources = SOURCE.findall(content)
        if len(sources) != 1:
            raise ValueError("Missing or ambiguous source mapping: " + name)
        source_sections, adrs = sources[0]
        for section in source_sections.split(","):
            if section not in sections:
                raise ValueError("Unknown specification section: " + section)
        if len(set(adrs.split(","))) != len(adrs.split(",")):
            raise ValueError("Duplicate ADR reference: " + name)
        for adr in adrs.split(","):
            if adr not in adr_ids:
                raise ValueError("Unknown ADR: " + adr)
        pending = None
        count = 0
        for line in content.splitlines():
            if line.startswith("## SEF-"):
                match = HEADER.fullmatch(line)
                if not match or pending:
                    raise ValueError("Malformed or empty rule: " + line)
                ident, title = match.groups()
                if not ident.startswith("SEF-" + namespace + "-") or ident in rules:
                    raise ValueError("Invalid namespace or duplicate ID: " + ident)
                pending = (ident, title)
            elif line.strip() and pending:
                match = RULE.fullmatch(line)
                if not match:
                    raise ValueError("Missing rule text: " + pending[0])
                strength, body = match.groups()
                ident, title = pending
                rules[ident] = dict(id=ident, strength=strength, title=title,
                    text=body, path=relative, source_sections=source_sections,
                    adrs=["ADR-" + a for a in adrs.split(",")])
                pending = None
                count += 1
            elif RULE.fullmatch(line):
                raise ValueError("Unidentified normative rule: " + line)
        if pending or not count:
            raise ValueError("Empty rule or domain: " + name)
    check_links(root, standards_paths() | provenance)
    return dict(standards_version=version, rules=[rules[k] for k in sorted(rules)])


def serialized(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def check(root=ROOT):
    root = Path(root).resolve()
    data = collect(root)
    if require_file(root, "standards/registry.json").read_text(encoding="utf-8") != serialized(data):
        raise ValueError("Registry is stale; run generate")
    return data


def verify_snapshot(root):
    root = Path(root).resolve()
    expected = set(snapshot_paths(root))
    actual = set()
    for path in root.rglob("*"):
        if path.is_symlink() or (not path.is_dir() and not path.is_file()):
            raise ValueError("Unexpected snapshot entry: " + path.relative_to(root).as_posix())
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    if actual != expected | {"inventory.json"}:
        raise ValueError("Snapshot file set mismatch")
    inventory = json.loads(require_file(root, "inventory.json").read_text(encoding="utf-8"))
    if not isinstance(inventory, dict) or set(inventory) != {"standards_version", "sha256"}:
        raise ValueError("Invalid snapshot inventory")
    hashes = {name: hashlib.sha256(require_file(root, name).read_bytes()).hexdigest()
              for name in sorted(expected)}
    if inventory["sha256"] != hashes:
        raise ValueError("Snapshot inventory hash mismatch")
    data = check(root)
    if inventory["standards_version"] != data["standards_version"]:
        raise ValueError("Snapshot inventory version mismatch")
    return hashes


def snapshot(root, version, output):
    root = Path(root).resolve()
    data = check(root)
    if version != data["standards_version"]:
        raise ValueError("Requested version does not match source")
    output = Path(output)
    if output.exists() or output.is_symlink():
        raise FileExistsError(str(output))
    output = output.resolve()
    if any(output.is_relative_to(root / folder) for folder in ("standards", "docs")):
        raise ValueError("Snapshot cannot be built inside canonical standards or provenance")
    names = snapshot_paths(root)
    output.mkdir(parents=True, exist_ok=False)
    try:
        hashes = {}
        for name in names:
            raw = require_file(root, name).read_bytes()
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            hashes[name] = hashlib.sha256(raw).hexdigest()
        (output / "inventory.json").write_text(serialized(dict(
            standards_version=version, sha256=hashes)), encoding="utf-8")
        verify_snapshot(output)
    except Exception:
        # Only remove the new directory created by this invocation.
        shutil.rmtree(output)
        raise
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate")
    sub.add_parser("check")
    snap = sub.add_parser("snapshot")
    snap.add_argument("--version", required=True)
    snap.add_argument("--output", required=True, type=Path)
    verify = sub.add_parser("verify-snapshot")
    verify.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "generate":
            data = collect()
            (ROOT / "standards" / "registry.json").write_text(serialized(data), encoding="utf-8")
        elif args.command == "check":
            data = check()
        elif args.command == "snapshot":
            hashes = snapshot(ROOT, args.version, args.output)
            print(f"Snapshot verified: {len(hashes)} files")
            return 0
        else:
            hashes = verify_snapshot(args.root)
            print(f"Snapshot verified: {len(hashes)} files")
            return 0
        print(f"{len(data['rules'])} rules; standards {data['standards_version']}")
        return 0
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
