# Migration Map: Legacy Better Harness to the Current Architecture

This map records how the original 31-file export is represented in the redesigned plugin. The export contained legacy component-specific methods; the new architecture changes ownership without treating consolidation as permission to discard knowledge.

**Migration approach:** content was reviewed and re-authored into the new owners, not copied byte-for-byte. The goal is to preserve decision criteria, failure lessons, examples, and verification boundaries while removing obsolete component assumptions and clarifying the new plugin/project split. Treat this as a semantic migration map, not a checksum-level archival copy.

## Package metadata

| Legacy source | Current owner | Treatment |
| --- | --- | --- |
| .claude-plugin/plugin.json | plugins/better-harness/.claude-plugin/plugin.json | Manifest identity, version, description, and author metadata carried into the marketplace plugin manifest; current package metadata follows the current plugin schema. |

## Retained specialist methods

| Legacy source | Current owner | Treatment |
| --- | --- | --- |
| better-agent/SKILL.md | skills/better-agent/SKILL.md | Role contract, necessity test, Skill preload, permission/context checks, collaboration, and optimization retained and reorganized |
| better-agent/references/agent-configuration.md | skills/better-agent/references/agent-configuration.md | Field-by-field configuration and host verification guidance retained and expanded; current plugin-agent field restrictions added |
| better-agent/references/review-cases.md | skills/better-agent/references/review-cases.md | Ten review cases retained |
| better-hook/SKILL.md | skills/better-hook/SKILL.md | Five work modes and cross-mode engineering principles retained and reorganized |
| better-hook/references/design.md | skills/better-hook/references/design.md | Mechanism selection, event semantics, matcher and lifecycle criteria retained |
| better-hook/references/implementation.md | skills/better-hook/references/implementation.md | Execution contract, registration, script engineering, and red lines retained |
| better-hook/references/optimization.md | skills/better-hook/references/optimization.md | Performance, state, locking, deduplication, and cache admission retained and expanded |
| better-hook/references/review.md | skills/better-hook/references/review.md | Lifecycle, contract, security threat model, and anti-pattern review retained |
| better-hook/references/verification.md | skills/better-hook/references/verification.md | Four-level verification, failure cases, compatibility, and verdicts retained |
| better-skill/SKILL.md | skills/better-skill/SKILL.md | Expanded and retained; detailed authoring sequence moved to a dedicated reference |
| better-skill/references/design-criteria.md | skills/better-skill/references/design-criteria.md | Retained |
| better-skill/references/loading-and-patterns.md | skills/better-skill/references/loading-and-patterns.md | Retained |
| better-skill/references/platform.md | skills/better-skill/references/platform.md | Retained as version-sensitive guidance |
| better-skill/references/review-cases.md | skills/better-skill/references/review-cases.md | Seven review cases retained |
| better-skill/references/writing-style.md | skills/better-writing/references/style-guide.md | Generalized from Skill writing to cross-component style |

## Consolidated project-level methods

| Legacy source | Current owner | Treatment |
| --- | --- | --- |
| better-agent-md/SKILL.md | better-project-harness | Context ownership, scope, and optimization integrated |
| better-agent-md/references/content-placement.md | better-project-harness/references/context-placement.md | Retained |
| better-agent-md/references/optimization-method.md | better-project-harness/references/context-optimization.md | Retained |
| better-rule/SKILL.md | better-project-harness | Rule admission, scope, writing, ownership, and collection governance integrated |
| better-rule/references/rule-antipatterns.md | better-project-harness/references/rule-antipatterns.md | Fourteen anti-patterns retained |
| better-harness/SKILL.md | better-project-harness and better-harness | Project-wide inventory, owner, composition, audit, and acceptance responsibilities moved to better-project-harness; plugin product boundary, capability map, package architecture, and distribution responsibilities live in better-harness |
| better-harness/references/report-format.md | better-harness/references/report-format.md and better-project-harness/references/project-report-format.md | Original eleven-section report model retained for plugin audits and adapted for independent project-level audits |
| better-harness/references/runtime-verification.md | better-harness/references/runtime-verification.md and better-project-harness/references/project-runtime-verification.md | Original six-layer verification model retained for plugin audits and adapted with project context, rules, scripts, tests, and CI evidence |
| better-plugin/SKILL.md | better-harness | Product boundary, capability map, component selection, ownership, composition, and dependency wiring integrated |
| better-plugin/references/audit-method.md | better-harness/references/plugin-audit-method.md | Twelve-part audit method retained |
| better-plugin/references/contract-design.md | better-harness/references/composition-contracts.md | Stage and handoff contract retained |

## Retired Command material

The former better-command Skill and its three references are not restored as a current component or entry point. Their disposition is explicit:

| Legacy source | Disposition |
| --- | --- |
| better-command/SKILL.md | Retired; its reusable task-entry, orchestration, authorization, and failure principles are distributed to current Harness methods |
| better-command/references/command-configuration.md | Not retained as current guidance because command-specific paths and fields are obsolete for this architecture |
| better-command/references/invocation-and-arguments.md | Reusable parameter-to-decision, parameter minimization, parsing, path, and incomplete-input principles preserved in docs/retired-command-lessons.md |
| better-command/references/review-cases.md | Reusable failure-stop, no-empty-forwarder, no-fake-parameter, no-blind-retry, and no-rigid-ceremony lessons preserved in docs/retired-command-lessons.md |

Command-specific file locations, frontmatter, visibility, and invocation claims are intentionally not carried forward as current platform guidance.

## New material

- better-project-harness: unified project-level governance entry, including independent audit reporting and runtime verification.
- better-writing: cross-component writing-style review, separate from domain correctness.
- agents/writing-reviewer.md: isolated read-only execution role for large style reviews.
- Deterministic scripts and tests: inventory, Agent inspection, whole-plugin inspection, Hook-config structural checks, and frontmatter/reference validation.

## Known source limitation

The original export included documentation references to helper scripts, but did not include the actual scripts/ directory contents. This implementation therefore provides new deterministic scripts; it does not claim to have migrated unavailable legacy script implementations.
