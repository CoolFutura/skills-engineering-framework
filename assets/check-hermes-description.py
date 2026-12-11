#!/usr/bin/env python3
"""Read exact SKILL.md bytes from stdin; check the Hermes 60-character budget."""
import hashlib
import json
import re
import sys

LIMIT = 60


def main():
    raw = sys.stdin.buffer.read()
    result = {"sha256": hashlib.sha256(raw).hexdigest(), "limit": LIMIT}
    try:
        import yaml

        text = raw.decode("utf-8-sig")
        start = re.match(r"\A---[ \t]*\r?\n", text)
        end = re.search(r"^---[ \t]*\r?$", text[start.end():], re.M) if start else None
        if end is None:
            raise ValueError("missing or unclosed frontmatter")
        metadata = yaml.safe_load(text[start.end():start.end() + end.start()])
        description = metadata.get("description") if isinstance(metadata, dict) else None
        if not isinstance(description, str) or not description.strip():
            raise ValueError("description must be a nonempty YAML string")
    except ImportError:
        result.update(status="UNASSESSED", reason="trusted PyYAML unavailable")
        code = 2
    except Exception:
        result.update(status="FAIL", reason="invalid UTF-8, frontmatter or description")
        code = 1
    else:
        # Count decoded characters, not YAML syntax, tokens, bytes or an index preview.
        # Deliberately do not grandfather a legacy or whitespace-padded description.
        length = len(description)
        result.update(length=length, status="PASS" if length <= LIMIT else "FAIL")
        code = 0 if length <= LIMIT else 1
    print(json.dumps(result, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
