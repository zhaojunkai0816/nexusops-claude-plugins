# Skill Design Criteria

## Necessity

Create a skill when a recurring task needs reusable method, domain knowledge, decision criteria, or a reliable sequence. Prefer a script for deterministic work and an agent only when independent context or permissions add value.

## Description

State the task and activation boundary. Keep it specific enough to distinguish neighboring skills; do not put the full workflow in the description.

## Body

Include scope, exclusions, inputs, workflow, decision criteria, outputs, failure paths, and resource-loading instructions as needed. Avoid generic introductions and duplicated platform documentation.

## References and progressive disclosure

Use three levels: description, main skill, task-specific references. A reference must answer a specific follow-up question and have an explicit loading condition. Use paths relative to the skill directory.

## Composition

Mentioning another skill is not proof it has been invoked. Make handoffs explicit, avoid cycles, and retain one owner for final synthesis. Review loading behavior and representative invocations, not just Markdown structure.
