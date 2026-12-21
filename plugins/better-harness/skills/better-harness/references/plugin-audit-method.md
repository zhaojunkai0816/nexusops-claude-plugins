# Plugin Audit Method

## 1. Audit objective

Determine whether a multi-component plugin is coherent, discoverable, reachable, executable, safe, and maintainable. Do not use component count, file count, or document length as quality proxies.

## 2. Inventory

Find actual Skills, Agents, Hooks, scripts, manifests, MCP/LSP configuration, references, tests, and critical resources. Record path, type, name, activation/entry description, declared responsibility, actual consumer, and related components. Distinguish an existing file from a registered and usable component.

## 3. Responsibility audit

For every component ask:
- What problem does it solve?
- What is its unique responsibility?
- Who consumes it?
- What does it depend on?
- What does it produce?
- What capability is lost if it is removed?

Look for duplicated responsibility, unrelated responsibilities in one component, pure forwarding layers, no-consumer components, and critical capabilities without reachable entry points.

## 4. Entry audit

Check whether users can discover the entry, its description matches actual behavior, neighboring entries compete, an entry bypasses a required stage, and a supposedly available entry exists only in documentation. Names alone do not prove usability.

## 5. Stage audit

For each important workflow, build a table:

| Field | Review question |
| --- | --- |
| Stage | What is the stage? |
| Purpose | What outcome does it own? |
| Executor | Who actually performs it? |
| Method | Which Skill or method is applied? |
| Input | What verified input is required? |
| Output | What artifact or result is produced? |
| Gate | What proves the next stage may begin? |
| Failure | What happens on failure or blockage? |
| Next | Who consumes the result? |

Find missing, duplicated, misordered, or unverifiable stages. Split only when the stage has an independent deliverable and acceptance condition.

## 6. Dependency graph

Nodes include Skills, Agents, Hooks, scripts, and configuration. Edges include invokes, delegates, preloads, loads, triggers, executes, produces, consumes, validates, and documents. A Markdown link is not an invocation.

Check cycles, reverse dependencies, multi-hop forwarding, isolated components, unreachable components, implicit runtime loading, and undeclared dependencies.

## 7. Duplication audit

Three layers:
- **Text:** identical paragraphs, repeated lines, near-duplicate files, repeated templates.
- **Responsibility:** multiple Agents doing the same work, multiple Skills owning one method, multiple entries starting the same workflow, several handlers implementing one invariant.
- **Facts/contracts:** repeated state definitions, output schemas, config schemas, handoff rules, or gates.

Distinguish justified projections from independently maintained copies.

## 8. Wiring audit

Check each edge:
- entry reaches the intended component;
- required Skills are preloaded or loaded through a supported mechanism;
- Agent permissions match the role;
- workflow artifacts are passed to consumers;
- acceptance checks actually run;
- Hook registration and event matching are correct;
- scripts have real callers;
- configuration and prose do not contradict each other.

## 9. Runtime audit

For critical flows, test entry invocation, argument propagation, Agent launch, Skill context assembly, failure gates, validation feedback, and repeated invocation safety. Static checks cannot establish runtime behavior.

## 10. Priority

- **P0:** unsafe operation possible; critical security gate ineffective; workflow advances without required verification; conflicting ownership can corrupt important state/artifacts.
- **P1:** core responsibility duplicated; critical component unwired; dependency cycle; incomplete handoff; competing entry paths; core method has no unique owner.
- **P2:** unnecessary forwarding, unclear descriptions, low-value intermediate files, avoidable templates, readability/maintenance problems.

## 11. Report and boundaries

Lead with the overall conclusion, then findings with ID, priority, paths, evidence, impact, root cause, and remediation. Include architecture graph, target design, remediation order, and unknowns.

Static analysis proves structure. Semantic review judges responsibility and design. Runtime tests prove observed behavior. Keep these evidence classes separate.
