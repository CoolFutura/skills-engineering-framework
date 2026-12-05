import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from scripts import standards


class StandardsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copytree(standards.ROOT / "standards", self.root / "standards")
        shutil.copytree(standards.ROOT / "docs", self.root / "docs")
        shutil.copyfile(standards.ROOT / "SPECIFICATION.md", self.root / "SPECIFICATION.md")
        # Only disposable copies are made writable; source may be read-only.
        for path in self.root.rglob("*"):
            path.chmod(path.stat().st_mode | (0o700 if path.is_dir() else 0o600))

    def tearDown(self):
        self.tmp.cleanup()

    def append(self, name, content):
        path = self.root / name
        path.write_text(path.read_text(encoding="utf-8") + content, encoding="utf-8")

    def replace(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_registry(self):
        data = standards.check(self.root)
        self.assertEqual(len(data["rules"]), 101)
        self.assertEqual(len({r["id"] for r in data["rules"]}), 101)
        self.assertEqual(data["standards_version"], "1.0.0")

    def test_normative_strengths(self):
        rules = {r["id"]: r for r in standards.check(self.root)["rules"]}
        for ident, strength in {
            "SEF-ARC-012": "SHOULD", "SEF-ARC-013": "MUST NOT",
            "SEF-CON-004": "SHOULD", "SEF-CON-010": "MUST",
            "SEF-CON-011": "MUST", "SEF-FMT-009": "MUST",
        }.items():
            self.assertEqual(rules[ident]["strength"], strength)

    def test_duplicate(self):
        self.append("standards/contracts.md", "\n## SEF-CON-001 — Duplicate\n\nMUST — Duplicate.\n")
        with self.assertRaises(ValueError):
            standards.collect(self.root)

    def test_stale_registry(self):
        (self.root / "standards/registry.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            standards.check(self.root)

    def test_missing_document(self):
        (self.root / "standards/qualification.md").unlink()
        with self.assertRaises(OSError):
            standards.check(self.root)

    def test_broken_link(self):
        self.append("standards/contracts.md", "\n[missing](missing.md)\n")
        with self.assertRaises(ValueError):
            standards.collect(self.root)

    def test_source_section(self):
        self.replace("standards/contracts.md", "sections 4.2,4.3,11;", "sections 4.2,4.3,999;")
        with self.assertRaisesRegex(ValueError, "Unknown specification section"):
            standards.collect(self.root)

    def test_duplicate_adr(self):
        source = self.root / "docs/adr/ADR-003-interface-contracts.md"
        shutil.copyfile(source, self.root / "docs/adr/ADR-003-duplicate.md")
        with self.assertRaisesRegex(ValueError, "duplicate ADR"):
            standards.collect(self.root)

    def test_missing_adr(self):
        (self.root / "docs/adr/ADR-003-interface-contracts.md").unlink()
        with self.assertRaisesRegex(ValueError, "Missing baseline ADR"):
            standards.collect(self.root)

    def test_unregistered_document(self):
        (self.root / "standards/extra.md").write_text(
            "## SEF-NEW-001 — New\n\nMUST — New rule.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unregistered standards document"):
            standards.collect(self.root)

    def test_rule_in_support_document(self):
        self.append("standards/README.md", "\nMUST — An unregistered rule.\n")
        with self.assertRaisesRegex(ValueError, "Normative rule in support document"):
            standards.collect(self.root)

    def test_publication_state_independent(self):
        self.replace("standards/README.md", "1.0.0 (candidate, not released)", "1.0.0 (reviewed)")
        self.assertEqual(standards.check(self.root)["standards_version"], "1.0.0")

    def test_version_mismatch(self):
        self.replace("standards/contracts.md", "Standards version: 1.0.0", "Standards version: 2.0.0")
        with self.assertRaisesRegex(ValueError, "Version mismatch"):
            standards.collect(self.root)

    def test_local_link_omitted_from_snapshot(self):
        (self.root / "extra.md").write_text("not included", encoding="utf-8")
        self.append("standards/contracts.md", "\n[extra](../extra.md)\n")
        with self.assertRaisesRegex(ValueError, "Link target omitted"):
            standards.collect(self.root)

    def test_snapshot_reproducible(self):
        a, b = self.root / "a", self.root / "b"
        hashes = standards.snapshot(self.root, "1.0.0", a)
        standards.snapshot(self.root, "1.0.0", b)
        self.assertEqual((a / "inventory.json").read_bytes(), (b / "inventory.json").read_bytes())
        for name, digest in hashes.items():
            self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())
            self.assertEqual(hashlib.sha256((a / name).read_bytes()).hexdigest(), digest)
        self.assertEqual(standards.verify_snapshot(a), hashes)
        with self.assertRaises(FileExistsError):
            standards.snapshot(self.root, "1.0.0", a)
        with self.assertRaises(ValueError):
            standards.snapshot(self.root, "9.0.0", self.root / "wrong")

    def test_snapshot_isolated(self):
        with tempfile.TemporaryDirectory() as independent:
            output = Path(independent) / "snapshot"
            hashes = standards.snapshot(self.root, "1.0.0", output)
            data = standards.check(output)
            self.assertEqual(len(data["rules"]), 101)
            for rule in data["rules"]:
                self.assertTrue((output / rule["path"]).is_file())
            self.assertTrue((output / "SPECIFICATION.md").is_file())
            self.assertTrue((output / "docs/ROADMAP.md").is_file())
            self.assertTrue((output / "docs/adr/ADR-003-interface-contracts.md").is_file())
            self.assertIn("standards/registry.json", hashes)
            self.assertEqual(standards.verify_snapshot(output), hashes)

    def test_snapshot_tampered(self):
        output = self.root / "snapshot"
        standards.snapshot(self.root, "1.0.0", output)
        (output / "standards/README.md").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "inventory hash mismatch"):
            standards.verify_snapshot(output)

    def test_snapshot_missing_file(self):
        output = self.root / "snapshot"
        standards.snapshot(self.root, "1.0.0", output)
        (output / "standards/qualification.md").unlink()
        with self.assertRaisesRegex(ValueError, "file set mismatch"):
            standards.verify_snapshot(output)

    def test_snapshot_extra_file(self):
        output = self.root / "snapshot"
        standards.snapshot(self.root, "1.0.0", output)
        (output / "extra.txt").write_text("unlisted", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "file set mismatch"):
            standards.verify_snapshot(output)

    def test_snapshot_inventory_version(self):
        output = self.root / "snapshot"
        standards.snapshot(self.root, "1.0.0", output)
        inventory = output / "inventory.json"
        data = json.loads(inventory.read_text(encoding="utf-8"))
        data["standards_version"] = "9.0.0"
        inventory.write_text(standards.serialized(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "inventory version mismatch"):
            standards.verify_snapshot(output)

    def test_snapshot_symlink(self):
        output = self.root / "snapshot"
        standards.snapshot(self.root, "1.0.0", output)
        path = output / "extra.txt"
        try:
            path.symlink_to(output / "standards/VERSION")
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation not available")
        with self.assertRaisesRegex(ValueError, "Unexpected snapshot entry"):
            standards.verify_snapshot(output)

    def test_snapshot_not_in_canonical_sources(self):
        with self.assertRaisesRegex(ValueError, "canonical standards or provenance"):
            standards.snapshot(self.root, "1.0.0", self.root / "docs" / "snapshot")


if __name__ == "__main__":
    unittest.main()
