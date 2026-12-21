---
name: better-writing
description: Use when reviewing or improving writing style across Claude Code harness artifacts such as Skills, Agents, rules, context files, hooks, references, scripts' user-facing messages, and audit reports. Focus on expression, not domain correctness.
---

# Better Writing

Review writing style across all harness component types. This Skill evaluates **how information is expressed and organized**, not whether the professional content itself is correct.

It is independently invocable and can also be used as a style-review pass inside plugin-level or project-level Harness work.

## Four review dimensions

1. **Language and tone:** precise wording, consistent terminology, direct instructions, appropriate voice, calibrated modal language.
2. **Structure and formatting:** headings, paragraphs, lists, tables, examples, Markdown conventions, and information order.
3. **Conciseness and information density:** repetition, filler, over-explanation, low-value content, and missing decision-relevant information.
4. **Clarity and consistency:** ambiguous references, unclear subjects, inconsistent naming, sentence structure, contradictions in expression, and undefined abbreviations.

## Explicit exclusions

Do not decide whether:
- a Skill should exist or its method is complete;
- an Agent role, permission boundary, or delegation model is correct;
- a Hook event or handler contract is valid;
- a rule is technically or legally correct;
- a project architecture or workflow is professionally sound;
- a technical claim is true.

Those require the corresponding specialist method or authoritative evidence. If wording is unclear because the underlying concept is underspecified, report **requires domain review** rather than inventing the missing meaning.

## Review workflow

1. Establish artifact types, intended readers, and review scope.
2. Read `references/style-guide.md`.
3. Review each file across the four dimensions; do not force every file into the same template.
4. Quote the smallest useful excerpt and identify its exact location.
5. Explain the reader or execution impact.
6. Propose the smallest revision that improves expression.
7. Preserve technical terms, constraints, permissions, paths, and execution semantics.
8. Separate domain questions for the relevant specialist.
9. If editing is authorized, make minimal edits and re-check that meaning is unchanged.

## Severity

- **High:** wording can cause materially unsafe or divergent interpretation.
- **Medium:** meaningfully impedes correct use or consistent execution.
- **Low:** limited clarity, structure, or consistency issue.
- **Suggestion:** optional style preference; never present taste as a defect.

## Output

Group findings by file. Include location, dimension, severity, excerpt, reader impact, proposed revision, and whether domain review is required. Summarize recurring patterns without inflating minor preferences into mandatory standards.
