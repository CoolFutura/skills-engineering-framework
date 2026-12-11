"""Author-side subprocess tests of the shipped checker (requires PyYAML)."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

CHECK = Path(__file__).resolve().parents[1] / "assets/check-hermes-description.py"


def candidate(description_yaml, body="# Agenda\n\nPreserve topics and their order. Never schedule meetings.\n"):
    return ("---\nname: meeting-agenda\ndescription: " + description_yaml + "\n---\n\n" + body).encode("utf-8")


class HermesDescriptionTests(unittest.TestCase):
    def check(self, data, status, length=None):
        run = subprocess.run([sys.executable, str(CHECK)], input=data, capture_output=True, check=False)
        result = json.loads(run.stdout)
        self.assertEqual(run.returncode, 0 if status == "PASS" else 1, run.stdout)
        self.assertEqual(result["status"], status)
        self.assertEqual(result["limit"], 60)
        self.assertEqual(result["sha256"], hashlib.sha256(data).hexdigest())
        if length is not None:
            self.assertEqual(result["length"], length)
        return result

    def test_exact_60_decoded_characters(self):
        self.check(candidate('"' + "é" * 60 + '"'), "PASS", 60)

    def test_exact_61_decoded_characters(self):
        self.check(candidate('"' + "a" * 61 + '"'), "FAIL", 61)

    def test_realistic_create_and_corrected_update(self):
        long = "Convert an ordered list of topics into a numbered meeting agenda. Use for agenda preparation, not meeting scheduling or note summarization."
        short = "Prepare numbered agendas from ordered meeting topics."
        body = "# Agenda\n\nPreserve topics and their order. Never schedule meetings.\n"
        self.check(candidate(long, body), "FAIL", len(long))
        self.check(candidate(long, body + "Include an owner if supplied.\n"), "FAIL", len(long))
        self.check(candidate(short, body), "PASS", len(short))
        self.check(candidate(short, body + "Include an owner if supplied.\n"), "PASS", len(short))

    def test_folded_yaml_is_counted_after_parsing(self):
        self.check(candidate(">-\n  " + "a" * 30 + "\n  " + "b" * 29), "PASS", 60)
        self.check(candidate(">-\n  " + "a" * 30 + "\n  " + "b" * 30), "FAIL", 61)

    def test_invalid_or_non_string_description(self):
        for value in ("null", "123", "[]", '""', '"unclosed'):
            with self.subTest(value=value):
                self.check(candidate(value), "FAIL")
        self.check(b"# Missing frontmatter\n", "FAIL")

    def test_bom_and_crlf(self):
        data = b"\xef\xbb\xbf" + candidate("a" * 60).replace(b"\n", b"\r\n")
        self.check(data, "PASS", 60)


if __name__ == "__main__":
    unittest.main()
