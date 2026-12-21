# Retired Command Material: Reusable Lessons Only

The former `better-command` Skill and its command-specific references are retired. This document preserves the general engineering lessons that remain useful without restoring the old command component as a current design entry point.

Do not use this file as a specification for current Claude Code command paths, frontmatter, argument expansion, visibility, or invocation. Claude Code's extension model evolves; verify current official documentation before migrating any legacy command artifact.

## 1. Entry points must earn their existence

A user-facing entry is justified only when it gives users a distinct, understandable way to start a task. Do not create multiple names for the same work, empty forwarding layers, or an entry that merely renames a step the main session can already perform.

For any current Skill or workflow entry, ask:
- What task does the user believe they are starting?
- What result will they receive?
- Is this distinct from an existing entry?
- Does the entry add useful orchestration, or only forward the request?
- If removed, can the user still complete the task without friction?

Do not split a workflow merely because it has many stages. Split only when the parts have distinct user goals, inputs, outputs, ownership, or acceptance conditions.

## 2. Inputs need a real execution contract

Classify inputs by effect:
- **Required:** without them the task cannot be performed reliably, such as a target module, pull-request identifier, file, or task identity.
- **Optional:** changes scope or emphasis but does not prevent the default task from completing.
- **Defaulted:** omitted safely only when a stable, low-risk default exists and the behavior is stated.

Every input must change a decision, scope, or result. Decorative parameters and options that are accepted but never used are false interfaces.

Do not ask users to provide facts that can be obtained reliably from the current repository or context. Conversely, do not guess high-impact missing values.

## 3. Parse inputs as data, not shell fragments

Distinguish original user text, positional values, named options, paths, multiple values, empty values, and omitted values. String concatenation is not a reliable parser.

When a value reaches a script or process:
- preserve argument boundaries rather than interpolating untrusted text into shell code;
- account for spaces, special characters, empty values, and path separators;
- resolve paths against an explicitly chosen project root rather than assuming the current working directory is the root;
- validate the accepted shape and range before performing side effects.

These principles apply to Skills, Agents, scripts, and workflow handoffs; they do not prescribe a retired command syntax.

## 4. Incomplete input and authorization

Handle missing information according to impact:
1. Retrieve facts that can be verified from the repository or trusted context.
2. Use a low-risk default only when its behavior is stable and disclosed.
3. Ask the user when a required decision cannot be inferred.
4. Stop when the missing item is authorization for a side effect.

Do not present an assumption as if the user supplied it. High-impact external actions—deletion, publication, deployment, credential changes, database changes, or external writes—need the appropriate explicit authorization. Routine internal steps do not need needless confirmation.

## 5. Orchestration, handoff, and ownership

A delegated task needs enough objective, scope, verified context, input resources, expected artifact, and acceptance criteria for the executor to work independently. Do not copy the entire parent workflow into the delegated role.

For each important artifact, assign one final owner. Other participants may review or provide evidence, but multiple writers without a decision owner create state and overwrite conflicts.

A stage is not complete because an executor returned a message. Check the expected artifact, evidence, and acceptance condition before advancing.

## 6. Failure, retry, and partial completion

- A failed prerequisite must stop dependent modification.
- Report exactly what completed, what did not, and what remains unknown.
- Do not retry a side-effecting operation blindly; inspect current state and establish idempotency first.
- Define whether retry is safe, whether inputs must be refreshed, and whether a human decision is required.
- Do not let a failure silently become success or allow later stages to consume an unverified result.

## 7. Dynamic context and environment assumptions

Dynamically retrieved context should supply only the facts needed for the task; it is not a second place to maintain the method. Handle failed retrieval, stale data, oversized output, and untrusted content explicitly.

Never assume the current working directory is the repository root. Resolve the root from a reliable repository signal or require an explicit path, then verify it before reading or modifying project files.

## 8. Historical review lessons

The retired review cases remain useful as general warning signs:
- duplicating a Skill's method in an entry point;
- duplicating an Agent's role contract in its caller;
- combining unrelated user tasks into one oversized entry;
- creating several aliases for identical work;
- accepting parameters that do not affect execution;
- assuming a fixed working directory;
- continuing after a failed prerequisite;
- building multi-hop forwarding chains with no independent value;
- inferring host visibility or invocation behavior from field names;
- imposing the same rigid ceremony on every task regardless of risk.

Use these as review prompts, not automatic findings. Confirm the current component type, evidence, consumer, and actual host behavior before reporting a defect.
