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

    def tearDown(self):
        self.tmp.cleanup()

    def test_registry(self):
        data = standards.check(self.root)
        self.assertGreater(len(data["rules"]), 0)

    def test_duplicate(self):
        path = self.root / "standards" / "contracts.md"
        path.write_text(path.read_text() + "\n## SEF-CON-001 — Duplicate\n\nMUST — Duplicate.\n")
        with self.assertRaises(ValueError):
            standards.collect(self.root)

    def test_stale_registry(self):
        path = self.root / "standards" / "registry.json"
        path.write_text("{}")
        with self.assertRaises(ValueError):
            standards.check(self.root)

    def test_missing_document(self):
        (self.root / "standards" / "qualification.md").unlink()
        with self.assertRaises(OSError):
            standards.check(self.root)

    def test_broken_link(self):
        path = self.root / "standards" / "contracts.md"
        path.write_text(path.read_text() + "\n[missing](missing.md)\n")
        with self.assertRaises(ValueError):
            standards.collect(self.root)

    def test_snapshot_reproducible(self):
        a, b = self.root / "a", self.root / "b"
        hashes = standards.snapshot(self.root, "1.0.0", a)
        standards.snapshot(self.root, "1.0.0", b)
        self.assertEqual((a / "inventory.json").read_bytes(), (b / "inventory.json").read_bytes())
        for name, digest in hashes.items():
            self.assertEqual((a / name).read_bytes(), (b / name).read_bytes())
            self.assertEqual(hashlib.sha256((a / name).read_bytes()).hexdigest(), digest)
        with self.assertRaises(FileExistsError):
            standards.snapshot(self.root, "1.0.0", a)
        with self.assertRaises(ValueError):
            standards.snapshot(self.root, "9.0.0", self.root / "wrong")

if __name__ == "__main__":
    unittest.main()
