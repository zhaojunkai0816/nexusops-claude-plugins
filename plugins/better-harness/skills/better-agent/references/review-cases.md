# Agent Review Cases

Use these cases as diagnostic prompts, not as automatic findings. Confirm the actual configuration and consumers before deciding.

## 1. Shared protocol preloaded, core method omitted
**Anti-pattern:** An Agent preloads a generic collaboration protocol but lists domain Skills in prose for runtime discovery.

**Why it fails:** Core methodology is not assembled at launch; execution depends on uncertain discovery; the body maintains a second loading list.

**Better:** Preload methods required for every invocation. Keep the collaboration protocol focused on shared coordination constraints.

## 2. Agent body duplicates a Skill
**Anti-pattern:** The Agent repeats a complete test methodology, coverage policy, and test-design procedure while preloading a testing Skill.

**Why it fails:** One method has two owners and drifts.

**Better:** Agent owns role contract; Skill owns method. Add only role-specific constraints.

## 3. Context is excluded but required
**Anti-pattern:** The Agent excludes project context while being instructed to follow all project rules.

**Why it fails:** The required context may not be visible.

**Better:** Retain project context, pass the necessary constraints explicitly, or remove the dependency. Verify visibility.

## 4. Read-only role has write capability
**Anti-pattern:** Body promises read-only review while configuration permits file-edit tools or shell-mediated writes.

**Why it fails:** Prose cannot enforce permissions.

**Better:** Restrict tools and inspect indirect execution paths. Test the boundary in a safe fixture.

## 5. Every Agent uses the same giant template
**Anti-pattern:** Every role repeats generic protocol, gates, performance rules, retry ceilings, and output templates.

**Why it fails:** Duplication obscures role differences and raises maintenance cost.

**Better:** Give shared protocol one owner; include only role-specific content. Add gates according to risk.

## 6. Multiple Agents own the same artifact
**Anti-pattern:** Two Agents can both modify a requirements baseline, test ledger, or architecture decision with no final owner.

**Why it fails:** Conflicting updates and unclear accountability.

**Better:** Assign one write owner. Others may review or supply evidence.

## 7. Split only to create parallelism
**Anti-pattern:** A sequential task is split into Agents and then another Agent must recombine the same work.

**Why it fails:** Coordination and context duplication cost more than the parallelism gained.

**Better:** Parallelize only independent tasks with bounded deliverables and independent acceptance checks.

## 8. Description contains the whole workflow
**Anti-pattern:** Description lists every execution step.

**Why it fails:** Routing metadata becomes a second procedure and trigger semantics become vague.

**Better:** Description identifies the delegated task; body owns the method.

## 9. All Agents inherit all tools
**Anti-pattern:** Auditors, document analysts, and implementation roles receive identical broad tools by default.

**Why it fails:** Risk and capability boundaries differ by role.

**Better:** Review each role's least-sufficient tool set. Inheritance is a decision, not a template.

## 10. Configuration is declared correct without a runtime test
**Anti-pattern:** Valid frontmatter is treated as proof that Skills preload, context is isolated, and tools are restricted.

**Why it fails:** Parsing does not establish host behavior.

**Better:** Separate static validation, discovery/loading, delegation, permission behavior, and semantic review. Record unknowns as UNKNOWN.
