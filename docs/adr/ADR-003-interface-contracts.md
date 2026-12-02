# ADR-003: Interface contracts and schemas

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-003

## Context

Independent producers and consumers need machine-verifiable interfaces and human-readable outputs.

## Alternatives considered

All JSON, all YAML or Markdown; frontmatter-only versus manifest; per-skill schemas versus central schemas; version-only or Git identity versus content digest; JSON only versus dual report representations.

## Decision

Use Markdown for procedures, references and maintenance, YAML for editable configuration and manifests, JSON for structured exchanges and reports. Require manifest.yaml. Centralize JSON Schemas, version each schema independently and bundle required versions at build. Validate structured inputs and outputs whenever a schema exists. Identify artifacts by name, version and canonical SHA-256 content digest. Produce JSON and generated Markdown reports systematically; JSON is authoritative. Keep structured INCIDENTS.md authoritative for incidents. Adopt contract-first design.

## Consequences and implementation boundaries

Define interfaces before producers/consumers are implemented. Duplicate name/version metadata only with automated consistency checks. Report and release state are external to package. Canonical hashing, schema fields, enumeration, migration and parsing details remain to be implemented; do not claim that illustrative fields are executable schemas.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
