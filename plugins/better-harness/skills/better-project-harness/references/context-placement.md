# Project Context Placement Criteria

## 1. Root context files

Root `CLAUDE.md` / `AGENTS.md` should answer:
- what the project is;
- where its major modules live;
- important architecture facts;
- how to start, build, test, and validate;
- which project conventions must be known on most tasks;
- where more detailed information is maintained.

They should not become a full development handbook, technology encyclopedia, complete team-standard collection, Skill usage manual, workflow runbook, or history of discussions and remediation. Keep the root file a concise, accurate entry point.

## 2. Directory-scoped context

A directory context file owns facts unique to that subtree: internal module structure, local architecture, special build/test entry points, interfaces, or constraints not applicable elsewhere.

Do not repeat root project overview. If one rule applies to several non-contiguous paths, prefer a path-scoped rule rather than copies in several directory context files.

## 3. Rules

Rules own durable constraints: requirements for a class of files, migration safety, module-specific coding invariants, security, and compliance. Root context may point to important rules but should not duplicate their body.

## 4. Skills

Skills own reusable professional knowledge and task methods: API design, testing methods, code review, database migration, or release checks. Project context may record the actual stack, project-specific limits, and relevant entry points; it should not reproduce the entire methodology.

A project-specific Skill is not automatically reusable as a general plugin Skill. Separate project facts from transferable methods.

## 5. Agents

Root context should not duplicate Agent role definitions, execution methods, or output contracts. Put only globally relevant project facts in context.

## 6. Scripts

Scripts own deterministic operations: build, test, code generation, environment checks, and data validation. Context can explain purpose, invocation, and critical constraints, but should not reproduce the script implementation as long prose.

## 7. Placement decision sequence

For each piece of content ask:
1. Is it a verified project fact?
2. Must every session know it?
3. Is it unique to one directory?
4. Is it a constraint, method, role, or deterministic operation?
5. Is there already a canonical owner?
6. If this copy is removed, can the consumer still reach the information through the right entry point?
7. Does splitting improve loading and maintenance, or only create more files?

Placement depends on consumers and loading time, not topic keywords alone.

## 8. Necessary projections

Different consumers may need different levels of detail. Root context can point to test entry points, a test-directory file can explain test organization, and a Skill can explain general test design. This is not duplication if each has a distinct purpose and no independently maintained copy of the same fact.
