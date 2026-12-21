# Better Harness

A specialist toolkit for designing and governing Claude Code harnesses.

## Install

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops
```

## Skills

| Skill | Owns |
| --- | --- |
| `better-harness` | Plugin-level architecture, component selection, composition, ownership, packaging, and whole-plugin review. |
| `better-project-harness` | Project context, rules, skills, agents, hooks, scripts, automation, and project-level governance. |
| `better-writing` | Cross-component writing style only; not domain correctness. |
| `better-skill` | Skill necessity, trigger, method, loading, references, and validation. |
| `better-agent` | Agent necessity, role contract, tools, context, and delegation. |
| `better-hook` | Lifecycle automation design, implementation, review, and verification. |

## Agent

`writing-reviewer` performs read-only, large-scope writing-style reviews using `better-writing`.

## Design boundaries

Skills package methods. Agents provide independent execution context or permission boundaries when justified. Scripts check deterministic facts. Hooks are intentionally absent until a real lifecycle requirement is demonstrated. Writing style is independently reviewable; professional semantics remain with the corresponding specialist method.

## Checks

```bash
python scripts/inventory.py
python scripts/validate.py
python -m unittest discover -s tests
```
