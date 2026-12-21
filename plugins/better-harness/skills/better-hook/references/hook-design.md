# Hook Design, Implementation, and Verification

## Mechanism and contract

A hook must satisfy a lifecycle requirement that an on-demand script, CI job, or skill cannot satisfy as well. Define event, matcher, input, handler, permissions, side effects, timeout, success/failure signals, and recovery.

Matchers select events; they do not authorize filesystem, network, or tool access. Enforce security in the handler and execution environment.

## Implementation

Prefer a small deterministic script with explicit inputs and outputs. Avoid hidden current-directory assumptions, interactive prompts, unbounded network calls, and implicit mutable state. Validate paths and quote arguments.

## Verification

Test matching and non-matching events, malformed or missing input, timeout, non-zero exit, repeated invocation, side-effect boundaries, and target-host compatibility. Record host version, fixture, expected result, observed result, and logs. Static JSON validation does not prove lifecycle execution.
