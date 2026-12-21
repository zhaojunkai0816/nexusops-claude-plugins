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
Use only for a real exclusion. Check contradictions with tools, whether a denied tool blocks the task, and whether the same boundary is already enforced elsewhere.

A read-only promise requires an effective boundary, not prose. Check indirect paths such as shell commands, interpreters, package scripts, and delegated tools. Removing Edit/Write alone may not eliminate write capability.

### permissionMode
Do not infer effective permissions from the field name. Check parent-session permissions, host behavior, plugin restrictions, and whether the Agent's actual tool calls remain subject to the parent. Verify with a minimal host test.

**Plugin-specific restriction:** Claude Code ignores permissionMode in plugin-provided subagents. Do not rely on it to enforce a plugin Agent's permission boundary. Use the supported tools / disallowedTools configuration and the host's permission system; test the effective behavior.

## 3. Model and execution limits

### model
Choose based on task complexity, latency, and cost. State a reason when overriding inheritance. Do not assign the same model to every Agent or infer model needs from its name.

### maxTurns
Set a limit only after estimating normal task complexity. Do not force termination before required validation. Distinguish complete delivery from partial work.

### background execution
Use for independent research or long-running work that does not need immediate interaction. Avoid it for high-risk tasks requiring frequent confirmation or tightly synchronized decisions. Check whether background mode changes tool availability and how results are handed back.

## 4. Skill preloading

The Agent skills field injects the full content of listed Skills into the subagent context at startup. It is an assembly mechanism, not merely a list of Skills the Agent may use.

Review:
- whether every core method is preloaded;
- whether irrelevant Skills are excluded;
- whether names and plugin namespaces are correct;
- whether the Agent body repeats a preloaded Skill's full method;
- whether prose mentions are incorrectly treated as preloading.

Current Claude Code documentation states that at most the first 32 distinct Skill names are preloaded. The skills field controls preloading, not access: unlisted Skills may still be discoverable through the Skill tool when that tool is available. A listed Skill that is missing, disabled, or cannot be invoked may be skipped with a debug-log warning. Skills configured with disable-model-invocation: true cannot be preloaded.

A runtime list saying "find and load these Skills" is not equivalent to startup assembly. The target is the smallest sufficient set, not the largest set.

## 5. Plugin subagent restrictions

Plugin-provided subagents do not support these frontmatter fields; Claude Code ignores them:
- permissionMode
- mcpServers
- hooks

Do not copy a project/user Agent configuration into a plugin Agent without checking this support boundary. For plugin-wide lifecycle hooks, use the plugin's hooks/hooks.json; for plugin-wide MCP servers, use the plugin's .mcp.json. These are plugin-level capabilities, not per-Agent configuration. If a task genuinely requires per-Agent hooks, inline MCP servers, or a per-Agent permission mode, reconsider whether the Agent belongs in the project or user scope instead of the plugin.

This restriction does not invalidate plugin Agent tools, disallowedTools, or skills configuration. Confirm each field against the current subagent frontmatter reference.

## 6. Context and isolation

### Project context
If the Agent excludes project context (for example, with a supported context-omission option), its body must not require rules it cannot see unless the caller explicitly passes those constraints. Choose among retaining context, passing a bounded context packet, or using an Agent that genuinely does not depend on project-specific rules.

### Worktree isolation
Use only when independent workspace changes are necessary. Define how the Agent receives the correct base state, avoids losing uncommitted changes, and returns/merges work. Check concurrent edits to shared files and the actual worktree path.

### memory
Persistent memory is for reusable role knowledge. Do not persist transient task status, project-specific secrets, or unverified conclusions. Define what is safe and useful to retain.

## 7. MCP servers and lifecycle hooks

For project/user Agents that support these fields, declare only services needed by the delegated task. Define behavior when a service is unavailable; never hard-code credentials. Lifecycle hooks are not a place to store methodology. Add them only when the Agent requires a real lifecycle-bound behavior with a documented contract.

For plugin Agents, use only the plugin-level hooks/hooks.json and .mcp.json mechanisms described above; do not place unsupported per-Agent fields in the Agent frontmatter.

## 8. Version and behavior verification

For advanced or consequential fields, test the target host:
- Skill preloading, the 32-distinct-name limit, and namespace resolution;
- whether a listed Skill is available and model-invocable;
- project-context visibility;
- tool restrictions and indirect shell paths;
- permission-mode interaction with the parent (where the Agent scope supports it);
- worktree creation and return behavior;
- background tool availability;
- memory persistence;
- whether plugin-specific unsupported fields are absent or ignored as expected.

Record host version, Agent scope (plugin, project, user, or managed), configuration, fixture, observed behavior, and limitations. A field's presence is not proof that its behavior works.

## Official references

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/plugins
