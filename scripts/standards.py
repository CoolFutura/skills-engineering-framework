"""Generate/check canonical standards registry and build local snapshots."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = {
    "agent-skills-format": "FMT", "design-principles": "DES",
    "architecture": "ARC", "qualification": "QUA",
    "requirement-elicitation": "ELI", "contracts": "CON",
    "rigor-and-risk": "RSK", "maintenance": "MNT",
    "evaluation": "EVA", "quality-rubric": "QLT",
}
REQUIRED = {"README.md", "CHANGELOG.md", "INCIDENTS.md", "sources.md", "VERSION"}
HEADER = re.compile(r"^## (SEF-[A-Z]+-\d{3}) — (.+)$")
RULE = re.compile(r"^(MUST NOT|MUST|SHOULD|MAY) — (.+)$")
SOURCE = re.compile(r"sections ([\d.,]+); ADR ([\d,]+)\.")
VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")

def collect(root=ROOT):
    folder = root / "standards"
    version = (folder / "VERSION").read_text().strip()
    if not VERSION.fullmatch(version):
        raise ValueError("Invalid standards version")
    for name in REQUIRED:
        if not (folder / name).is_file() or not (folder / name).stat().st_size:
            raise ValueError("Missing or empty " + name)
    rules = {}
    for name, namespace in DOMAINS.items():
        path = folder / (name + ".md")
        content = path.read_text(encoding="utf-8")
        if f"Standards version: {version} (candidate)" not in content:
            raise ValueError("Version mismatch: " + name)
        source = SOURCE.search(content)
        if not source:
            raise ValueError("Missing source mapping: " + name)
        sections, adrs = source.groups()
        for adr in adrs.split(","):
            if not list((root / "docs" / "adr").glob("ADR-" + adr + "-*.md")):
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
                    text=body, path="standards/" + name + ".md",
                    source_sections=sections, adrs=["ADR-" + a for a in adrs.split(",")])
                pending = None
                count += 1
            elif RULE.fullmatch(line):
                raise ValueError("Unidentified normative rule: " + line)
        if pending or not count:
            raise ValueError("Empty rule or domain: " + name)
    for path in folder.glob("*.md"):
        for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("#"):
                target = (path.parent / link.split("#")[0]).resolve()
                if not target.exists() or not target.is_relative_to(root.resolve()):
                    raise ValueError("Broken or external relative link: " + link)
    return dict(standards_version=version, rules=[rules[k] for k in sorted(rules)])

def serialized(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

def check(root=ROOT):
    data = collect(root)
    if (root / "standards" / "registry.json").read_text(encoding="utf-8") != serialized(data):
        raise ValueError("Registry is stale; run generate")
    return data

def snapshot(root, version, output):
    data = check(root)
    if version != data["standards_version"]:
        raise ValueError("Requested version does not match source")
    source = root / "standards"
    output = Path(output)
    if output.resolve().is_relative_to(source.resolve()):
        raise ValueError("Snapshot cannot be built inside canonical standards")
    output.mkdir(parents=True, exist_ok=False)
    names = sorted(REQUIRED | {d + ".md" for d in DOMAINS} | {"registry.json"})
    hashes = {}
    for name in names:
        raw = (source / name).read_bytes()
        (output / name).write_bytes(raw)
        hashes[name] = hashlib.sha256(raw).hexdigest()
    (output / "inventory.json").write_text(serialized(dict(
        standards_version=version, sha256=hashes)), encoding="utf-8")
    return hashes

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate")
    sub.add_parser("check")
    snap = sub.add_parser("snapshot")
    snap.add_argument("--version", required=True)
    snap.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "generate":
            data = collect()
            (ROOT / "standards" / "registry.json").write_text(serialized(data), encoding="utf-8")
        elif args.command == "check":
            data = check()
        else:
            hashes = snapshot(ROOT, args.version, args.output)
            print(f"Snapshot: {len(hashes)} files")
            return 0
        print(f"{len(data['rules'])} rules; standards {data['standards_version']}")
        return 0
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
