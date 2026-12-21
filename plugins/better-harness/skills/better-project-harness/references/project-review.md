# Project Harness Review

## Inventory

Inspect root and nested context files; project rules; skills; agents; hooks; scripts; package/build configuration; formatters; linters; type checkers; tests; CI; generators; and relevant automation.

For each asset, record its scope, owner, consumers, loading or trigger mechanism, and source of truth.

## Placement principles

Root context should be a concise project map: purpose, important paths, build/test commands, and critical constraints not already enforced elsewhere. Directory context should contain local facts, not repeat root instructions.

Rules should state durable constraints with explicit scope and exceptions. Do not use rules to archive all project knowledge or duplicate formatter, linter, schema, and CI behavior.

## Automation-first

Prefer code for objective requirements: formatting, linting, type checking, compilation, tests, schema validation, generated artifact freshness, and naming invariants. Use prose for context-sensitive decisions and rationale.

Document how to invoke an enforcement mechanism, what it guarantees, and where its configuration lives. Do not imply that prose itself enforces a requirement.

## Issue classification

- Harness architecture: duplicated ownership, conflicting components, missing handoffs.
- Component design: a skill, agent, or hook violates its specialist contract.
- Writing style: expression and information presentation; route to `better-writing`.
- Engineering quality: CI, test, or build defects owned by project engineering.
- Harness/project mismatch: AI instructions contradict actual tooling or repository facts.

## Evidence and acceptance

Every finding needs a path, configuration, command result, or reproducible behavior. Separate direct evidence from inference. A remediation is complete only when target structure exists, references resolve, deterministic checks pass, and representative tasks demonstrate intended loading or behavior.
