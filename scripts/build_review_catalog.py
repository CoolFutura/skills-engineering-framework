#!/usr/bin/env python3
"""Derive a provisional external review catalog from authorized package bytes.

Uses the existing validation-request catalog contract, not the future
lifecycle catalog. Never discovers, executes or mutates a candidate.
"""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/skill-validator/scripts"))

from contracts import Schemas, WorkBudget, frontmatter, parse_data, pretty
from inspect_package import required_metadata
from safeio import absolute, inventory, outside, write_new_directory

MAX_PACKAGES = 128
MAX_CATALOG_BYTES = 16 * 1024 * 1024


def entry(path, schemas):
    inv = inventory(path)
    budget = WorkBudget()
    manifest = schemas.require("skill-manifest", parse_data("manifest.yaml", inv.files["manifest.yaml"], budget))
    discovery, _, _ = frontmatter(inv.files["SKILL.md"], budget)
    metadata = discovery.get("metadata")
    if (required_metadata(discovery, inv.root.name)
            or not isinstance(metadata, dict)
            or manifest["name"] != discovery.get("name")
            or manifest["version"] != metadata.get("version")):
        raise ValueError("Catalog package discovery and manifest identity must agree")
    result = dict(name=manifest["name"], version=manifest["version"],
                  sha256=inv.sha256, description=discovery["description"],
                  dependencies=manifest["dependencies"])
    again = inventory(path)
    if again.sha256 != inv.sha256 or again.directories != inv.directories:
        raise ValueError("Catalog package changed during inventory")
    return result


def build(packages, output, source, scope, complete=False, pending=()):
    if not 1 <= len(packages) <= MAX_PACKAGES:
        raise ValueError("Supply 1 to 128 actual package directories")
    if not source.strip() or not scope.strip() or any(not item.strip() for item in pending):
        raise ValueError("Explicit nonempty catalog scope/source and pending names required")
    if complete and pending:
        raise ValueError("Pending packages contradict asserted completeness")
    paths = [absolute(p) for p in packages]
    # Check every output boundary before opening any candidate.
    for path in paths:
        outside(output, path)
    schemas = Schemas(ROOT / "schemas")
    entries, keys = [], set()
    for path in paths:
        item = entry(path, schemas)
        key = (item["name"], item["version"])
        if key in keys:
            raise ValueError("Duplicate or ambiguous exact name/version in catalog scope")
        keys.add(key)
        entries.append(item)
    entries.sort(key=lambda e: (e["name"], e["version"]))
    declared_scope = scope
    if pending:
        declared_scope += "; Pending unavailable packages or scope: " + "; ".join(pending)
    catalog = dict(complete=bool(complete), entries=entries, source=source, scope=declared_scope)
    # Validate exactly the already established request interface. This
    # temporary wrapper is not a validation run and is not emitted.
    schemas.require("validation-request", dict(schema_version="1.0.0",
        package_directory=str(paths[0]), audit_standards_version="1.0.0",
        role="unknown", context_notes=[], catalog=catalog))
    raw = pretty(catalog)
    if len(raw) > MAX_CATALOG_BYTES:
        raise ValueError("Catalog exceeds supported serialized size")
    # Repeat inventory after processing the entire scope to avoid silently
    # emitting stale identities when an earlier package changed.
    for path in paths:
        inv = inventory(path)
        matches = [item for item in entries if item["name"] == path.name and item["sha256"] == inv.sha256]
        if len(matches) != 1:
            raise ValueError("Catalog package identity changed before publication")
    write_new_directory(output, paths[0], {"catalog.json": raw})
    return catalog


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", action="append", required=True, help="Authorized quiescent built-package directory; repeatable")
    parser.add_argument("--output", required=True, help="Fresh external output directory with an existing parent")
    parser.add_argument("--source", required=True, help="Explicit provenance of supplied package scope")
    parser.add_argument("--scope", required=True, help="Exact authorized project/review scope")
    parser.add_argument("--pending", action="append", default=[], help="Unavailable package or scope; repeatable")
    parser.add_argument("--complete", action="store_true", help="Explicit caller assertion of complete stated scope; forbidden with pending items")
    args = parser.parse_args()
    try:
        catalog = build(args.package, args.output, args.source, args.scope, args.complete, args.pending)
    except (OSError, ValueError, KeyError) as exc:
        # Do not expose candidate contents or misleading partial catalog output.
        print("Catalog generation refused: " + type(exc).__name__ + ". Check package identity, supported scope, metadata and output permissions.", file=sys.stderr)
        return 2
    print("Catalog generated: " + str(len(catalog["entries"])) + " actual entries; scope complete=" + str(catalog["complete"]).lower())
    return 0


if __name__ == "__main__":
    sys.exit(main())
