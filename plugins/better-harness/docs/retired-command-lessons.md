# Retired Command Material: Reusable Lessons Only

The former `better-command` component is retired. This document is not a current component specification and must not be used to recreate the retired command mechanism.

Only general design lessons remain useful across current Skills, Agents, and workflows:

- A user-facing entry needs independent value; do not create duplicate or empty forwarding layers.
- Every input parameter must change a decision or execution result. Remove decorative or unused parameters.
- Distinguish required input, optional scope modifiers, and safe defaults. Do not guess missing high-impact inputs.
- High-impact external side effects require explicit authorization; ordinary internal steps do not need needless confirmation.
- A delegated task needs enough objective, scope, verified context, inputs, expected artifact, and acceptance criteria to execute independently.
- A failed prerequisite must stop dependent modification; partial completion and unknown results must be reported honestly.
- Do not retry side-effecting operations blindly. Establish idempotency or inspect current state first.
- Do not assume current working directory equals project root.
- Do not treat a textual mention as an invocation or a documented entry as a discovered host entry.

Command-specific paths, argument syntax, frontmatter, visibility controls, and invocation behavior are intentionally excluded from current guidance. Consult current Claude Code documentation if legacy migration requires understanding an old command configuration.
