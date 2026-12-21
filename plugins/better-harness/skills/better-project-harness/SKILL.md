---
name: better-project-harness
description: Use when designing, auditing, or restructuring a software repository's project-level AI harness, including CLAUDE.md or AGENTS.md context, rules, skills, agents, hooks, scripts, automation, and alignment with actual engineering practices.
---

# Better Project Harness

Design and govern the **project-level harness** of a software repository. Review the complete system of instructions, reusable methods, delegated roles, lifecycle automation, and deterministic tools that guide AI work in that project.

## Scope

Own project-wide decisions about:

- Root and directory-scoped context files such as `CLAUDE.md` and `AGENTS.md`.
- Project rules: scope, loading, ownership, overlap, and conflicts.
- Project skills, agents, hooks, and scripts as a composed system.
- Automation-first decisions and alignment with actual project tooling.
- Harness audit, remediation, and verification.

Project context and rules are internal domains of this skill, not separate entry skills. Use `better-skill`, `better-agent`, and `better-hook` for deep component methods. Use `better-writing` for expression quality.

## Distinguish issue classes

| Class | Example | Owner |
| --- | --- | --- |
| Harness architecture | Duplicate skills or conflicting rules | This skill |
| Component design | Excessive agent tools or incorrect hook event | Specialist skill |
| Writing style | Redundancy or ambiguous wording | `better-writing` |
| Engineering quality | Broken CI or missing tests | Project engineering owner |
| Harness/project mismatch | Docs prescribe formatting already enforced by tooling | This skill, with engineering evidence |

Do not relabel every project defect as a harness defect. Surface related issues together but classify them separately.

## Workflow

1. Establish repository scope, stack, host, and expected AI workflows.
2. Inventory context, rules, skills, agents, hooks, scripts, CI, formatters, linters, and tests.
3. Map owner, scope, consumer, loading mechanism, and execution path.
4. Compare instructions with source code, configuration, and automation.
5. Find duplication, contradictions, stale facts, over-documentation, missing automation, and unverified assumptions.
6. Load specialist methods for component-specific judgments.
7. Produce evidence-based findings and a prioritized target design.
8. Implement only within the authorized scope and verify the result.

## Automation first

Use code for objective requirements such as formatting, linting, schema validation, generated-file freshness, and tests. Keep prose for contextual judgment, decisions, and rationale. If tooling already enforces a behavior, document the mechanism and owner instead of duplicating its full policy in instructions.

Read `references/project-review.md` for placement, automation, and review criteria.
