# Rule Design and Governance

Load this reference when creating or restructuring Claude Code rules, especially when deciding global versus project scope, writing constraints, or governing a large rule collection.

## 1. Rule responsibility

Rules own **constraints that must remain active across applicable tasks**. They are not a second knowledge base.

### Admit

- Team decisions and project conventions.
- Internal process constraints.
- Prohibitions derived from real failures.
- Safety and migration constraints.
- Necessary exceptions and boundary conditions.

### Do not admit

- General knowledge or textbook explanations.
- Complete workflows and operating manuals (Skill).
- Project structure and navigation (context).
- Exact deterministic execution steps (script or CI).
- Task-specific professional knowledge (Skill).
- Lifecycle automation (Hook).

Use four admission questions:
1. Is this genuinely a constraint?
2. Must it remain active across multiple tasks?
3. Does it have a stable applicability scope?
4. Does it contain team- or project-specific information that the model cannot safely infer?

If these are not all satisfied, challenge the placement before adding a rule.

## 2. Global versus project scope

| Scope | Admission | Typical content |
| --- | --- | --- |
| Global | Applies across projects and does not depend on one project's paths, stack, or tooling | Cross-project collaboration constraints, durable user preferences, cross-project safety practices |
| Project | Depends on this repository's stack, paths, architecture, or team decisions | Build/test gates, module boundaries, team coding decisions, project-specific anti-patterns |

Do not use the global admission standard to reject a legitimate project rule. A migration constraint or directory restriction can be correct at project scope. Conversely, a project-specific build command in a global rule is a placement error.

## 3. Write actionable constraints

A rule should identify scenario, object, action, and completion state. Put conditions before the constraint and keep exceptions close to the rule.

Calibrate strength:
- **MUST / MUST NOT:** genuinely non-negotiable.
- **SHOULD:** default recommendation; deviation is possible with a reason.
- **MAY:** optional behavior.

Do not label every preference MUST; the model then loses the ability to distinguish hard gates from ordinary recommendations.

Vague words such as "carefully", "appropriately", or "as much as possible" are not automatically forbidden, but they are not actionable without enough decision context.

Use one file per coherent constraint topic when scope and ownership justify it. Do not split by line count. Avoid hard-coding environment-specific pipeline details into generic rule text.

## 4. Single source of truth

One constraint has one authoritative body. Check whether the same fact is independently defined in multiple rules, project context, Skills, Agent bodies, templates, or reports.

Consolidate to one owner. Consumers may keep a pointer or a necessary projection, but not a separately maintained copy. Do not fragment one rule across files so readers must follow several links to understand it.

## 5. Collection governance

- Always-loaded context has a real cost; global scope deserves particular restraint.
- Rule count is not a quality metric.
- Change sequence: edit canonical definition → update consumers → remove stale copies → check links and loading scope → review the whole set.
- Verify content correctness, loading correctness, and behavioral correctness separately.
- A correct rule that does not load is ineffective; a loaded rule that is ignored or misapplied still needs behavior review.
- Test path matching and precedence in the target host/version.
- Migrate or remove rules with no consumer or valid applicability.

## 6. Static checks and scripts

A structural checker may inspect frontmatter shape, duplicate top-level fields, path-pattern syntax candidates, empty files, and trailing newline. It cannot judge whether the constraint is valid, scoped correctly, or professionally sound. Host syntax and path matching need current documentation and runtime tests.

## 7. Self-check

- [ ] Every rule passes the admission questions.
- [ ] Global rules contain no project-specific paths or commands.
- [ ] Project rules are not incorrectly rejected for being project-specific.
- [ ] Scenario, object, action, completion state, and exceptions are clear.
- [ ] Constraint strength distinguishes mandatory gates from recommendations.
- [ ] One authoritative owner exists for each constraint.
- [ ] Collection size matches actual scope and consumer needs.
- [ ] Content, loading, and behavior are validated separately.
