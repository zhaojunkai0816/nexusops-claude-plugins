---
name: better-skill
description: Use when deciding whether a Claude Code skill is needed or designing, authoring, reviewing, refactoring, or validating its description, method, loading behavior, references, and supporting scripts.
---

# Better Skill

Design Claude Code skills as reusable task methods with clear entry conditions and bounded knowledge.

## Core model

A skill packages a method and the resources needed to apply it. It is not automatically an agent, hook, rule, or project handbook. Prefer a script for deterministic work and an agent only when independent context, permissions, or parallelism add value.

## Workflow

1. Identify the recurring user task and expected outcome.
2. Decide whether a skill is the simplest suitable mechanism.
3. Define a precise activation description.
4. State scope, exclusions, inputs, outputs, and failure handling.
5. Design the method around real decision points and execution steps.
6. Add references only for substantial material not needed on every invocation.
7. Add scripts only for deterministic checks or transformations.
8. Review loading, references, and representative invocation behavior.

## Loading and quality

Use progressive disclosure: description, main skill, then task-specific references. State exactly when to read each reference. Do not assume another skill is loaded because it is mentioned. Avoid circular skill references and duplicated method ownership.

Review necessity, trigger precision, scope, method completeness, information architecture, reference admission, determinism boundaries, platform compatibility, and runtime evidence.

Use `references/skill-design.md` for detailed design criteria. Use `better-writing` for style-only review.
