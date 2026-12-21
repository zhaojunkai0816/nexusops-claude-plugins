# Project Harness Audit and Acceptance

## Inventory scope

Inspect root and nested context files; scoped rules; Skills; Agents; Hooks; scripts; package/build configuration; formatters; linters; type checkers; tests; CI; generators; and automation relevant to AI work.

For each asset record path, type, scope, owner, consumers, loading/trigger mechanism, dependencies, and evidence of use.

## Current-state model

Do not rewrite before understanding:
- project architecture and actual paths;
- active commands and executable scripts;
- build, test, lint, formatting, and CI configuration;
- host/version and context-loading behavior;
- references and dependency relationships;
- duplicated facts and stale instructions;
- intended AI tasks and their failure modes.

## Audit dimensions

1. Accuracy: instructions match current code and configuration.
2. Placement: each fact or constraint is in the right carrier and scope.
3. Ownership: every maintained fact has one canonical owner.
4. Discoverability: consumers can reach relevant context, methods, and tools.
5. Composition: Skills, Agents, Hooks, and scripts have explicit and acyclic relationships.
6. Automation: objective checks are enforced by deterministic tools where practical.
7. Safety: tool permissions, destructive operations, and untrusted inputs are bounded.
8. Maintainability: no stale copies, dead assets, or needless abstraction.
9. Runtime effectiveness: representative workflows behave as intended.

## Relationship graph

Build a graph with nodes for context files, rules, Skills, Agents, Hooks, scripts, tests, CI jobs, and relevant project tools. Label each edge precisely:
- loads: content enters a context;
- preloads: Agent startup assembly injects a Skill;
- triggers: a user task or lifecycle event activates an asset;
- delegates: an executor hands work to an Agent;
- executes: a script or tool is run;
- produces / consumes: an artifact moves between owners;
- validates: a test or check evaluates an output;
- documents: a human-readable pointer describes an asset.

Do not infer an execution edge from a Markdown link, a filename, a name mention, or a component being present. For every important edge, record evidence and whether it is static, host-discovered, or runtime-observed.

Check for missing edges, cycles, reverse dependencies, isolated assets, unreachable entries, multiple execution owners, and handoffs without an artifact or acceptance condition.

## Automation-first review

For each written requirement ask whether an existing formatter, linter, type checker, test, schema, generator, or CI job already enforces it. If so, document the tool, configuration path, invocation, and guarantee. Do not duplicate the entire enforcement policy in instructions.

For requirements not enforceable mechanically, retain clear prose with scope, rationale, and examples.

## Finding format

Each finding should include:
- ID and priority;
- affected path(s);
- direct evidence;
- observation versus inference;
- impact and likely root cause;
- recommended change;
- acceptance condition;
- validation status and unknowns.

## Acceptance

A project harness change is accepted only when:
- ownership and placement are clear;
- no necessary information became unreachable;
- references resolve and cycles are addressed;
- structural and deterministic checks pass;
- project facts are verified against the repository;
- representative AI workflows are tested where possible;
- static, semantic, and runtime evidence are reported separately.

Do not claim runtime effectiveness if Claude Code is not available. Mark host-only checks UNKNOWN and provide a reproducible validation plan.

Read project-report-format.md when a complete audit report is required. Read project-runtime-verification.md when establishing or recording host/runtime evidence.
