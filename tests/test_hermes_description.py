"""Subprocess tests; set SEF_HERMES_YAML to trusted v0.23.6 hermes_yaml.py.

Use a provisioned interpreter with Hermes' ruamel.yaml dependency. No install or host writes.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "assets/check-hermes-description.py"
BODY = "# Agenda\n\nPreserve topics and their order. Never schedule meetings. Do not summarize notes.\n"


def candidate(description_yaml, body=BODY):
    return ("---\nname: meeting-agenda\ndescription: " + description_yaml + "\n---\n\n" + body).encode("utf-8")


class HermesDescriptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ.get("SEF_HERMES_YAML")
        if not path or not Path(path).is_absolute() or not Path(path).is_file():
            raise RuntimeError("Set SEF_HERMES_YAML to the absolute trusted v0.23.6 hermes_yaml.py path")
        cls.parser = path

    def check(self, data, status, length=None, parser=None):
        run = subprocess.run([sys.executable, "-I", "-B", str(CHECK), parser or self.parser],
                             input=data, capture_output=True, check=False)
        result = json.loads(run.stdout)
        self.assertEqual(run.returncode, {"PASS": 0, "FAIL": 1, "UNASSESSED": 2}[status], run.stdout)
        self.assertEqual(result["status"], status)
        self.assertEqual(result["limit"], 60)
        self.assertEqual(result["sha256"], hashlib.sha256(data).hexdigest())
        if length is not None:
            self.assertEqual(result["length"], length)
        return result

    def test_exact_boundaries_and_unicode(self):
        for n in (59, 60, 61):
            with self.subTest(n=n):
                self.check(candidate('"' + "é" * n + '"'), "PASS" if n <= 60 else "FAIL", n)
        self.check(candidate('"' + "😀" * 60 + '"'), "PASS", 60)

    def test_realistic_create_and_corrected_update(self):
        long = "Convert an ordered list of topics into a numbered meeting agenda. Use for agenda preparation, not meeting scheduling or note summarization."
        short = "Prepare numbered agendas from ordered meeting topics."
        self.check(candidate(long), "FAIL", len(long))
        self.check(candidate(long, BODY + "Include an owner if supplied.\n"), "FAIL", len(long))
        corrected = candidate(short)
        self.check(corrected, "PASS", len(short))
        self.check(candidate(short, BODY + "Include an owner if supplied.\n"), "PASS", len(short))
        # Literal preservation evidence, not a semantic/activation test.
        self.assertIn(b"Never schedule meetings.", corrected)
        self.assertIn(b"Do not summarize notes.", corrected)

    def test_folded_yaml_is_counted_after_parsing(self):
        self.check(candidate(">-\n  " + "a" * 30 + "\n  " + "b" * 29), "PASS", 60)
        self.check(candidate(">-\n  " + "a" * 30 + "\n  " + "b" * 30), "FAIL", 61)

    def test_literal_clip_counts_physical_newline(self):
        result = self.check(candidate("|\n  " + "a" * 60), "FAIL", 61)
        self.assertEqual(result["native_untrimmed_length"], 60)

    def test_invalid_or_non_string_description(self):
        for value in ("null", "123", "[]", "{}", '""', '"   "', '"unclosed', "true", "y", "n"):
            with self.subTest(value=value):
                self.check(candidate(value), "FAIL")
        self.check(b"# Missing frontmatter\n", "FAIL")
        self.check(b"---\nname: meeting-agenda\n---\n# Missing description\n", "FAIL")
        self.check(candidate('"y"'), "PASS", 1)

    def test_duplicate_keys_in_both_orders_and_identical(self):
        long, short = "a" * 61, "Short."
        for first, last in ((long, short), (short, long), (short, short)):
            with self.subTest(first=first, last=last):
                result = self.check(candidate(first + "\ndescription: " + last), "FAIL")
                self.assertNotIn("length", result)

    def test_conservative_untrimmed_count(self):
        self.check(candidate('" ' + "a" * 60 + ' "'), "FAIL", 62)
        self.check(candidate("  " + "a" * 60 + "  "), "PASS", 60)

    def test_bom_crlf_and_invalid_encoding(self):
        data = b"\xef\xbb\xbf" + candidate("a" * 60).replace(b"\n", b"\r\n")
        self.check(data, "PASS", 60)
        self.check(candidate("Short.") + b"\xff", "FAIL")
        self.check(candidate("Short.").decode().encode("utf-16"), "FAIL")

    def test_missing_parser_is_unassessed(self):
        with tempfile.TemporaryDirectory() as directory:
            self.check(candidate("Short."), "UNASSESSED", parser=str(Path(directory) / "absent.py"))

    def test_changed_bytes_require_a_new_receipt(self):
        first = self.check(candidate("Short."), "PASS", 6)
        second = self.check(candidate("Short.", BODY + "Changed.\n"), "PASS", 6)
        self.assertNotEqual(first["sha256"], second["sha256"])

    def test_first_root_write_requires_its_own_receipt(self):
        # The ordered native replay is tested separately; this checks its root inputs.
        invalid_first = self.check(candidate("a" * 61), "FAIL", 61)
        corrected = self.check(candidate("a" * 60), "PASS", 60)
        self.assertNotEqual(invalid_first["sha256"], corrected["sha256"])


if __name__ == "__main__":
    unittest.main()
