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

Delegate specialist judgments by explicitly invoking the relevant plugin Skill through the supported Skill mechanism:
- `better-harness:better-skill` for Skill design, activation, loading, and references.
- `better-harness:better-agent` for Agent role contracts, permissions, context, and delegation.
- `better-harness:better-hook` for lifecycle and handler design.
- `better-harness:better-writing` for expression-only review.
- `better-harness:better-project-harness` when the target is a software project's local harness rather than a distributable plugin.

A textual mention is not proof that a Skill was loaded. Do not claim specialist review unless it was actually invoked or its method was explicitly read.

## Non-negotiable distinctions

1. **Capability is not component.** Start with user outcomes; choose components afterward.
2. **Mention is not invocation.** A Markdown mention, path link, or skill name in prose does not prove loading, preloading, delegation, or execution.
3. **Static validity is not runtime effectiveness.** File existence and valid frontmatter do not prove discovery, loading, triggering, or useful results.
4. **Projection is not duplication.** Different consumers may need different-sized views of one owned fact. It becomes a defect when copies are independently maintained or drift.
5. **One responsibility, one owner.** Consumers can point to the owner; they should not reproduce the complete method or contract.
6. **Do not add components for symmetry.** A plugin may correctly have no hooks, no agents, or no scripts.

## Product boundary

A plugin is a distribution and capability-organization boundary; a workflow is a task-execution boundary. One plugin may contain several independent capabilities or one complex workflow. Do not force them to coincide.

Split a plugin only when there is a concrete gain in at least one of these areas:
- independent installation;
- independent evolution and release cadence;
- different permission or runtime dependencies;
- materially different consumers;
- clearer maintenance ownership.

Before splitting, account for the coordination cost of installation, configuration, version compatibility, and cross-plugin dependencies. Merge plugins when independent distribution adds no value and creates avoidable coordination. Delete empty shells that only forward calls.

## Component selection

| Need | Prefer | Decision test |
| --- | --- | --- |
| Reusable knowledge or task method | Skill | Does the model need a reusable method or domain guidance? |
| Independent execution context, permissions, or parallelism | Agent | Does delegation materially improve isolation, safety, or throughput? |
| Lifecycle-bound automatic behavior | Hook | Must it happen at a host event without relying on model initiative? |
| Deterministic inspection or transformation | Script | Can code establish the result reliably? |
| External service capability | MCP | Is a real external system or tool required? |
| Persistent project facts and conventions | Project context / rules | Must the information persist or constrain work in a project? |

Use the simplest sufficient mechanism. Do not restore retired slash-command design as a current component model. Reuse only its still-valid general lessons about user intent, input contracts, explicit authorization, and failure handling.

## Capability map and ownership

Start from what the plugin promises users. For every capability record the user task, expected outcome, maintenance owner, component that carries it, user entry point, dependencies, and whether another component already implements it. Do not infer responsibility from directory names or README counts.

When two components appear similar, compare:
- same problem;
- same consumer;
- same execution timing;
- same decision criteria;
- same deliverable;
- whether removing one leaves the other fully able to satisfy the task.

Several aligned answers suggest responsibility duplication. Shared format, protocol, or reusable facts alone do not prove duplicate responsibility.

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

Evaluate independent installation, evolution, permissions, consumers, and maintenance ownership. Distinguish a plugin split from a workflow split. A component count is never a sufficient reason to split.

### 6. Load specialist methods

Invoke the relevant specialist Skill before making detailed component-level judgments. Do not duplicate its methodology here. The parent Harness skill owns whole-plugin synthesis; specialist Skills own their component criteria.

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
