---
name: better-project-harness
description: Use when designing, auditing, restructuring, or improving a software repository's complete project-level AI harness, including CLAUDE.md or AGENTS.md context, rules, skills, agents, hooks, scripts, CI, and engineering automation.
---

# Better Project Harness

Own the architecture and quality of a software project's **local AI harness**. Review the complete system, not one file in isolation: project context, scoped rules, task methods, delegated roles, lifecycle automation, deterministic scripts, tests, CI, and their alignment with the actual repository.

## Scope

This skill absorbs the former better-agent-md and better-rule responsibilities. Their detailed placement, optimization, and anti-pattern guidance remains in dedicated references; do not recreate them as separate entry skills.

Own:
- Root and directory-scoped project context such as CLAUDE.md and AGENTS.md.
- Rule admission, global/project scope, precedence, ownership, conflicts, and loading.
- Project Skills, Agents, Hooks, and Scripts as one composed system.
- Automation-first decisions and alignment with actual build, test, lint, format, and CI tooling.
- Whole-project audit, remediation, and acceptance verification.

When component-specific judgment is required, explicitly invoke better-harness:better-skill, better-harness:better-agent, or better-harness:better-hook. Invoke better-harness:better-writing for expression-only review. A textual mention is not proof that the specialist method was loaded. Use better-harness:better-harness for a distributable plugin's architecture.

## Core ownership model

| Asset | Owns | Must not become |
| --- | --- | --- |
| Root context | Project map, critical always-needed facts, navigation, build/test entry points | Complete engineering handbook or all team standards |
| Directory context | Unique local facts and constraints | A copied root file |
| Rules | Durable constraints with scope and exceptions | General knowledge base or workflow |
| Skills | Reusable methods and task knowledge | Persistent project fact store |
| Agents | Bounded execution role and delegation contract | Duplicate method library |
| Hooks | Lifecycle-bound automation | General workflow orchestrator |
| Scripts / CI | Deterministic checks and operations | Semantic design judge |

The asset type alone does not decide placement. Consider truth source, consumer, scope, loading time, and whether deleting a copy makes information unreachable.

## Workflow

1. Establish repository, branch/commit, stack, host and version, intended AI tasks, and change authorization.
2. Inventory all context files, rules, skills, agents, hooks, scripts, package/build config, formatters, linters, type checkers, tests, CI, generators, and relevant automation.
3. Build an asset responsibility table: path, purpose, consumer, scope, loading/trigger, owner, unique facts, dependencies, and disposition.
4. Compare instructions with current source, configuration, executable scripts, tests, and CI. Facts are not true merely because documentation says so.
5. Audit scope and placement, stale facts, duplicated ownership, contradictions, over-documentation, missing automation, unreachable components, and incorrect loading assumptions.
6. Load specialist methods for component-specific design decisions.
7. Classify findings: harness architecture, component design, writing style, engineering quality, or harness/project mismatch.
8. Produce evidence-backed target design and prioritized migration plan.
9. Implement in bounded batches. After each batch check information loss, broken references, duplicate copies, changed loading scope, and new dependency cycles.
10. Re-run deterministic checks and representative workflows. Report unverified behavior honestly.

## Project context placement

Root context should answer: what is this project, where are its main modules, what are the important architecture facts, how is it started/built/tested, which constraints must always be known, and where is more detail maintained?

Directory context should contain facts unique to that directory: module structure, local architecture, special build/test entry points, interfaces, or local constraints. If a rule applies to several non-contiguous paths, prefer a path-scoped rule over copies in multiple directory context files.

Do not assume CLAUDE.md and AGENTS.md have identical discovery or inheritance behavior across hosts. Verify the actual host and version.

Read references/context-placement.md and references/context-optimization.md for the complete placement and migration method.

## Rules

Rules own constraints that must remain active across applicable tasks. Before adding one, ask:
1. Is it genuinely a constraint rather than knowledge or a procedure?
2. Must it remain active across multiple tasks?
3. Does it have a stable applicability scope?
4. Does it encode a team/project decision or information the model cannot safely infer?

Global rules must apply across projects and must not depend on one repository's paths, stack, or tooling. Project rules may legitimately define local build gates, module boundaries, migration constraints, and team conventions. Do not use global admission standards to reject project-specific rules.

Write each constraint with scenario, object, action, completion state, and nearby exceptions. Distinguish MUST/MUST NOT from SHOULD and MAY. One constraint has one authoritative owner; consumers may point to it but should not independently maintain a copy.

Read references/rule-design-and-governance.md for admission, global/project scope, writing, and collection governance. Read references/rule-antipatterns.md before restructuring a large rule set.

## Automation first

Use deterministic tooling for objective requirements: formatting, linting, type checking, compilation, tests, schema validation, generated-file freshness, dependency checks, and naming invariants. Use prose for context-sensitive decisions, rationale, and navigation.

When tooling already enforces a behavior, document the enforcement mechanism, invocation, configuration owner, and guarantee rather than copying the full policy into AI instructions. Do not claim a prose rule is enforced automatically.

## Distinguish issue classes

- **Harness architecture:** duplicate ownership, contradictory instructions, missing consumer, broken handoff.
- **Component design:** a Skill, Agent, or Hook violates its specialist design contract.
- **Writing style:** unclear, redundant, inconsistent expression; route to better-writing.
- **Engineering quality:** broken tests, CI, build, lint, or runtime behavior owned by project engineering.
- **Harness/project mismatch:** instructions contradict actual source or tooling.

Report related issues together when useful, but do not misclassify every engineering defect as a harness defect.

## Evidence and acceptance

Every finding identifies path and evidence: source/config, command output, test result, host trace, or reproducible behavior. Separate observation from inference. Static structure passing does not prove runtime loading. A migration is complete only when target ownership is clear, references resolve, deterministic checks pass, and representative tasks demonstrate intended behavior where the host is available.

Read references/project-review.md for the full audit and acceptance protocol. Read references/project-report-format.md when producing a complete project audit report. Read references/project-runtime-verification.md for the six-layer host/runtime verification method.
