---
name: better-writing
description: Use when reviewing or improving writing style across Claude Code harness artifacts, including skills, agents, rules, hooks, context files, references, scripts' user-facing messages, and reports. Focus on expression, not domain correctness.
---

# Better Writing

Review and improve the **writing style** of harness artifacts across component types. This skill evaluates how information is expressed and organized, not whether the underlying professional content is correct.

## Review dimensions

1. **Language and tone** — precise wording, consistent terminology, direct instructions, appropriate voice.
2. **Structure and formatting** — headings, paragraphs, lists, tables, examples, and Markdown conventions.
3. **Conciseness and information density** — repetition, filler, over-explanation, and low-value content.
4. **Clarity and consistency** — ambiguous references, unclear sentence structure, inconsistent naming, and conflicting phrasing.

## Exclusions

Do not independently decide whether a skill should exist, an agent role is appropriate, a rule is technically valid, a hook event is correct, a workflow is complete, or a technical claim is true. Those require the corresponding specialist method.

If expression is unclear because the domain concept is underspecified, report **requires domain review**. Do not invent missing semantics.

## Workflow

1. Establish artifact types, intended readers, and scope.
2. Read `references/style-guide.md`.
3. Identify style findings only; quote the smallest useful excerpt and give its location.
4. Explain reader impact and propose a minimal revision.
5. Preserve technical terms, constraints, and execution meaning.
6. Separate domain questions for the relevant specialist.
7. If editing is requested, make minimal changes and re-check them.

Use severity proportionately: high (materially unsafe or divergent interpretation), medium (meaningfully impedes use), low (limited clarity/consistency issue), suggestion (optional preference). Never turn personal taste into a mandatory rule.
