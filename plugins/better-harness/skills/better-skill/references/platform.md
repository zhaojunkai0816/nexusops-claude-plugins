# Claude Code Skill Platform Notes

This reference contains platform-oriented review prompts. Claude Code fields and loading behavior evolve; verify the current official documentation and target version before treating any item as guaranteed.

## Frontmatter baseline

Review the fields supported by the target version, including:
- `name`: stable Skill identifier and plugin namespace behavior;
- `description`: activation summary and task boundary;
- `argument-hint`: only where supported and meaningful;
- `user-invocable` / `disable-model-invocation`: do not confuse menu visibility with model invocation;
- `allowed-tools`: do not treat it as a complete security boundary;
- `model`, `context`, `agent`, `hooks`, `effort`, and other extensions only when documented for the target version.

Do not copy an old field list as a permanent schema. Parse the frontmatter and compare it with current documentation.

## Description length and budget

Description should be concise enough to distinguish the task, but long enough to establish activation scope. Avoid stuffing the whole workflow or every related keyword into it. If multiple Skills use near-identical descriptions, routing competition is likely.

## Invocation controls

Distinguish whether a Skill is user-invocable, model-invocable, auto-discovered, or loaded by an Agent. Verify the exact behavior of visibility and invocation controls in the target version. A hidden slash entry is not necessarily a non-loadable Skill, and a mention in prose is not invocation.

## Platform extensions

Advanced fields and execution modes may be version-specific. For every field, record:
- documented meaning;
- supported host/version;
- whether it affects discovery, context, execution, permissions, or presentation;
- whether parent session settings override it;
- how it was tested.

## Paths and resources

Use paths relative to the Skill directory for bundled resources where supported. Explicitly state when a reference should be read. Avoid absolute author-machine paths and assumptions about current working directory. Scripts should locate resources robustly.

## Loading behavior

Descriptions may be available before full Skill content is loaded; full content loads when invoked or selected according to host behavior. Agent `skills` preloading loads listed Skills into the Agent context at launch, as documented for current Claude Code versions. Do not assume all Skills are preloaded or that unlisted Skills are unavailable.

## Common pitfalls

- unsupported or stale frontmatter fields;
- description and body disagree;
- overlapping descriptions;
- critical method hidden in an unreferenced resource;
- circular Skill dependencies;
- Skill body repeats project context or Agent role;
- references use invalid paths;
- runtime search is mistaken for preloading;
- static parsing is reported as runtime loading;
- model-invocation controls are confused with user menu visibility.

## Official documentation

- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents
