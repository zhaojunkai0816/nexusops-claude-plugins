# Skill Loading and Design Patterns

## Three levels of loading

1. **Description:** short task-matching signal available for discovery.
2. **Main Skill:** essential scope, method, boundaries, and reference routing.
3. **References/resources:** detailed field criteria, cases, long examples, and platform notes loaded only when needed.

Do not push essential decision criteria into a reference that the main Skill never tells the model to read.

## Directory and responsibility

A typical Skill directory contains `SKILL.md`, optional references, scripts, and examples. Add a file only when it has a clear consumer and loading reason. A folder tree is not an architecture by itself.

## Learn from real failures

Write a rule after identifying a repeatable failure mode. Record the counterexample, why it fails, and the corrected behavior. Do not invent elaborate rules to cover hypothetical edge cases without a meaningful risk.

## Common Skill types

- **Reference Skill:** provides stable domain knowledge and constraints; it need not force a workflow.
- **Task Skill:** gives a repeatable procedure and acceptance criteria.
- **Review Skill:** applies criteria and produces evidence-backed findings.
- **Composition Skill:** coordinates multiple methods and handoffs without duplicating them.

A Skill can combine these, but its primary task and owner must remain clear.

## Internal logic patterns

Choose the smallest pattern that fits:
- sequence for ordered operations;
- decision tree for branching criteria;
- checklist for bounded verification;
- reference tables for field mappings;
- examples for recurring interpretation problems;
- hybrid when a task genuinely needs several forms.

## Freedom and constraints

Specify non-negotiable boundaries precisely. Leave implementation freedom where multiple approaches can meet the same acceptance criteria. Do not prescribe every token or step when the outcome is what matters.
