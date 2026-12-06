"""Trusted local Draft 2020-12 schemas and strict untrusted data parsing."""
import hashlib
import json
from pathlib import Path
import re
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource

# Independent pins: changing one contract does not select a new version
# of the other contracts. All current candidates are initially 1.0.0.
SCHEMA_VERSIONS = {
    "common": "1.0.0", "package-identity": "1.0.0", "skill-manifest": "1.0.0",
    "design-spec": "1.0.0", "evaluation-spec": "1.0.0",
    "candidate-handoff": "1.0.0", "validation-request": "1.0.0",
    "semantic-review": "1.0.0", "validation-report": "1.0.0", "inspection": "1.0.0",
}
DRAFT = "https://json-schema.org/draft/2020-12/schema"


class UnsupportedData(ValueError):
    """A safe local parser cannot interpret this representation."""


class WorkLimit(UnsupportedData):
    """Aggregate work budget exhausted; do not label the input defective."""


class WorkBudget:
    # Conservative supervised-operation caps, not a wall-clock guarantee.
    def __init__(self, units=4_000_000, byte_limit=96 * 1024 * 1024):
        self.units, self.byte_limit = units, byte_limit

    def charge(self, units=1, bytes_=0):
        self.units -= units
        self.byte_limit -= bytes_
        if self.units < 0 or self.byte_limit < 0:
            raise WorkLimit("Aggregate inspection work budget exhausted")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode("utf-8")


def pretty(value):
    return (json.dumps(value, ensure_ascii=False, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def pairs(items):
    result = {}
    for k, v in items:
        if not isinstance(k, str) or k in result:
            raise ValueError("Duplicate or non-string mapping key")
        result[k] = v
    return result


def reject_constant(_):
    raise ValueError("Non-finite JSON value")


def bounded(value, depth=0, budget=None, work=None):
    if budget is None:
        budget = [200000]
    budget[0] -= 1
    if work:
        work.charge()
    if depth > 64 or budget[0] < 0:
        raise WorkLimit("Structured data complexity limit exceeded")
    if isinstance(value, dict):
        for k, v in value.items():
            if not isinstance(k, str):
                raise ValueError("Non-string mapping key")
            k.encode("utf-8", "strict")
            bounded(v, depth + 1, budget, work)
    elif isinstance(value, list):
        for v in value:
            bounded(v, depth + 1, budget, work)
    elif not (value is None or type(value) in (bool, str, int, float)):
        raise UnsupportedData("Unsupported non-JSON data type")
    elif isinstance(value, str):
        value.encode("utf-8", "strict")
    elif isinstance(value, float):
        canonical(value)
    return value


def parse_json(raw, budget=None):
    if budget:
        budget.charge(max(1, len(raw) // 32), len(raw))
    return bounded(json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                              parse_constant=reject_constant), work=budget)


class UniqueLoader(yaml.SafeLoader):
    pass


def mapping(loader, node):
    return pairs(loader.construct_pairs(node, deep=True))


UniqueLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


def parse_yaml(raw, budget=None):
    if budget:
        budget.charge(max(1, len(raw) // 16), len(raw))
    text = raw.decode("utf-8")
    count = 0
    for token in yaml.scan(text):
        count += 1
        if budget:
            budget.charge()
        if count > 200000:
            raise WorkLimit("YAML token limit exceeded")
        if isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken, yaml.tokens.TagToken)):
            raise UnsupportedData("Unsupported YAML alias, anchor or explicit tag")
    return bounded(yaml.load(text, Loader=UniqueLoader), work=budget)


def parse_data(path, raw, budget=None):
    try:
        return parse_json(raw, budget) if path.endswith(".json") else parse_yaml(raw, budget)
    except UnsupportedData:
        raise
    except RecursionError as exc:
        raise WorkLimit("Parser depth limit exceeded") from exc
    except (ValueError, UnicodeError, yaml.YAMLError) as exc:
        raise ValueError("Invalid structured data") from exc


def frontmatter(raw, budget=None):
    text = raw.decode("utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("Missing frontmatter delimiter")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("Unclosed frontmatter") from exc
    data = parse_data("frontmatter.yaml", "\n".join(lines[1:end]).encode("utf-8"), budget)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a mapping")
    return data, "\n".join(lines[end + 1:]), end + 1


def unavailable(uri):
    raise NoSuchResource(ref=uri)


class Schemas:
    def __init__(self, root, versions=None):
        self.schemas = {}
        self.raw = {}
        self.versions = dict(SCHEMA_VERSIONS if versions is None else versions)
        if set(self.versions) != set(SCHEMA_VERSIONS):
            raise ValueError("Incomplete trusted schema pin set")
        root = Path(root)
        registry = Registry(retrieve=unavailable)
        for name, version in self.versions.items():
            path = root / name / (version + ".schema.json")
            raw = path.read_bytes()
            data = parse_json(raw)
            ident = "https://schemas.sef.invalid/" + name + "/" + version
            if data.get("$id") != ident or data.get("$schema") != DRAFT:
                raise ValueError("Unexpected trusted schema identity: " + name)
            Draft202012Validator.check_schema(data)
            self.schemas[name], self.raw[name] = data, raw
            registry = registry.with_resource(ident, Resource.from_contents(data))
        exact_version = self.schemas["common"]["$defs"]["semver"]
        if exact_version.get("pattern") != SEMVER_PATTERN or exact_version.get("maxLength") != SEMVER_MAX_LENGTH:
            raise ValueError("Trusted exact-version grammar differs from runtime")
        self.registry = registry
        self.pins = {name: dict(version=self.versions[name], sha256=sha(raw)) for name, raw in self.raw.items()}
        self.set_sha256 = sha(canonical(self.pins))

    def errors(self, name, value):
        validator = Draft202012Validator(self.schemas[name], registry=self.registry)
        result = []
        for err in validator.iter_errors(value):
            path = "/".join(str(v) for v in err.absolute_path)
            result.append((path or "$") + ": " + str(err.validator))
            if len(result) == 32:
                break
        return result

    def require(self, name, value):
        errors = self.errors(name, value)
        if errors:
            raise ValueError("Invalid " + name + ": " + "; ".join(errors))
        return value


# Exact release identities use the same anchored grammar and length bound
# as the trusted common schema. The observational identity contract remains
# deliberately capable of representing an invalid discovered version.
SEMVER_PATTERN = r"^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*))*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$(?![\s\S])"
SEMVER_MAX_LENGTH = 128
SEMVER = re.compile(SEMVER_PATTERN)


def valid_version(value):
    return isinstance(value, str) and len(value) <= SEMVER_MAX_LENGTH and bool(SEMVER.fullmatch(value))
