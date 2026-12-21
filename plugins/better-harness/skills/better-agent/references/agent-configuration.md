# Agent Configuration Review

Review Claude Code Agent/subagent frontmatter and execution configuration. Supported fields and behavior can change by version; verify uncertain behavior against current official documentation and the target host.

## 1. Identity and routing

### name
Check presence, host naming constraints, uniqueness, stable identity, and collision with project, user, or plugin agents.

### description
Describe the delegated task and when it should be selected. It must match the body, distinguish neighboring Agents, and avoid encoding the full methodology or workflow. Overlapping descriptions create routing competition.

## 2. Tool permissions

### tools
Determine whether the Agent needs every listed tool. Check task coverage, unnecessary capabilities, valid tool names, and whether delegation is restricted appropriately. Omission may inherit the available tool set; do not assume omission means least privilege.

### disallowedTools
Use only for a real exclusion. Check contradictions with `tools`, whether a denied tool blocks the task, and whether the same boundary is already enforced elsewhere.

### permissionMode
Do not infer effective permissions from the field name. Check parent-session permissions, host behavior, plugin restrictions, and whether the Agent's actual tool calls remain subject to the parent. Verify with a minimal host test.

A read-only promise requires an effective boundary, not prose. Check indirect paths such as shell commands, interpreters, package scripts, and delegated tools. Removing Edit/Write alone may not eliminate write capability.

## 3. Model and execution limits

### model
Choose based on task complexity, latency, and cost. State a reason when overriding inheritance. Do not assign the same model to every Agent or infer model needs from its name.

### maxTurns
Set a limit only after estimating normal task complexity. Do not force termination before required validation. Distinguish complete delivery from partial work.

### background execution
Use for independent research or long-running work that does not need immediate interaction. Avoid it for high-risk tasks requiring frequent confirmation or tightly synchronized decisions. Check whether background mode changes tool availability and how results are handed back.

## 4. Skill preloading

The Agent `skills` field is the assembly point for methods required on every invocation. Review:
- whether every core method is preloaded;
- whether irrelevant Skills are excluded;
- whether names and plugin namespaces are correct;
- whether the Agent body repeats a preloaded Skill's full method;
- whether prose mentions are incorrectly treated as preloading.

A runtime list saying "find and load these Skills" is not equivalent to startup assembly. The target is the smallest sufficient set, not the largest set.

## 5. Context and isolation

### Project context
If the Agent excludes project context (for example, with a supported context-omission option), its body must not require rules it cannot see unless the caller explicitly passes those constraints. Choose among retaining context, passing a bounded context packet, or using an Agent that genuinely does not depend on project-specific rules.

### Worktree isolation
Use only when independent workspace changes are necessary. Define how the Agent receives the correct base state, avoids losing uncommitted changes, and returns/merges work. Check concurrent edits to shared files and the actual worktree path.

### memory
Persistent memory is for reusable role knowledge. Do not persist transient task status, project-specific secrets, or unverified conclusions. Define what is safe and useful to retain.

## 6. MCP servers and lifecycle hooks

Declare only services needed by the delegated task. Define behavior when a service is unavailable; never hard-code credentials. Lifecycle hooks are not a place to store methodology. Add them only when the Agent requires a real lifecycle-bound behavior with a documented contract.

## 7. Version and behavior verification

For advanced or consequential fields, test the target host:
- Skill preloading and namespace resolution;
- project-context visibility;
- tool restrictions and indirect shell paths;
- permission-mode interaction with the parent;
- worktree creation and return behavior;
- background tool availability;
- memory persistence.

Record host version, configuration, fixture, observed behavior, and limitations. A field's presence is not proof that its behavior works.

## Official references

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
