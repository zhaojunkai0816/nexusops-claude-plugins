# Writing Style Guide

## Principles

- Be precise before being elegant.
- Prefer concrete verbs and explicit subjects.
- State conditions and exceptions near the instruction they qualify.
- Distinguish requirements, recommendations, examples, and observed facts.
- Use one term consistently for one concept.
- Keep one main purpose per paragraph or list item.
- Put decision criteria before background when the task is operational.
- Explain why when it changes how a rule should be applied.
- Remove slogans, filler, repeated summaries, and empty transitions.
- Preserve necessary nuance; brevity must not erase a boundary.

## Tone and modal language

Use a calm, direct, professional tone. Avoid theatrical certainty, sales language, and conversational filler.

- **Must / must not**: mandatory constraint.
- **Should / should not**: strong recommendation with possible exceptions.
- **May**: permitted option.
- **Can**: capability or possibility, not a requirement.

Avoid vague wording such as "as appropriate", "properly", or "make suitable changes" when a concrete criterion is available. Preserve platform field names, identifiers, and technical terms.

## Component profiles

- **Skill:** description identifies task and activation boundary; body states scope and exclusions before workflow.
- **Agent:** outcome first, then responsibilities, inputs, permissions, methods, outputs, and failure behavior.
- **Rule:** explicit scope and enforceable requirement; exceptions close to the rule.
- **Hook:** event, matcher, execution contract, and failure behavior are distinct.
- **Context:** project map, commands, local facts, and critical constraints; avoid handbook-like content.
- **Script:** consistent CLI help, arguments, exit behavior, and actionable errors.
- **Reference/report:** separate evidence, interpretation, recommendation, and unverified assumptions.

## Review protocol

For each file, identify component and reader; inspect language, structure, density, and clarity; quote the smallest useful excerpt; explain reader impact; propose a minimal revision; and flag domain ambiguity for specialist review.

Do not rewrite every file into an identical structure. Do not treat all long paragraphs as bad. Do not remove rationale that carries a necessary decision boundary. Do not change technical meaning, permissions, paths, or requirements to satisfy a stylistic preference.

Finding fields: location, excerpt, dimension, severity (high/medium/low/suggestion), impact, proposed revision, and whether domain review is required.
