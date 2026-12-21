# Skill Design Criteria

## Responsibility and necessity

A Skill needs a real task, consumer, and distinct method or knowledge contribution. Ask what capability disappears if it is removed. Do not create a Skill only to make a directory or name a step.

A Skill may be reference-oriented or action-oriented. Its shape follows the task, not a universal template.

## Content compression

Remove generic knowledge, slogans, history, repeated conclusions, and material that does not change action or decisions. Keep rationale, exceptions, safety constraints, and failure handling when they affect behavior. Do not use line count as a quality metric.

## Dependency direction

Prefer one-way ownership. Avoid Skills that mutually reference one another as a substitute for orchestration. Distinguish explicit loading, Agent preloading, runtime resource reads, and ordinary mentions.

## References admission

A reference is justified when the information is substantial and not required on every invocation. The main Skill must state exactly when to read it. Avoid tiny references that only add navigation overhead.

## Scripts admission

Use scripts for deterministic checks and transformations. Keep semantic decisions in the Skill. Scripts should have clear arguments, outputs, exit behavior, dependencies, and safe failure handling.

## Trigger design

Description should identify task and activation boundary, not contain the full workflow. Avoid broad terms that overlap with neighboring Skills. Consider clear positive, paraphrased, implicit, negative, and competing trigger cases.

## Acceptance

A Skill is useful when its intended reader can identify when to use it, apply the method, handle missing inputs and failure, reach its references, and produce an observable outcome.
