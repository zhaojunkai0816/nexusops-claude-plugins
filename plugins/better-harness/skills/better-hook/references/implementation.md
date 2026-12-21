# Hook Implementation Criteria

Load this reference when writing Hook configuration or handler scripts.

## 1. Execution contract

Every handler needs a contract: event, input source/format, required and optional fields, output, exit meaning, timeout, permissions, side effects, and failure behavior. The exact contract depends on host and event.

### Input
Command Hooks commonly receive event data on stdin as JSON. Read the complete input. Handle empty input, malformed JSON, missing fields, unexpected types, oversized values, and untrusted content. Do not assume all events share one schema.

### Output channels
For the chosen event, confirm whether stdout is structured output, stderr is user-visible or diagnostic, JSON decisions are supported, exit status changes the operation, and output enters model context. Keep debug text off stdout when the host expects structured data.

### Exit status and failure
There is no universal exit-code policy. Check the event contract before using a status to block, continue, or report failure.

Classify malformed input, missing dependency, permission denial, external process failure, network failure, timeout, internal exception, invalid output, and host rejection. For each decide whether to continue, return a documented decision, report actionable diagnostics, or block. Never silently turn unknown failure into success.

### Time and resources
Bound host timeout, handler timeout, child-process timeout, network timeout, input/output size, CPU, and memory as appropriate. Do not leave runaway child processes.

### Idempotency
Events may repeat. If repetition is unsafe, define detection, idempotency key, state lifecycle, concurrency, and cleanup. Do not add deduplication state when the operation is naturally repeatable.

## 2. Registration and configuration

Potential registration locations include user/project settings and plugin `hooks/hooks.json`; scope and supported frontmatter vary by host/version. Confirm the current Claude Code documentation before relying on any location.

The common configuration shape is event → matcher group → handler list, but field names and semantics must be checked against the target version. A minimal example should be treated as illustrative until validated.

When merging settings:
- read the existing file first;
- preserve unrelated entries;
- check duplicate handlers and overlapping matchers;
- validate the merged result;
- never replace an entire settings file merely to add one Hook.

Use `${CLAUDE_PLUGIN_ROOT}` for plugin-owned paths where supported. Do not assume shell starts in repository root, a fixed home directory, or a developer-specific path. Test worktree path behavior.

## 3. Script engineering

One script should own one bounded operation. Separate event interpretation, business validation, external calls, and result formatting when responsibilities genuinely differ.

Validate at the boundary: JSON parsing, field presence/types, string length, numeric range, enum values, normalized paths, and unexpected inputs.

For process execution:
- prefer argument arrays over shell strings;
- never interpolate external input into shell code;
- avoid `eval`;
- use explicit working directory and executable path;
- check child exit status and enforce timeout.

For file operations:
- validate the target;
- create only required parent directories;
- do not overwrite unrelated content;
- use atomic replacement when partial writes would be harmful;
- handle interruption and symlinks deliberately;
- bound scans and exclude secrets/unrelated paths.

Logs should state the failed operation, stage, and corrective action. Never log credentials or entire sensitive payloads.

Prefer standard libraries. If external dependencies are required, declare and pin them, verify availability, and define missing-dependency behavior. Do not auto-download code without explicit security design.

Keep a script inside its owning Skill when only that Skill uses it. Put shared scripts in a shared location only when a real shared owner exists.

## Red lines

Do not invent event fields or response properties. Do not embed complex scripts inside JSON. Do not add state without a requirement. Do not auto-install dependencies without authorization. Do not perform destructive demonstrations. Do not claim runtime success without runtime evidence.
