# Better Harness

A specialist toolkit for designing, auditing, and improving Claude Code plugin and project harnesses.

## Install

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops
```

## Entry Skills

| Skill | Primary ownership |
| --- | --- |
| `better-harness` | Plugin product boundary, component architecture, composition, audit, packaging, and runtime effectiveness |
| `better-project-harness` | Project context, rules, Skills, Agents, Hooks, scripts, automation, and project-wide governance |
| `better-writing` | Cross-component writing style; not professional/domain correctness |
| `better-skill` | Skill necessity, trigger, method, references, loading, and platform compatibility |
| `better-agent` | Agent necessity, role contract, tool permissions, context, Skill assembly, and delegation |
| `better-hook` | Hook necessity, lifecycle design, handler contract, implementation, optimization, and verification |

## Agent

`writing-reviewer` is a read-only specialist for broad style reviews. It preloads `better-writing`; it does not own or duplicate the writing methodology.

## Architecture decisions

- No Hook is shipped in the first release: no lifecycle behavior has been demonstrated to be necessary.
- One Agent is shipped because broad style reviews can benefit from independent context and a read-only role boundary. Ordinary style checks can still be done directly with the Skill.
- Scripts provide deterministic evidence only; semantic design and style decisions remain with Skills.
- Former `better-agent-md` and `better-rule` knowledge is owned by `better-project-harness`.
- Former `better-plugin` knowledge is owned by `better-harness`.
- Former `better-command` is retired and is not reintroduced as a current component.

See [the migration map](docs/migration-map.md) for the disposition of the original export.
