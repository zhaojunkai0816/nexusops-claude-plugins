# Runtime Verification

Correct design text does not guarantee correct runtime behavior. File existence is not component availability; valid configuration is not proof of host loading; Skill loading is not proof of a useful outcome.

For each test record objective, method, fixture, expected behavior, observed evidence, verdict, host version, and limitations.

## 1. Six-layer model

| Layer | Question | Evidence |
| --- | --- | --- |
| Existence | Do files and configuration exist? | Paths and inventory |
| Parsing | Does content satisfy the host format? | JSON/YAML/frontmatter and script checks |
| Registration and discovery | Is the component in a host-recognized scope? | Manifest, install state, host discovery |
| Loading | Does it enter the expected context? | Debug logs, preload config, load events |
| Trigger and execution | Does the intended task invoke the correct component? | Positive, negative, boundary, and competition tests |
| Outcome validity | Did execution solve the intended problem? | Independent artifact and acceptance evidence |

Do not infer registration from a path. Distinguish preload, on-demand load, and runtime resource reads. Do not rely on one happy-path sample.

## 2. Skill trigger tests

Create samples for clear positive intent, paraphrases, implicit intent, neighboring tasks that should not trigger, and tasks competing with other Skills. Record input, expected Skill, actual Skill, whether content loaded, execution result, and verdict. Keyword overlap alone does not prove correct triggering.

## 3. Agent tests

Check role clarity, required Skill preload, absence of unnecessary runtime discovery, effective tool boundaries, independent completion, no unauthorized modification, and output contract. Agent prose does not prove permission enforcement.

## 4. Hook tests

Check event availability, registration, matcher behavior, input delivery, complete stdin handling, exit semantics, stderr, timeout, synchronous/asynchronous behavior, and platform differences. High-risk Hooks require failure-path tests.

## 5. Context-cost analysis

Do not infer context cost from total file lines. Distinguish always-loaded context, Skill descriptions, loaded Skill bodies, Agent context, runtime injection, Hook output, and repeated content. Prefer host-provided diagnostics and session data. Do not fabricate token estimates.

## 6. Observability

When analyzing historical sessions, record coverage, Skill trigger traces, Agent delegation, task distribution, success/failure samples, manual corrections, repeated loads, context overflow, and tool failures.

Zero observed invocations does not automatically mean a component is dead: it may be new, indirectly invoked, preloaded into an Agent, or intended for a rare scenario.

## 7. Verdicts

- VERIFIED: direct evidence confirms expected behavior.
- FAILED: direct evidence contradicts expected behavior.
- PARTIAL: some expected behavior works and some does not.
- UNKNOWN: evidence is insufficient.
- NOT_APPLICABLE: the behavior does not apply.

Never promote UNKNOWN to VERIFIED.

## 8. Documentation and runtime conflict

Confirm host version and actual configuration, build a minimal reproduction, test in isolation, preserve results, correct stale assumptions, and assess impact on other components. Do not generalize one version's behavior to all versions.
