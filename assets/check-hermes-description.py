#!/usr/bin/env python3
"""Check exact SKILL.md bytes on stdin with the trusted Hermes v0.23.6 YAML loader."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

LIMIT = 60


def load_parser():
    # The caller must resolve this installed host file independently of the candidate.
    if len(sys.argv) != 2:
        raise ValueError("pass the absolute path to the trusted hermes_yaml.py")
    path = Path(sys.argv[1])
    if not path.is_absolute():
        raise ValueError("parser path must be absolute")
    spec = importlib.util.spec_from_file_location("hermes_yaml", path)
    if spec is None or spec.loader is None:
        raise ImportError("Hermes YAML loader not found")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(module.safe_load):
        raise ImportError("Hermes safe_load unavailable")
    return module.safe_load


def description(parsed):
    value = parsed.get("description") if isinstance(parsed, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("description must be a nonempty YAML string")
    return value


def main():
    raw = sys.stdin.buffer.read()
    result = {"sha256": hashlib.sha256(raw).hexdigest(), "limit": LIMIT}
    try:
        safe_load = load_parser()
    except Exception:
        result.update(status="UNASSESSED", reason="trusted Hermes YAML loader unavailable")
        code = 2
    else:
        try:
            text = raw.decode("utf-8-sig")
            start = re.match(r"\A---[ \t]*\r?\n", text)
            # Match the native v0.23.6 strict write-validator slice, not its lenient discovery fallback.
            end = re.search(r"\n---\s*\n", text[3:]) if start else None
            if end is None:
                raise ValueError("missing or unclosed frontmatter")
            boundary = end.start() + 3
            # The physical YAML includes the final line break; Hermes' strict slice omits it.
            # Check both so block scalar chomping or whitespace cannot conceal an over-budget value.
            native_value = description(safe_load(text[3:boundary]))
            value = description(safe_load(text[start.end():boundary + 1]))
        except Exception:
            result.update(status="FAIL", reason="invalid UTF-8, frontmatter or description")
            code = 1
        else:
            length, native_length = len(value), len(native_value)
            code = 0 if max(length, native_length) <= LIMIT else 1
            result.update(length=length, native_untrimmed_length=native_length,
                          status="PASS" if code == 0 else "FAIL")
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
