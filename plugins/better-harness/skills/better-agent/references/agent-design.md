# Agent Design and Configuration

## Necessity test

Use the main session plus a skill unless independent responsibility, context isolation, different permissions, or genuine parallelism adds material value.

## Role contract

Define delegated outcome, responsibilities and exclusions, required inputs, output, failure behavior, and parent handoff. Keep the contract proportional to the task.

## Configuration review

- Name and description must match the delegated outcome.
- Tools must be least-privilege; account for shell-mediated side effects.
- Preload only methods needed on every invocation.
- Preserve project context when the role must follow it.
- Use isolation only with a clear workspace and merge plan.
- Verify host field behavior on the target Claude Code version.

## Collaboration

Every shared artifact has one write owner. Avoid nested delegation, circular waits, and agents without consumers. Record what was delegated, what was returned, and who owns final decisions.
