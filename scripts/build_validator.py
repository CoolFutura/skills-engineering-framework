"""Build the standalone Validator from canonical sources; never publish/install it."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills/skill-validator"
PIN = "ec59739607e6044f452817ce110ab8ac8c9a5653"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE / "scripts"))
from safeio import inventory
from contracts import Schemas, sha, pretty
from assessment import verify_policy
import standards


def build(output):
    output = Path(output).absolute()
    if output.name != "skill-validator" or output.exists() or output.is_symlink():
        raise ValueError("Output must be a new directory named skill-validator")
    if output.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError("Build outside the source repository")
    # Use exact Git object bytes from approved revision, not current standards.
    policy_raw = (SOURCE / "references/policy.json").read_bytes()
    policy = json.loads(policy_raw)
    if policy["standards_revision"] != PIN:
        raise ValueError("Unexpected standards pin")
    with tempfile.TemporaryDirectory(prefix="sef-build-") as tmp:
        baseline = Path(tmp) / "source"
        baseline.mkdir()
        names = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", PIN, "--",
             "standards", "docs/adr", "docs/ROADMAP.md", "SPECIFICATION.md"],
            cwd=ROOT, text=True).splitlines()
        for name in names:
            target = baseline / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(subprocess.check_output(
                ["git", "show", PIN + ":" + name], cwd=ROOT))
        registry = standards.check(baseline)
        verify_policy(policy, registry)
        stage = Path(tmp) / "skill-validator"
        source_inv = inventory(SOURCE)
        for name, raw in source_inv.files.items():
            if name.startswith("resources/") or "__pycache__" in Path(name).parts:
                raise ValueError("Generated artifacts must not be present in source")
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        # Standalone redistribution must carry the canonical MIT notice.
        if (stage / "LICENSE").exists():
            raise ValueError("LICENSE is generated from the canonical repository notice")
        (stage / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
        resources = stage / "resources"
        resources.mkdir()
        standards.snapshot(baseline, "1.0.0", resources / "baseline")
        schemas = Schemas(ROOT / "schemas")
        for name, raw in schemas.raw.items():
            target = resources / "schemas" / name / (schemas.versions[name] + ".schema.json")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        bundle = dict(schema_version="1.0.0", standards_revision=PIN,
                      snapshot_sha256=inventory(resources / "baseline").sha256,
                      schemas_sha256=inventory(resources / "schemas").sha256,
                      policy_sha256=sha(policy_raw), schema_pins=schemas.pins,
                      contract_set_sha256=schemas.set_sha256)
        (resources / "bundle.json").write_bytes(pretty(bundle))
        schemas.require("skill-manifest", json.loads((stage / "manifest.yaml").read_bytes()))
        schemas.require("design-spec", json.loads((stage / "design-spec.json").read_bytes()))
        schemas.require("evaluation-spec", json.loads((stage / "evals/cases.json").read_bytes()))
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(stage, output)
    return inventory(output).sha256


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    print("Built candidate SHA-256:", build(args.output))


if __name__ == "__main__":
    main()
