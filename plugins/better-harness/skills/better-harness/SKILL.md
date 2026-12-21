---
name: better-harness
description: Use when designing, auditing, restructuring, or validating a complete Claude Code plugin harness: capabilities, skills, agents, hooks, scripts, component ownership, composition, packaging, and runtime effectiveness.
---

# Better Harness

Own the architecture and quality of a complete **Claude Code plugin**. A plugin is not a directory containing individually plausible components; it is a packaged capability system whose entry points, methods, execution roles, automation, and dependencies must work together.

This skill is the plugin-level entry point. It absorbs the former plugin-product and workflow-composition responsibilities. It does not own detailed Skill, Agent, or Hook implementation methods.

## Scope and ownership

Own:
- Product boundary: why this plugin exists, its users, capabilities, and distribution unit.
- Capability map and user-facing entry points.
- Component selection, composition, ownership, dependency direction, and handoffs.
- Whole-plugin audit, architecture review, restructuring, packaging, manifest, and marketplace integration.
- Cross-component duplication, discoverability, loading, and runtime effectiveness.

Delegate specialist judgments to `better-skill`, `better-agent`, and `better-hook`. Use `better-writing` for expression-only review. Use `better-project-harness` when the target is a software project's local harness rather than a distributable plugin.

## Non-negotiable distinctions

1. **Capability is not component.** Start with user outcomes; choose components afterward.
2. **Mention is not invocation.** A Markdown mention, path link, or skill name in prose does not prove loading, preloading, delegation, or execution.
3. **Static validity is not runtime effectiveness.** File existence and valid frontmatter do not prove discovery, loading, triggering, or useful results.
4. **Projection is not duplication.** Different consumers may need different-sized views of one owned fact. It becomes a defect when copies are independently maintained or drift.
5. **One responsibility, one owner.** Consumers can point to the owner; they should not reproduce the complete method or contract.
6. **Do not add components for symmetry.** A plugin may correctly have no hooks, no agents, or no scripts.

## Component selection

| Need | Prefer | Decision test |
| --- | --- | --- |
| Reusable knowledge or task method | Skill | Does the model need a reusable method or domain guidance? |
| Independent execution context, permissions, or parallelism | Agent | Does delegation materially improve isolation, safety, or throughput? |
| Lifecycle-bound automatic behavior | Hook | Must it happen at a host event without relying on model initiative? |
| Deterministic inspection or transformation | Script | Can code establish the result reliably? |
| External service capability | MCP | Is a real external system or tool required? |
| Persistent project facts and conventions | Project context / rules | Must the information persist or constrain work in a project? |

Use the simplest sufficient mechanism. Do not restore retired slash-command design as a current component model. Reuse only its still-valid general lessons about user intent, input contracts, explicit invocation, and failure handling.

## Whole-plugin workflow

### 1. Establish scope

Record repository and plugin root, branch/commit snapshot, Claude Code version and surfaces, intended users, target workflows, distribution method, constraints, and what is authorized to change. Do not infer missing facts.

### 2. Inventory actual assets

Discover manifest, marketplace entries, skills, agents, hooks, scripts, MCP/LSP configuration, references, tests, documentation, and external dependencies. Exclude README from component counts. Distinguish absent, not inspected, and not applicable.

### 3. Build the capability and ownership model

For every user capability record:
- user task and expected outcome;
- entry point and activation conditions;
- responsible component and unique owner;
- method loaded or delegated;
- inputs, outputs, and consumer;
- dependencies and failure behavior;
- evidence that it is reachable and useful.

Build a component matrix and a relationship graph. Label edges precisely: `invokes`, `preloads`, `loads`, `delegates`, `triggers`, `executes`, `produces`, `consumes`, `validates`, or `documents`. A document link is not an execution edge.

### 4. Audit responsibilities and composition

Check:
- missing capability or unreachable entry;
- multiple components solving the same user task;
- components with no real consumer;
- a component owning unrelated responsibilities;
- method duplicated in a Skill and Agent;
- implicit or runtime-only loading where startup assembly is required;
- dependency cycles, reverse dependencies, and empty forwarding layers;
- handoffs without an artifact, acceptance condition, or failure path;
- stage status inferred from an agent's message rather than verified output.

For a composed workflow, create a stage table with Purpose, Executor, Method, Input, Output, Gate, Failure, and Next. Split a stage only when it has a distinct goal, deliverable, owner, and acceptance condition.

### 5. Review product boundary

Split plugins only when there is a concrete gain in independent installation, evolution, permissions, consumers, or maintenance ownership. Merge when independent distribution adds no value and creates coordination overhead. Plugin boundary and workflow boundary are different: one plugin can contain multiple capabilities or one composed workflow.

### 6. Load specialist methods

Use `better-skill` for Skill design, activation, loading, and references; `better-agent` for role contracts, permissions, context, and delegation; `better-hook` for lifecycle, handler contracts, performance, security, and verification. Do not duplicate those methods here.

### 7. Verify in layers

Apply the six-layer model in `references/runtime-verification.md`. Keep static checks, host discovery, runtime loading, invocation, and outcome evidence separate. Record UNKNOWN when evidence is unavailable.

### 8. Remediate and re-audit

Every old component must have a disposition: keep, revise, merge, split, migrate, replace, or remove. Before removal, inspect consumers and dependencies. Prioritize root causes:
1. capability ownership and safety;
2. broken invocation or loading wiring;
3. single-source-of-truth violations;
4. unsuitable component shape;
5. packaging and configuration;
6. expression and formatting.

Do not rewrite healthy files merely to normalize style.

## Machine-check boundary

Scripts may establish file existence, JSON validity, frontmatter shape, path references, duplicate literal content, declared registrations, and inventory. They cannot decide semantic responsibility overlap, whether a component is valuable, whether a workflow is well designed, or whether wording is professionally correct. Similarity scores are leads, never deletion decisions.

Read only the references needed for the current task:
- Audit sequence and relationship model: `references/plugin-audit-method.md`.
- Workflow contracts and stage handoffs: `references/composition-contracts.md`.
- Report structure: `references/report-format.md`.
- Runtime evidence: `references/runtime-verification.md`.

## Deliverables

For a design task: product positioning, capability map, ownership matrix, dependency/composition graph, target directory structure, complete component contents, packaging details, and verification plan.

For an audit: executive conclusion, scope and evidence, inventory, architecture analysis, prioritized findings, root causes, target design, remediation order, validation results, and unverified risks.

Never deliver empty placeholders as if they were implementation. Never claim a runtime behavior is verified based only on static files.
