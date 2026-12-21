# Cross-Component Writing Style Guide

This guide applies to Skills, Agents, rules, project context, Hooks, scripts' user-facing messages, references, and audit reports. It governs expression, not professional correctness.

## Principles

- Be precise before being elegant.
- Prefer concrete verbs and explicit subjects.
- State conditions and exceptions beside the instruction they qualify.
- Distinguish requirements, recommendations, examples, and observations.
- Use one term consistently for one concept.
- Give each paragraph or list item one main purpose.
- Put decision criteria before background in operational guidance.
- Explain why when the reason changes how a rule should be applied.
- Remove slogans, filler, repeated summaries, and empty transitions.
- Preserve necessary nuance; brevity must not erase a boundary.

## Write for the component's reader

A Skill is an instruction for model behavior, not an introductory essay. An Agent body is a role contract, not a second methodology. A rule needs a clear scope and enforceable constraint. A Hook reference needs an event and execution contract. Project context is a map of current facts. A report separates evidence, interpretation, recommendation, and unknowns.

Do not force all components into one template.

## Tone and modal language

Use a calm, direct, professional tone. Avoid theatrical certainty, sales language, and conversational filler.

- **MUST / must:** mandatory constraint; reserve for actual non-negotiable requirements.
- **SHOULD / should:** strong recommendation with possible exceptions.
- **MAY / may:** permitted option.
- **Can:** capability or possibility, not a requirement.

Prefer explicit criteria over vague terms such as "properly", "as appropriate", or "make suitable changes". Keep technical names, identifiers, and field names exact.

## Actionable instruction structure

A strong rule identifies:
- scenario or condition;
- target or object;
- required action;
- completion state or observable result.

For example, replace "handle external failures" with a concrete instruction that names the operation, error record, required diagnostic, and next action.

Specify what to do with missing input: retrieve verifiable facts, use a low-risk stated default, ask for a decision, or stop when authorization is missing. Do not guess through a high-impact ambiguity.

## Why and consequences

Include a short rationale when it helps the model generalize to cases not explicitly listed. If hiding the rationale would not change the model's decision or action, remove it.

Prefer action plus reason over abstract explanation alone. Explain consequences near the rule they justify.

## Examples and templates

- Pair important positive and negative examples near the rule they illustrate.
- Explain why the counterexample fails.
- Use concrete input/output examples where they make a contract reproducible.
- Define a coined abbreviation on first use.
- Keep examples consistent with current implementation and platform behavior.

## Structure and formatting

- Use numbered steps for sequential tasks with completion criteria.
- Use tables for multidimensional comparisons and field mappings.
- Use short lists for compact principles or checks.
- Use noun phrases for headings; keep one topic per section.
- Make list items independently actionable where practical.
- Bold only key criteria or prohibitions; do not bold entire paragraphs.
- Put commands, JSON, and configuration in code blocks.
- Use inline code for paths and identifiers.
- For model-facing references, state when to read a path; do not rely only on a bare link.

## Density without semantic loss

Remove general knowledge the target model already has unless it encodes a team decision or a real failure lesson. Remove repeated summaries and slogans. Keep rationale, exceptions, safety boundaries, and failure paths when they change behavior.

A useful deletion test: if removing a sentence changes neither the next action nor the decision at a boundary, the sentence may be unnecessary. Do not use this test to delete context required to interpret a rule.

## Final review

- Each important instruction is actionable and scoped.
- Key rules include rationale where it changes decisions.
- Missing inputs, failures, and boundary cases have explicit paths.
- Examples are correct and adjacent to the rule they teach.
- No slogan, generic filler, or duplicated conclusion remains.
- Terminology, modal strength, paths, and identifiers are consistent.
- Style edits have not changed professional meaning, permissions, or execution semantics.
