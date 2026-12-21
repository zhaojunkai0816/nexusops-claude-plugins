---
name: better-agent
description: Use when deciding whether a Claude Code subagent is needed, or designing, reviewing, or improving its role contract, skill preloading, tool permissions, context, isolation, collaboration, and handoff.
user-invocable: false
---

# Better Agent

Design and audit Claude Code subagents. An Agent is a **role contract plus method assembly**. It is not a second copy of a Skill's methodology or a full workflow document. General methods belong to Skills; project constraints belong to project context; an Agent owns its delegated responsibility, tools, context, inputs, outputs, and failure behavior.

## Decide whether an Agent is necessary

Ask whether it provides material value through:
- independent responsibility and a distinct deliverable;
- context isolation for large intermediate work;
- a genuinely different tool or permission boundary;
- true parallel execution of independent, verifiable tasks.

If all are no, use the main session plus a Skill. Do not create an Agent merely to name a step, split a sequential task, or create parallel workers that need another Agent to recombine the same work.

## Role contract

Define:
- **Role:** one sentence describing the delegated outcome, not its tool list or step sequence.
- **Responsibilities:** what it owns, what it excludes, and how out-of-scope findings are returned.
- **Inputs:** objective, scope, context, resources, constraints, deliverable, and acceptance criteria as needed. Do not force a fixed template.
- **Outputs:** result, artifact path, decisions, validation evidence, incomplete work, blockers, and caller decisions as needed.
- **Failure:** missing input, insufficient permission, failed validation, scope expansion, or unavailable dependency. Never report incomplete work as success.

Only include role-specific content in the Agent body. Do not copy testing methodology, code standards, general workflow rules, or report formats from Skills.

## Method assembly

Preload a Skill through the supported Agent `skills` frontmatter when its method is required on every invocation. Use the smallest sufficient set. Do not put a runtime "search for and load these Skills" checklist in the Agent body when the same methods are always required. Do not preload unrelated methods for completeness.

A Skill name mentioned in prose does not establish preloading. Check the actual frontmatter and verify host behavior where needed.

## Configuration and permission review

Review `name`, `description`, `tools`, `disallowedTools`, `permissionMode`, `model`, `maxTurns`, `skills`, `mcpServers`, `hooks`, context inclusion/exclusion, worktree isolation, memory, and background execution only when present and supported by the target version.

Key checks:
- A read-only promise must be backed by a tool boundary. Check indirect write paths such as shell commands; excluding Edit/Write alone may not make an Agent read-only.
- If project context is excluded, do not require the Agent to obey rules it cannot see unless the caller supplies them.
- Use worktree isolation only for tasks that need an independent workspace, with a merge and handoff plan.
- Persistent memory is for reusable role knowledge, not transient task state or unverified conclusions.
- Tool inheritance and permission behavior must not be inferred from field names. Check current docs and test the target host.

Read `references/agent-configuration.md` for the field-by-field review. Read `references/review-cases.md` for ten recurring failure patterns.

## Multi-Agent collaboration

Every shared artifact has one final write owner. Other Agents may review, advise, or provide evidence without silently acquiring modification authority.

For each handoff, answer: who delegates, who executes, what is delivered, who decides, who validates, and who recovers on failure. Avoid nested delegation, cycles, mutual waiting, agents without consumers, and duplicate ownership of a requirements baseline, test ledger, or architecture decision.

## Optimization

| Action | Use when |
| --- | --- |
| Migrate | General methodology is duplicated in Agent body; move it to a Skill |
| Tighten | Tools or context exceed role needs |
| Merge | Responsibilities and consumers overlap with no distinct value |
| Split | Different task goals, permissions, method assembly, or deliverables justify separation |
| Remove | No real consumer or independent value |

## Self-check

- [ ] The role and delegated outcome are clear.
- [ ] At least one necessity criterion is materially satisfied.
- [ ] Core Skills are preloaded; no runtime discovery checklist duplicates assembly.
- [ ] Tool permissions match the role's promises, including indirect execution paths.
- [ ] Context visibility matches the instructions.
- [ ] Inputs, outputs, handoff, and failure paths are sufficient.
- [ ] No competing owner, unnecessary nesting, or unsupported host assumption exists.
