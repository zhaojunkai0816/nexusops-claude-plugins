---
name: better-hook
description: Use when designing, implementing, reviewing, optimizing, or verifying Claude Code lifecycle hooks, including event selection, matchers, handler contracts, registration, security, performance, and runtime behavior.
user-invocable: false
---

# Better Hook

Own the engineering method for Claude Code lifecycle hooks: design, implementation, review, optimization, and verification. A Hook is **lifecycle-driven deterministic automation**. Use it only when a behavior must happen at a specific host lifecycle point and should not depend on the model remembering to do it.

Do not confuse Claude Code's `hooks/hooks.json` lifecycle mechanism with other host event systems or in-process plugin modules. Confirm the target product and version.

## Non-negotiable principles

- Choose the mechanism before choosing Hook. Persistent instructions, reusable methods, explicit user actions, independent roles, deterministic scripts, lifecycle automation, and external services have different owners.
- Event semantics are not inferred from event names. Check whether an event can block, return a decision, modify behavior, run repeatedly or concurrently, and what its output channels mean.
- A matcher filters applicable events; it is not an authorization boundary.
- Deterministic checks belong in command/script handlers. Use prompt or Agent handlers only when model judgment is genuinely required and latency/cost are acceptable.
- Read stdin completely; validate schema, types, lengths, and paths; treat payloads and repository content as untrusted.
- Never build shell code from untrusted input. Prefer argument arrays; avoid `eval`.
- stdout, stderr, and exit status are protocol channels. Their semantics are event-specific.
- A zero process exit code does not prove business success. Valid JSON does not prove the Hook ran.

## Five work modes

| Mode | Purpose | Read |
| --- | --- | --- |
| Design | Necessity, event, matcher, handler and side-effect boundaries | `references/design.md` |
| Implement | Input/output contract, registration, script engineering | `references/implementation.md` |
| Review | Reconstruct behavior; assess necessity, lifecycle, contract, safety, evidence | `references/review.md` |
| Optimize | Measure cost; reduce unnecessary work; manage state/concurrency | `references/optimization.md` |
| Verify | Static, unit, integration, and real-host tests | `references/verification.md` |

Load only the reference for the active mode.

## Design

Start with the invariant that must hold, when it must hold, whether the Hook observes, supplements, or blocks, and what happens on failure. Select the narrowest supported event and matcher. Specify permissions, network access, file scope, idempotency, repeated invocation, concurrency, and validation evidence before implementation.

## Implement

Define host/version, registration location, event/matcher, handler type, input schema, output/exit semantics, timeout, permissions, side effects, and failure behavior. Use `${CLAUDE_PLUGIN_ROOT}` for plugin-owned script paths where supported; do not assume the process starts in the repository root. When changing shared settings, read and preserve existing unrelated entries; never replace the whole settings file to add one Hook.

## Review

Trace each Hook from registration through event delivery, matcher, handler, host interpretation, and final effect. Review necessity, lifecycle compatibility, input/output contract, permissions and side effects, and runtime evidence. A read-only audit does not modify production Hooks.

Use KEEP, SIMPLIFY, MERGE, RESTRUCTURE, REMOVE, or UNKNOWN as disposition. Valid JSON is not sufficient evidence of a valid Hook.

## Optimize

Start with a measured problem and baseline. Prefer, in order: remove unnecessary work, narrow triggers, reuse host capabilities, reduce process and I/O overhead, then consider caching or concurrency. Re-check coverage, exit semantics, permissions, side effects, and failure behavior after optimization.

Default to stateless handlers. Any lock, cache, deduplication store, or cross-call state needs a clear owner, lifecycle, atomicity, concurrency model, cleanup, and recovery path. A lock without recovery can turn a performance issue into an availability issue.

## Verify

Use four levels:
1. Static config and script checks.
2. Handler unit tests with representative fixtures (synthetic fixtures are not proof of real host payloads).
3. Isolated integration tests for registration, process, environment, paths, and dependencies.
4. Real-host event tests with logs proving event delivery, matcher selection, handler execution, host interpretation, and intended effect.

Test failure, malformed output, timeout, unavailable dependencies, repeated events, concurrency, and recovery. Do not trigger destructive behavior in a production workspace merely to test it.

Use verdicts VERIFIED, FAILED, PARTIAL, UNKNOWN, or NOT_APPLICABLE. Never promote UNKNOWN to VERIFIED.

## Self-check

- [ ] Lifecycle automation has a demonstrated advantage over a simpler mechanism.
- [ ] Event semantics and version support are sourced and verified.
- [ ] Matcher is not used as authorization.
- [ ] Inputs are validated and untrusted data is not interpolated into shell.
- [ ] stdout/stderr/exit behavior follows the event contract.
- [ ] Tests cover success and failure paths.
- [ ] Performance changes have before/after evidence.
- [ ] Unverified runtime behavior is explicitly UNKNOWN.
