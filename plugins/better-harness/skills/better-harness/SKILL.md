---
name: better-harness
description: Use when designing, auditing, or restructuring a Claude Code plugin as a complete harness, including component selection, skill and agent boundaries, composition, ownership, dependencies, packaging, and runtime validation.
---

# Better Harness

Design and govern the **plugin-level harness**: the complete set of capabilities and components shipped by a Claude Code plugin.

## Scope

Own whole-plugin decisions:

- Capability map and user-facing entry points.
- Selection and boundaries of skills, agents, hooks, scripts, and resources.
- Component ownership, dependencies, invocation paths, and handoffs.
- Plugin packaging, manifest, marketplace registration, and distribution.
- Cross-component duplication, conflicts, missing links, and runtime effectiveness.

Do not duplicate component-specific methods. Load `better-skill`, `better-agent`, or `better-hook` when their specialist judgment is needed. Use `better-writing` for style-only review. Use `better-project-harness` when the target is a software project's local harness.

## Principles

1. Design from real user capabilities, not from a desire to populate directories.
2. Choose the least complex component that satisfies the requirement.
3. Give every behavior and maintained fact one authoritative owner.
4. Make composition explicit; mentioning another skill does not prove it was loaded.
5. Separate deterministic checks from semantic judgments.
6. Verify platform behavior rather than inferring it from field names.
7. Report unverified behavior as unknown.

## Workflow

1. Establish repository, plugin root, users, host version, constraints, and change boundary.
2. Inventory manifests, skills, agents, hooks, scripts, references, tests, and marketplace entries.
3. Map capabilities to entry points and components to owners and consumers.
4. Review component necessity and choose the simplest sufficient mechanism.
5. Review composition, duplication, cycles, missing handoffs, and conflicting instructions.
6. Load specialist methods for component-level decisions.
7. Run structural checks and representative platform/runtime tests.
8. Prioritize, implement within authorization, and re-audit.

## Evidence boundaries

Scripts establish file, metadata, and path facts. Host validation establishes parsing and discovery where available. Specialist skills judge semantic design. Runtime tests establish behavior. Never treat static presence as proof of successful loading or triggering.

Read `references/architecture-and-review.md` for the component decision model and audit criteria.
