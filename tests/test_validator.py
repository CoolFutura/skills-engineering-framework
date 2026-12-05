"""Deterministic tests; synthetic semantic decisions are not behavioral evidence."""
import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/skill-validator/scripts"))
from safeio import inventory, content_digest, UnsafePackage
from contracts import parse_data, canonical, sha, pretty
from assessment import scoring, classify, accept_review
from inspect_package import dependencies, OK, PART, FAIL, UNKNOWN, NA
from validate import load_resources, run, render, review_template


class ValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = Path(os.environ["SEF_TEST_BUNDLE"])
        cls.resources = load_resources(cls.bundle)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.pkg = self.root / "sample"
        self.pkg.mkdir()
        (self.pkg / "SKILL.md").write_text(
            '---\nname: sample\ndescription: Inspect a sample.\nmetadata:\n  version: "1.0.0"\n---\n# Procedure\nRead public data.\n',
            encoding="utf-8")
        self.request = dict(schema_version="1.0.0", package_directory=str(self.pkg),
                            audit_standards_version="1.0.0", role="ordinary",
                            context_notes=[], catalog=None)

    def tearDown(self):
        self.temp.cleanup()

    def test_identity_order_and_hidden(self):
        (self.pkg / ".hidden").write_bytes(b"x")
        first = inventory(self.pkg)
        self.assertEqual(first.sha256, content_digest(dict(reversed(list(first.files.items())))))
        (self.pkg / ".hidden").write_bytes(b"y")
        self.assertNotEqual(first.sha256, inventory(self.pkg).sha256)

    def test_symlink_and_hardlink(self):
        link = self.pkg / "link"
        link.symlink_to(self.root)
        with self.assertRaises(UnsafePackage):
            inventory(self.pkg)
        link.unlink()
        os.link(self.pkg / "SKILL.md", link)
        with self.assertRaises(UnsafePackage):
            inventory(self.pkg)

    def test_duplicate_and_unsafe_yaml(self):
        for data in (b"a: 1\na: 2", b"a: &a [1]\nb: *a", b"a: !!python/object/apply:os.system [echo]"):
            with self.assertRaises(ValueError):
                parse_data("sample.yaml", data)
        with self.assertRaises(ValueError):
            parse_data("sample.json", b'{"a":1,"a":2}')

    def test_external_partial_and_no_mutation(self):
        before = inventory(self.pkg).sha256
        report, inv = run(self.request, self.resources)
        self.resources["schemas"].require("validation-report", report)
        self.assertEqual(before, inventory(self.pkg).sha256)
        self.assertEqual(inv.sha256, before)
        self.assertNotEqual(report["verdicts"]["global"], "passed")
        self.assertEqual(report["verdicts"]["agent_skills"], "inconclusive")
        self.assertEqual(report["risk"]["effective"], "critical")
        self.assertIn(b"JSON is authoritative", render(report))
        by_id = {c["id"]: c for c in report["controls"]}
        self.assertNotEqual(by_id["V-SEF-QUA-004"]["status"], OK)
        self.assertEqual(by_id["V-SEF-CON-006"]["status"], FAIL)

    def test_unsafe_package_report(self):
        (self.pkg / "link").symlink_to(self.root)
        report, inv = run(self.request, self.resources)
        self.assertIsNone(inv)
        self.assertIsNone(report["identity"])
        self.assertEqual(report["verdicts"]["global"], "failed")

    def test_stale_review(self):
        report, inv = run(self.request, self.resources)
        review = review_template(report, self.resources["policy"])
        review["package_sha256"] = "0" * 64
        result, _ = run(self.request, self.resources, review)
        self.assertEqual(result["review"]["status"], "rejected")

    def test_score_and_coverage(self):
        policy = self.resources["policy"]
        controls = [dict(id=c["id"], status=OK) for c in policy["controls"]]
        result, score, cover = scoring(policy, controls, "critical")
        self.assertEqual(result["score"], 100)
        self.assertTrue(score and cover)
        for c in controls:
            c["status"] = UNKNOWN
        result, score, cover = scoring(policy, controls, "basic")
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["coverage"], 0)
        self.assertFalse(score or cover)
        for c in controls:
            c["status"] = NA
        result, score, cover = scoring(policy, controls, "basic")
        self.assertIsNone(result["score"])
        self.assertFalse(score or cover)
        for c in controls:
            c["status"] = PART
        result, score, cover = scoring(policy, controls, "basic")
        self.assertEqual(result["score"], 50)
        self.assertEqual(result["coverage"], 100)

    def test_risk_triggers(self):
        policy = self.resources["policy"]
        review = {"risk": {k: {"trigger": v["basic"][0], "reason": "Synthetic fixture",
                              "evidence": [{"source":"package","location":"SKILL.md","detail":"Synthetic fixture"}]}
                           for k, v in policy["risk_triggers"].items()}}
        risk, check = classify(policy, {"criticality":"basic"}, review)
        self.assertEqual(risk["effective"], "basic")
        self.assertEqual(check["status"], OK)
        review["risk"]["financial_exposure"]["trigger"] = policy["risk_triggers"]["financial_exposure"]["critical"][0]
        risk, check = classify(policy, {"criticality":"basic"}, review)
        self.assertEqual(risk["effective"], "critical")
        self.assertEqual(check["status"], FAIL)

    def test_cycle(self):
        def dep(n):
            return dict(name=n, version="1.0.0", required=True, reason="fixture")
        manifest = dict(name="sample", version="1.0.0", dependencies=[dep("other")])
        req = dict(catalog=dict(complete=True, entries=[
            dict(name="other", version="1.0.0", sha256="a"*64, dependencies=[dep("sample")])]))
        check, overlap = dependencies(manifest, req, dict(sha256="b"*64))
        self.assertEqual(check["status"], FAIL)

    def test_policy_coverage(self):
        self.assertEqual(len(self.resources["rules"]), 101)
        self.assertEqual(len(self.resources["policy"]["controls"]), 101)
        self.assertEqual(sum(c["weight"] for c in self.resources["policy"]["criteria"]), 100)


if __name__ == "__main__":
    unittest.main()
