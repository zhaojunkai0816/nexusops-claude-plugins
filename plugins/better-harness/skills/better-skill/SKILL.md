---
name: better-skill
description: Use when deciding whether a Claude Code Skill is needed, or designing, authoring, reviewing, refactoring, or validating its description, method, frontmatter, activation, loading, references, scripts, and platform compatibility.
user-invocable: false
---

# Better Skill

Design, review, and improve Claude Code Skills as reusable task methods or reference knowledge. A Skill is not merely a Markdown document: it has an activation boundary, an information architecture, a loading model, resources, and a relationship to other components.

## Highest principles

1. **Simplicity:** include non-obvious procedural knowledge, internal decisions, team constraints, real failure lessons, and necessary boundaries. Remove generic knowledge the model can reliably infer.
2. **Match freedom to risk:** high-risk operations need precise, bounded procedures and deterministic safeguards; heuristic tasks need criteria and examples that preserve model judgment.
3. **Single responsibility:** one Skill should answer one coherent class of task. If a third Skill must route between two Skills, reconsider the split.
4. A Skill must have a real user or model task and a distinct method or knowledge contribution.
5. Description defines what task is relevant; body defines how to perform it.
6. Keep the smallest sufficient content in the main file; move substantial, infrequently needed material to references.
7. Scripts own deterministic checks; Skills own semantic judgment and task method.
8. A Skill mention is not a reliable dependency. Use supported loading and explicit assembly.
9. Validate platform behavior against current documentation and the target host version.

## Fit and non-fit

Use a Skill when Claude needs reusable domain knowledge, decision criteria, a repeatable method, or an invocable workflow. Prefer a script for deterministic work. Prefer project context for persistent project facts. Prefer an Agent only when isolation, permissions, or parallelism add material value. Prefer a Hook only for lifecycle-bound automation.

## Required design decisions

- Intended task, reader, and expected outcome.
- Whether it is user-invocable, model-invocable, or reference-oriented.
- Activation description and overlap with neighboring Skills.
- Scope, exclusions, inputs, outputs, decision criteria, and failure handling.
- Main body versus references and resource-loading conditions.
- Script/tool dependencies and side effects.
- Composition with Agents, Hooks, and other Skills.
- Platform and version assumptions.

## Workflow

1. Identify the recurring task and expected outcome.
2. Test necessity: what is lost if this Skill is removed?
3. Define a precise activation description; avoid vague or competing triggers.
4. Choose the method shape: decision tree, sequence, checklist, reference guide, or hybrid.
5. Write scope and exclusions before detailed method.
6. Add references only for substantial knowledge not needed every invocation; state exactly when to read each.
7. Add scripts only for deterministic checks or transformations.
8. Review cross-Skill overlap, circular references, dependencies, and actual loading.
9. Validate frontmatter, paths, examples, and representative trigger cases.

For full authoring, rewriting, and read-only audit procedures, read `references/authoring-workflow.md`.

## Method and content quality

A useful instruction states its scenario, target, action, and completion condition. Explain why where it changes decisions in uncovered cases. Pair important rules with positive and negative examples. Specify what to do when inputs are incomplete, evidence conflicts, validation fails, or the task is blocked.

Do not fill the Skill with general knowledge, slogans, duplicated context, or a second copy of another component's methodology. Do not optimize by line count alone.

## Three-level loading

- **Description:** task match and activation boundary.
- **Main Skill:** essential method and routing for the task.
- **References/resources:** detailed criteria, platform fields, cases, long examples, and authoring workflow loaded only when needed.

The exact host loading behavior and supported frontmatter fields are version-sensitive. Read `references/platform.md` before relying on advanced fields or paths. Read `references/loading-and-patterns.md` for loading patterns, `references/design-criteria.md` for admission and structure, `references/review-cases.md` for common failures, and use the `better-harness:better-writing` Skill for cross-component writing style.

## Review-only mode

When asked to audit without editing, do not modify files. Report findings with path, excerpt, impact, evidence, severity, and recommendation. Distinguish verified platform facts from design opinions and unknown behavior.

## Quality gate

- [ ] Real task and distinct consumer.
- [ ] Description is precise and does not encode the full workflow.
- [ ] Body has scope, method, decision criteria, boundaries, and failure paths.
- [ ] References have explicit loading conditions and resolve.
- [ ] No circular dependency or duplicate method owner.
- [ ] Scripts are deterministic and do not replace semantic judgment.
- [ ] Frontmatter and platform assumptions are verified.
- [ ] Representative positive, negative, and competing trigger cases are considered.
