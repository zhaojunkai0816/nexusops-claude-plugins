# Plugin Architecture and Review

## Component selection

| Need | Prefer | Use when |
| --- | --- | --- |
| Reusable task method and entry point | Skill | The model needs repeatable method or knowledge. |
| Independent context, parallel work, or restricted tools | Agent | Delegation materially improves isolation, throughput, or safety. |
| Deterministic action at a lifecycle event | Hook | The behavior must happen at that event. |
| Objective repository check or transformation | Script | Code can compute the result reliably. |
| Static platform configuration | Manifest/configuration | The host provides a native declarative mechanism. |

## Ownership

Every behavior, policy, and maintained fact needs one owner. Consumers may reference the owner but should not copy its full method. The harness entry owns whole-plugin architecture; specialist skills own component methods; agents own role contracts; scripts own deterministic implementation; hook configuration owns lifecycle wiring.

## Composition graph

Distinguish relationships:

- **invokes**: a user or orchestration step calls a skill.
- **loads**: a skill explicitly reads a reference.
- **delegates**: a parent session assigns a bounded task to an agent.
- **executes**: a script performs deterministic work.
- **triggers**: a host lifecycle event starts a hook.
- **validates**: a test supplies evidence.

Do not describe a relationship as automatic unless the host guarantees it. A skill cannot assume another skill loaded just because it mentions its name.

## Review dimensions

1. Capability coverage and usable entry points.
2. Component necessity and distinct value.
3. Ownership and single source of truth.
4. Composition, handoffs, dependencies, and cycles.
5. Loading and discovery.
6. Runtime behavior.
7. Maintainability and proportional complexity.
8. Permission and side-effect safety.

## Evidence and findings

Scripts establish file, metadata, and path facts. Host validation establishes parsing and discovery where available. Specialist methods judge semantics. Runtime tests establish behavior. Each finding includes severity, affected path, evidence, impact, recommendation, confidence, and validation still needed.

Use VERIFIED, FAILED, PARTIAL, UNKNOWN, or NOT_APPLICABLE for validation status. Never treat static presence as proof of runtime loading.
