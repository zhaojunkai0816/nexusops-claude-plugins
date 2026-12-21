# Hook Design Criteria

Load this reference when selecting lifecycle automation, events, handlers, or matchers.

## 1. Choose the mechanism

| Need | Prefer |
| --- | --- |
| Persistent instruction | Project context or rules |
| Reusable task method | Skill |
| Independent delegated role | Agent |
| Explicit deterministic operation | Script |
| Automatic lifecycle behavior | Hook |
| External service | MCP |
| Authorization boundary | Host permission system or another supported enforcement mechanism |

A Hook may invoke a script, but a script does not become a Hook merely because it is executable. Use Hook only when lifecycle attachment has a concrete benefit: the behavior must happen automatically, every relevant event must be covered, or a deterministic gate must not rely on model initiative.

When rejecting Hook, identify the simpler alternative.

## 2. Minimum architecture

Include only what the behavior needs: event selection, applicability filtering, handler execution, input/output handling, failure behavior, and side-effect control.

### Single responsibility
One handler should perform one coherent operation. Split only when trigger, permissions, failure behavior, side effects, ownership, or tests materially differ. Do not split tiny operations into processes for directory aesthetics.

### Composition
For multiple handlers on one event, determine concurrency/order guarantees, shared mutable state, assumptions that one handler ran first, and failure interactions. Do not rely on undocumented ordering. If ordering matters, orchestrate explicitly inside a handler.

### State ownership
Prefer stateless execution. If state across invocations is required, define owner, storage, lifecycle, atomicity, concurrency, cleanup, and interruption recovery. Do not recreate state the host already guarantees.

### Plugin boundary
Reusable plugin Hooks may reference plugin-owned scripts. Hooks depending on project-specific facts belong in project configuration. Do not duplicate the same implementation in plugin and project without an explicit ownership and override strategy.

## 3. Event and lifecycle selection

Confirm host product, version, execution environment, configuration source, and scope. Same-named events in different coding tools may have different contracts.

Select an event based on when an invariant must hold:
- pre-operation validation: relevant pre-tool event;
- post-operation observation: relevant post-tool event;
- session initialization: session-start event;
- preserve context before compaction: pre-compaction event;
- cleanup at session end: session-end event.

These are design examples, not a substitute for checking the current event contract.

For each event verify: can it block, return a decision, modify the operation, expose output, fire repeatedly or concurrently, and exist in the target version?

Record minimum host version, documentation source, tested version, environment, and known differences for version-sensitive behavior.

## 4. Matcher and trigger design

Keep four concepts separate:
- event: lifecycle point;
- matcher: host-supported event filter;
- handler filter: application-level condition;
- authorization: whether the operation is permitted.

Matcher and handler filtering are not authorization.

Prefer positive selection. State what must match and must not match, case sensitivity, exact/pattern/host-defined semantics, and missing-value behavior. Do not assume regex behavior unless documented.

Review trigger competition: overlapping matchers, duplicated work, multiple owners for one invariant, conflicting decisions, repeated context injection, and multiplied performance cost.

Estimate event frequency (per session, prompt, tool, file, or stream). Put expensive work behind the narrowest valid trigger. Do not call an event "rare" without evidence.

Test expected positive and negative cases, near-match cases, case/format variations, missing fields, unexpected tool names, repeated events, and concurrency.

## 5. Design acceptance

Necessity is justified; event contract is sourced; handler responsibilities and dependencies are explicit; side effects are bounded; failure behavior is understood; and a feasible runtime test exists. Do not implement before the execution contract is clear.
