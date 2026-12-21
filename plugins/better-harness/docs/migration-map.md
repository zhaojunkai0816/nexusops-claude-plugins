# Migration Map: Legacy Better Harness to the Current Architecture

This map records how the original 31-file export is represented in the redesigned plugin. The export contained legacy component-specific methods; the new architecture changes ownership without treating consolidation as permission to discard knowledge.

## Retained specialist methods

| Legacy source | Current owner | Treatment |
| --- | --- | --- |
| `better-agent/SKILL.md` | `skills/better-agent/SKILL.md` | Expanded and retained as specialist method |
| `better-agent/references/agent-configuration.md` | `skills/better-agent/references/agent-configuration.md` | Retained and expanded |
| `better-agent/references/review-cases.md` | `skills/better-agent/references/review-cases.md` | Ten review cases retained |
| `better-hook/SKILL.md` | `skills/better-hook/SKILL.md` | Five work modes retained |
| `better-hook/references/design.md` | `skills/better-hook/references/design.md` | Retained |
| `better-hook/references/implementation.md` | `skills/better-hook/references/implementation.md` | Retained |
| `better-hook/references/optimization.md` | `skills/better-hook/references/optimization.md` | Retained |
| `better-hook/references/review.md` | `skills/better-hook/references/review.md` | Retained |
| `better-hook/references/verification.md` | `skills/better-hook/references/verification.md` | Four-level verification retained |
| `better-skill/SKILL.md` | `skills/better-skill/SKILL.md` | Expanded and retained; detailed authoring sequence moved to a dedicated reference |
| `better-skill/references/design-criteria.md` | `skills/better-skill/references/design-criteria.md` | Retained |
| `better-skill/references/loading-and-patterns.md` | `skills/better-skill/references/loading-and-patterns.md` | Retained |
| `better-skill/references/platform.md` | `skills/better-skill/references/platform.md` | Retained as version-sensitive guidance |
| `better-skill/references/review-cases.md` | `skills/better-skill/references/review-cases.md` | Seven review cases retained |
| `better-skill/references/writing-style.md` | `skills/better-writing/references/style-guide.md` | Generalized from Skill writing to cross-component style |

## Consolidated project-level methods

| Legacy source | Current owner | Treatment |
| --- | --- | --- |
| `better-agent-md/SKILL.md` | `better-project-harness` | Context ownership, scope, and optimization integrated |
| `better-agent-md/references/content-placement.md` | `better-project-harness/references/context-placement.md` | Retained |
| `better-agent-md/references/optimization-method.md` | `better-project-harness/references/context-optimization.md` | Retained |
| `better-rule/SKILL.md` | `better-project-harness` | Rule admission, scope, writing, ownership, and collection governance integrated |
| `better-rule/references/rule-antipatterns.md` | `better-project-harness/references/rule-antipatterns.md` | Fourteen anti-patterns retained |
| `better-harness/SKILL.md` | `better-harness` | Expanded as plugin-level architecture entry |
| `better-harness/references/report-format.md` | `better-harness/references/report-format.md` | Eleven-section report retained |
| `better-harness/references/runtime-verification.md` | `better-harness/references/runtime-verification.md` | Six-layer model retained |
| `better-plugin/SKILL.md` | `better-harness` | Product boundary and composition ownership integrated |
| `better-plugin/references/audit-method.md` | `better-harness/references/plugin-audit-method.md` | Twelve-part audit method retained |
| `better-plugin/references/contract-design.md` | `better-harness/references/composition-contracts.md` | Stage and handoff contract retained |

## Retired Command material

The former `better-command` Skill and its three references are not restored as a current component or entry point. Their disposition is explicit:

| Legacy source | Disposition |
| --- | --- |
| `better-command/SKILL.md` | Retired; its reusable task-entry, orchestration, authorization, and failure principles are distributed to current Harness methods |
| `better-command/references/command-configuration.md` | Not retained as current guidance because command-specific paths and fields are obsolete for this architecture |
| `better-command/references/invocation-and-arguments.md` | Reusable parameter-to-decision and incomplete-input principles summarized in `docs/retired-command-lessons.md` |
| `better-command/references/review-cases.md` | Reusable failure-stop, no-empty-forwarder, and no-fake-parameter lessons summarized in `docs/retired-command-lessons.md` |

Command-specific file locations, frontmatter, visibility, and invocation claims are intentionally not carried forward as current platform guidance.

## New material

- `better-project-harness`: unified project-level governance entry.
- `better-writing`: cross-component writing-style review, separate from domain correctness.
- `agents/writing-reviewer.md`: isolated read-only execution role for large style reviews.
- Deterministic scripts and tests: inventory, Agent inspection, whole-plugin inspection, Hook-config structural checks, and frontmatter/reference validation.

## Known source limitation

The original export included documentation references to helper scripts, but did not include the actual `scripts/` directory contents. This implementation therefore provides new deterministic scripts; it does not claim to have migrated unavailable legacy script implementations.
