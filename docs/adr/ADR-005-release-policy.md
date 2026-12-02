# ADR-005: Validation and release policy

**Status:** Accepted architectural decision; implementation pending where applicable  
**Date:** 2026-12-02  
**Decision:** DEC-005

## Context

Professional quality requires separate evidence of structural validity, design quality, actual behavior and authorization, with proportionate effort.

## Alternatives considered

Universal mandatory testing versus optional or adaptive gates; automatic versus human approval; different severity and waiver policies; automatic deployment versus independent activation.

## Decision

Require structural and design validation at all tiers; propose behavioral tests for Basic, strongly recommend them for Standard and require behavioral and security tests for Critical. Require human approval for every release. Classify findings Blocker, Major, Minor, Observation. Block Blockers and Majors by default; documented human-approved waivers only for eligible criteria, never Blockers or non-derogable requirements. Apply fail-closed and evidence-based release. Re-run structural checks and impact-based design/behavioral checks after changes. Separate release, installation and activation; support rollback to compatible earlier releases.

## Consequences and implementation boundaries

Untested candidates may be delivered; Critical cannot be released without mandatory tests. Optional not-run is different from failed: known failures must be classified and addressed by severity. Record evidence, approvals and exceptions against exact content. Mandatory missing/inconclusive checks block release; prior evidence may only be reused with explicit impact justification and provenance, never misrepresented as a new run. Exact eligible waiver criteria and enforcement remain implementation tasks.

## Related documents

- [Specification](../../SPECIFICATION.md)
- [Roadmap](../ROADMAP.md)
