# Skill Authoring and Review Workflow

Load this reference when creating or substantially rewriting a Skill. The main `better-skill` file owns the high-level method; this reference contains the detailed authoring sequence and review contract.

## 1. Input contract

| Mode | Useful input |
| --- | --- |
| New Skill | Task goal, typical trigger wording, expected output, and boundaries |
| Rewrite | Target `SKILL.md` path or full content |
| Description review | Existing description and intended activation scenarios |
| Audit | Target Skill directory; optionally neighboring Skills and invocation observations |

If essential information is missing, ask for it. Infer only what the existing artifact or repository can verify, and label assumptions. Do not silently invent a task outcome.

## 2. Classify the Skill and match freedom to risk

| Type | Meaning | Appropriate freedom | Writing focus |
| --- | --- | --- | --- |
| Discipline | Enforces a durable constraint | Low | Real failure, minimal rule, rationale, allowed/denied cases |
| Technical guidance | Gives a concrete method | Medium | Steps, decisions, completion criteria, exceptions |
| Thinking method | Provides a mental model | High | Applicability, non-applicability, judgment order |
| Reference | Field map, command reference, domain facts | Medium | Index, discoverability, common use, examples |

For high-risk and error-prone operations (migration, release, credentials, concurrency, destructive data changes), use precise scripts and narrow parameters where possible. For heuristic tasks (review, design, analysis), provide criteria and examples without scripting every reasoning step. Mixing incompatible freedom levels is a common source of brittle Skills.

## 3. Write the description

- State **what task** and **when it applies**.
- Put primary use cases and likely user wording first.
- Include important boundaries when they prevent neighboring Skills from competing.
- Do not put the full execution workflow in the description.
- Read `platform.md` before relying on host-specific length limits or supplementary trigger fields.
- Static test: with only name and description visible, can a reader decide what the Skill does and when it should activate?

## 4. Write the body

Choose a structure that matches the task. A useful optional outline is:

```markdown
# Topic

What problem this solves, when to use it, and expected output.

## Core criteria
Decision table, thresholds, or branches.

## Workflow
1. Action and observable completion condition.
2. Action and observable completion condition.

## Examples
Positive/negative examples or input/output.

## Errors and boundaries
Missing input, ambiguity, unsafe operations, and stop conditions.

## Self-check
Observable acceptance checklist.
```

Do not force this outline onto reference Skills or simple methods.

### Body writing criteria

- The opening paragraph states applicability and output, not history or background.
- Each important criterion identifies scenario, target, action, and completion state.
- Every step has an observable completion condition.
- Explain why when the reason helps generalize beyond the listed cases.
- Use direct verbs and complete sentence roles.
- Define a coined abbreviation at first use.
- Place examples next to the rule they illustrate.
- Specify missing-input paths: retrieve verified facts, use a low-risk stated default, ask the user, or stop.
- Put the most important method near the top.
- Avoid general knowledge, slogans, duplicated summaries, and unnecessary templates.

## 5. Layer resources

- Main body: method required on every invocation, core criteria, completion states, stop conditions, and minimal task skeleton.
- `references/`: detailed field tables, long templates, full examples, and scenario-specific detail. Each reference must have an explicit loading condition and useful output.
- `scripts/`: deterministic validation, generation, or transformation. The Skill documents arguments and exit behavior; it does not duplicate implementation.
- `assets/`: templates and files intended as outputs or resources, not context to preload wholesale.

The core task must remain executable when optional references are not loaded. References deepen the method; they must not contain an undiscoverable prerequisite.

## 6. Decide whether to split

- Same problem with different views or output formats: one Skill with references.
- Different user problems with different activation and method: separate Skills.
- Shared foundational method: give it one owner and ensure consumers can load it through a supported mechanism.
- If a third party must route between two Skills, their boundaries may be wrong.
- If descriptions overlap heavily or users express the same trigger for both, review whether to merge.
- Split by task and loading frequency, not line count.

## 7. Read-only audit mode

When asked to review rather than rewrite, do not modify files. Review seven dimensions:

1. **Responsibility:** can the core responsibility be stated in one sentence; does it contain another component's work?
2. **Trigger:** does the description match the body and distinguish neighboring Skills? Without invocation data, do not claim hit/miss rates.
3. **Self-containment:** can the Skill complete its core task without relying on hidden project rules or unrelated Skills?
4. **Content value:** classify material as keep, compress, remove, or move; do not use line count or similarity as a deletion rule.
5. **References/loading:** does each resource have independent value, an explicit load condition, and a valid path?
6. **Script boundary:** do scripts report deterministic facts without pretending to judge semantics?
7. **Writing quality:** are instructions actionable, scoped, and free of empty slogans or ambiguous walls of text?

Output a 3–5 line conclusion, then findings with ID, severity, location, evidence, root cause, impact, and recommendation. End with keep/remove/merge/split/migrate/add actions and separate verified from unverified conclusions.

## 8. Final quality gate

- No generic filler or duplicate method owner.
- Description states task and activation boundary.
- Body remains useful without optional references.
- Every reference has a load condition, purpose, and expected output.
- Important rules have rationale where it changes decisions.
- Every step has an observable completion criterion.
- Deterministic operations belong in scripts.
- Same fact has one authoritative owner.
- No unsupported host assumptions are presented as guarantees.
