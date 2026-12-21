---
name: better-agent
description: Use when deciding whether a Claude Code subagent is needed or designing, reviewing, or improving its role contract, tool permissions, context, skill assembly, delegation, and handoff.
---

# Better Agent

Design Claude Code subagents as bounded execution roles. An agent is a role contract plus the methods and tools needed to deliver a defined result; it is not a second copy of a skill or an entire workflow handbook.

## Decide whether an agent is necessary

Prefer the main session plus a skill unless at least one factor is materially valuable:

- Independent responsibility and a distinct deliverable.
- Context isolation for large intermediate work.
- A genuinely different tool or permission boundary.
- Parallel execution of independent, verifiable tasks.

Do not create agents merely to name a step or split tightly coupled work.

## Role contract

Define the outcome, responsibilities and exclusions, required inputs, tools and permissions, methods that must be available, output contract, and failure handling. Keep fields proportional to the task; do not force a template where it adds no value.

## Configuration review

- A read-only role must not have write-capable tools; inspect indirect shell paths too.
- Do not exclude project context if the agent must follow it.
- Preload only methods required on every invocation.
- Use worktree isolation only with a clear workspace and merge strategy.
- Verify host behavior instead of inferring it from field names.

## Collaboration

Every shared artifact has one write owner. Delegates may review or recommend changes without silently acquiring modification authority. Avoid nested delegation, cycles, mutual waiting, and agents without consumers.

Read `references/agent-design.md` for configuration and review criteria. Use `better-writing` for style-only review.
