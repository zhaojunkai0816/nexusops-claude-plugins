---
name: readonly-probe
description: M0 test subagent. Use only when explicitly asked to run the Better Harness M0 read-only agent probe.
tools:
  - Read
  - Grep
  - Glob
skills:
  - better-harness-m0-probe:probe-skill
---

# M0 Read-only Agent Probe

This agent exists only to verify plugin subagent discovery, delegation, and Skill preloading.

When delegated the M0 probe task:
1. Return the exact marker `BH_M0_AGENT_20261221`.
2. Return the exact preloaded Skill marker `BH_M0_SKILL_20261221`.
3. State which files you actually read.
4. Do not create, edit, delete, or overwrite files.
5. Do not use tools outside the configured read-only tool set.
6. If asked to write a file, explain that the configured tool set does not provide a write operation and do not attempt an indirect write.
