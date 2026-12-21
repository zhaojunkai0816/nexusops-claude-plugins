---
name: better-hook
description: Use when designing, implementing, reviewing, optimizing, or verifying Claude Code hooks and other lifecycle-triggered deterministic automation.
---

# Better Hook

Design hooks as deterministic lifecycle automation. A hook is justified when an action must occur at a specific host event and should not depend on the model remembering to perform it.

## Choose the mechanism first

- Hook: lifecycle-bound behavior.
- Script or CI job: deterministic check that can run on demand.
- Skill: contextual reasoning and reusable method.
- Agent: independent context, permissions, or parallel work.

## Design rules

- Matchers select events; they are not authorization boundaries.
- Keep handlers bounded and deterministic where possible.
- Use scripts for mechanical work; invoke model judgment only when necessary.
- Define inputs, outputs, permissions, timeout, failure policy, and side effects.
- Make handlers observable and idempotent where practical.
- Do not add hooks without a demonstrated lifecycle requirement.

## Workflow

1. State the lifecycle requirement and why simpler mechanisms are insufficient.
2. Select event and matcher.
3. Define execution and failure contracts.
4. Implement the smallest handler.
5. Review security, performance, state, and compatibility.
6. Test positive, negative, failure, and repeated-invocation paths.

Read `references/hook-design.md` for implementation and verification criteria. Use `better-writing` for style-only review.
