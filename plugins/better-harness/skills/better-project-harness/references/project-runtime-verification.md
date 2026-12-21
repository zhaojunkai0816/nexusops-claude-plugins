# Project Harness Runtime Verification

A project harness is effective only when its components are discovered, loaded, triggered, and produce the intended result in the actual host and repository. File existence and valid syntax are necessary but insufficient.

For each important behavior, record: target, host/version, project snapshot, test method, fixture or task input, expected behavior, observed evidence, verdict, and limitations. Do not turn an assumption into a verified result.

## 1. Six-layer verification model

| Layer | Question | Typical evidence |
| --- | --- | --- |
| Existence | Does the intended file/configuration exist at the expected path? | Repository tree, file inventory, configuration |
| Parsing | Does the host or parser accept its syntax and structure? | YAML/JSON parser, frontmatter parser, script syntax check |
| Registration and discovery | Is the asset in a host-recognized location and available to the session? | Host status, plugin list, skills/agents/hooks commands, settings |
| Loading | Does the intended content enter the correct context at the correct time? | Debug logs, context inspection, preload configuration, loaded file evidence |
| Trigger and execution | Does the intended task/event actually activate the component and execute its behavior? | Positive, negative, boundary, and competing-trigger tests |
| Outcome validity | Did the behavior achieve its intended project result without unacceptable side effects? | Tests, artifact inspection, independent verification, task result |

Keep the layers separate. A Markdown link is not a load event. A plugin manifest is not proof that a plugin installed. A Skill description being visible is not proof that the Skill body loaded.

## 2. Project context and rules

For CLAUDE.md, AGENTS.md, and directory context:
- Verify which files the target host discovers from the actual working directory.
- Check parent/child inheritance and nested-directory behavior.
- Confirm whether AGENTS.md is consumed by the host or only by another coding tool.
- Check whether context exclusions on an Agent alter what it receives.
- Verify path-scoped rule matching against files inside and outside the intended scope.
- Inspect effective settings precedence where project, local, user, and managed settings overlap.

Do not infer loading from filenames or from behavior observed in a different host/version.

For rules, separate three conclusions:
1. Content correctness: the constraint is accurate, actionable, and correctly scoped.
2. Loading correctness: the host loads it for the intended tasks/files.
3. Behavioral effectiveness: the model follows it in representative situations.

A rule may pass one dimension and fail another.

## 3. Skill verification

For important Skills, test:
- positive requests using expected wording;
- paraphrases and implicit intent;
- adjacent requests that should not activate it;
- overlap with neighboring Skills;
- manual invocation where enabled;
- reference paths and conditional resource loading;
- any script or external dependency used by the method.

Record expected Skill, actual Skill, whether its body loaded, and the observed result. Without invocation telemetry or a reproducible session, mark activation UNKNOWN rather than claiming hit rates.

## 4. Agent verification

Check:
- whether the Agent is discovered at the intended scope;
- whether the description routes appropriate tasks;
- whether required Skills are actually preloaded;
- whether tools and disallowed tools create the intended capability boundary;
- whether project context is present or deliberately passed;
- whether worktree, background execution, and memory behave as expected;
- whether the Agent returns the required artifact and evidence;
- whether read-only promises hold against indirect execution paths.

Agent prose does not enforce tool permissions. A frontmatter field being present does not prove the host honors it, especially for plugin-provided Agents with scope-specific field restrictions.

## 5. Hook verification

Trace the full path: registration → event → matcher → handler → input delivery → output interpretation → original operation/result.

Test the actual host event, not only a synthetic script invocation. Include relevant failure cases: malformed input, missing dependency, non-zero exit, timeout, repeated event, concurrent event, and output rejected by the host. Confirm whether the original operation continues or is blocked as designed.

## 6. Scripts, tests, and CI

For deterministic tooling:
- run the exact documented command from the supported working directory;
- verify exit status and inspect output, not just process completion;
- test both valid and invalid fixtures;
- confirm paths and dependencies work in clean CI environments;
- check generated artifacts for freshness where applicable;
- distinguish a script test from the host actually invoking that script.

A passing unit test proves the tested code path under its fixture. It does not prove the project harness registered or called the script.

## 7. Context cost and observability

Do not infer token cost from file size or line count. Separate:
- always-loaded context;
- Skill and Agent descriptions visible for discovery;
- full Skill content loaded on activation;
- Agent-specific context and preloaded Skills;
- hook output returned to the model;
- runtime tool results and duplicated context.

Use host-provided context inspection, debug logs, or telemetry when available. If reliable token data is absent, report the cost qualitatively and do not invent numbers.

When reviewing historical usage, check observation coverage, task-type distribution, Skill activations, Agent delegations, failures, human corrections, repeated loading, context overflow, and tool errors. Zero observed activations do not prove a component has no value if observation coverage or task exposure is incomplete.

## 8. Verdicts

- VERIFIED: direct evidence shows the expected behavior.
- FAILED: direct evidence shows behavior does not meet the expectation.
- PARTIAL: some required behavior works and some does not.
- UNKNOWN: evidence is insufficient.
- NOT_APPLICABLE: the behavior does not apply to this project or component.

Never promote UNKNOWN to VERIFIED. State which layer is verified; do not use one successful layer as proof of all later layers.

## 9. Documentation and runtime conflict

When current documentation, project instructions, and observed behavior disagree:
1. Record the host and version.
2. Confirm the effective configuration and settings source.
3. Create the smallest safe reproduction.
4. Test in an isolated project or fixture.
5. Preserve command output or debug evidence.
6. Correct stale project assumptions and assess affected consumers.
7. Avoid generalizing one version's result to every host or release.
