# Harness Audit Report Format

The report should let a reader quickly understand what is wrong, why it matters, and what to do first.

## 1. Executive conclusion

Use 3–5 concise lines to state:
- whether the overall architecture is coherent;
- the most serious structural or safety issue;
- the most important duplication or ownership conflict;
- the main loading/runtime risk;
- the recommended first action.

Do not substitute component counts or line counts for conclusions.

## 2. Scope and evidence

| Item | Record |
| --- | --- |
| Repository | Project/plugin identity |
| Branch / snapshot | Actual branch and commit |
| Host | Product and version |
| Audit scope | Paths and components actually inspected |
| Method | Static analysis, semantic review, runtime tests |
| Limitations | Evidence not available |

State the counting method for every statistic.

## 3. Asset overview

| Type | Count | Validated | Needs investigation |
| --- | ---: | ---: | ---: |
| Persistent context | | | |
| Rules | | | |
| Skills | | | |
| Agents | | | |
| Hooks | | | |
| Scripts | | | |
| MCP / external integrations | | | |
| Plugins / manifests | | | |

Use N/A when not applicable and unknown when not inspected. Do not silently report unknown as zero.

## 4. Architecture analysis

Describe layers, responsibilities, owners, loading and invocation relationships, dependencies, entry points, executors, and major structural issues. Add a graph when it improves understanding.

## 5. Findings

| ID | Finding | Affected paths | Priority | Evidence | Impact | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |

Priority guidance:
- **P0:** unsafe operation possible, critical security gate ineffective, critical capability unusable, or workflow advances without required verification.
- **P1:** core responsibility duplicated, critical component unwired, dependency cycle, incomplete handoff, competing entry paths, or core method without a unique owner.
- **P2:** maintainability, information architecture, avoidable complexity, unclear descriptions, or meaningful workflow friction.
- **P3:** local expression, formatting, or low-impact consistency improvement.

Prioritize by actual impact; do not distribute findings evenly across levels.

Every finding needs reproducible evidence or must be explicitly marked as an inference/unknown.

## 6. Duplication and ownership conflicts

Separate literal duplication, responsibility overlap, duplicated facts/contracts, and justified projections. Identify the canonical owner and affected consumers.

## 7. Runtime effectiveness

| Component / flow | Expected behavior | Observed evidence | Verdict |
| --- | --- | --- | --- |

Use VERIFIED, FAILED, PARTIAL, UNKNOWN, or NOT_APPLICABLE.

## 8. Root cause

Explain why the issue exists: wrong capability placement, missing consumer, broken assembly, unclear ownership, host assumption, or absent validation. Do not stop at symptoms.

## 9. Remediation plan

| Attribute | Content |
| --- | --- |
| Goal | Root cause to resolve |
| Action | Create, merge, split, migrate, remove, or keep |
| Owner | Final maintenance location |
| Paths | Change scope |
| Consumers | Affected components |
| Risk | Possible regression |
| Acceptance | Verifiable completion condition |

Order by dependency: fix root causes before cosmetic issues.

## 10. Acceptance results

List resolved, unresolved, and newly discovered findings; static checks; runtime tests; unknowns; and follow-up governance.

## 11. Final recommendation

Choose among keep, local repair, phased refactor, or full redesign, with reasons. Do not recommend a redesign merely to make the audit appear valuable.
