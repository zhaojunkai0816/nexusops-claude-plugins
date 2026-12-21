# Project Harness Audit Report Format

The report should let a project owner understand the system, identify the root causes, prioritize remediation, and see which claims are verified. Do not use component counts, line counts, or deletion volume as substitutes for a conclusion.

## 1. Executive conclusion

In 3–5 lines state:
- whether the project harness is coherent and usable;
- the most serious ownership, loading, or safety issue;
- the largest source of stale or duplicated project knowledge;
- the main runtime uncertainty;
- the first remediation action and why it has priority.

## 2. Scope and evidence

| Field | Record |
| --- | --- |
| Project | Repository and project identity |
| Snapshot | Branch and commit or working-tree state |
| Host | AI coding tool and exact version, if known |
| Scope | Files, directories, configurations, and workflows inspected |
| Methods | Static checks, semantic review, host tests, CI/tests |
| Constraints | Explicit exclusions and authorization boundaries |
| Limitations | Missing telemetry, inaccessible runtime, uninspected paths, or unknowns |

State the counting rules and evidence sources for all statistics.

## 3. Project harness inventory

| Asset type | Count | Verified active | Needs investigation |
| --- | ---: | ---: | ---: |
| Root and directory context | | | |
| Rules | | | |
| Skills | | | |
| Agents | | | |
| Hooks | | | |
| Scripts and generators | | | |
| MCP / external tools | | | |
| Tests and CI / automation | | | |

Use N/A for assets that do not apply. Leave unknown counts as unknown rather than reporting zero. Do not treat an absent component as a defect without a capability requirement.

## 4. Architecture and ownership

Describe:
- root and directory context boundaries;
- rule scope, loading, and precedence;
- Skill responsibilities and activation;
- Agent roles, method assembly, and permissions;
- Hook lifecycle behavior;
- deterministic script and CI enforcement;
- dependencies, handoffs, and artifact ownership.

Include an ownership matrix and a relationship graph where they clarify the design. Label edges as invokes, preloads, loads, delegates, triggers, executes, produces, consumes, validates, or documents. A document link is not an execution dependency.

## 5. Findings

| ID | Finding | Priority | Affected paths | Evidence | Impact |
| --- | --- | --- | --- | --- | --- |

Priority:
- P0: fundamental architecture error, serious permission/safety risk, or critical capability failure.
- P1: important ownership conflict, broken loading/wiring, or systemic duplication.
- P2: maintainability, content quality, engineering efficiency, or weak discoverability.
- P3: local expression and low-impact refinement.

Set priority from actual impact and likelihood, not from the number of files involved.

## 6. Duplication and ownership conflicts

Report separately:
- literal duplication;
- structural/template duplication;
- semantic duplication;
- stale or contradictory project facts;
- multiple owners for one responsibility or artifact;
- dependency cycles;
- necessary projections that have begun to drift.

For each group state the affected files, shared fact/responsibility, current owner, proposed owner, consumer impact, and why the content should be merged, retained, or removed.

## 7. Runtime effectiveness

| Component or workflow | Expected behavior | Evidence observed | Verdict | Limitation |
| --- | --- | --- | --- | --- |

Use the verification layers and verdicts from project-runtime-verification.md. Static validity, host discovery, loading, triggering, and outcome are distinct claims. Mark missing evidence UNKNOWN.

## 8. Root-cause analysis

Group file-level findings under architectural causes such as:
- no unique owner for important facts or methods;
- incorrect boundaries between context, rules, Skills, Agents, Hooks, and scripts;
- unsupported or incomplete loading/trigger wiring;
- copied instructions that drift independently;
- project documentation that no longer matches source/configuration;
- deterministic checks left to model memory;
- missing tests, observability, or maintenance ownership.

Do not stop at symptom lists.

## 9. Remediation plan

| Field | Required content |
| --- | --- |
| Objective | Root cause and finding IDs addressed |
| Action | Keep, revise, merge, split, migrate, replace, or remove |
| Owner | Final maintenance location |
| Files | Exact change scope |
| Consumers | Skills, Agents, scripts, CI, people, or workflows affected |
| Risk | Compatibility, loading, data, or behavior risks |
| Acceptance | Observable completion and verification criteria |
| Status | Planned, implemented, verified, partial, blocked, or unknown |

Order changes by dependency: fix ownership and safety first, then loading and wiring, then duplication and content, then presentation. Re-audit affected consumers after each migration batch.

## 10. Acceptance results

Record:
- findings resolved and their evidence;
- findings still open;
- newly discovered issues;
- structural validation and test results;
- host loading/trigger evidence;
- behavior and outcome evidence;
- changes not tested and why;
- rollback or follow-up needs.

Do not mark a finding resolved solely because the corresponding file was edited.

## 11. Final recommendation

Choose one: retain current structure, perform targeted fixes, restructure in phases, or redesign the harness. Explain why. Do not recommend a redesign merely to make the audit appear substantial.
