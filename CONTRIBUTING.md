# Contributing

## Structure

- Marketplace catalog: `.claude-plugin/marketplace.json`.
- Installable plugins: `plugins/<plugin-name>/`.
- Plugin manifest: `<plugin>/.claude-plugin/plugin.json`.
- Component directories sit beside the manifest: `skills/`, `agents/`, `hooks/`, and scripts/resources.

## Design expectations

- Give each maintained method or fact one owner.
- Do not create components for symmetry.
- Keep deterministic checks in scripts and semantic review in specialist Skills.
- Preserve source knowledge when consolidating components; record migrations in a map.
- Treat platform behavior as version-sensitive and verify against current Claude Code docs.

## Validate Better Harness

Run from the repository root:

```bash
python plugins/better-harness/scripts/inventory.py plugins/better-harness
python plugins/better-harness/scripts/inspect_harness.py plugins/better-harness
python plugins/better-harness/scripts/check_agent.py plugins/better-harness/agents
python plugins/better-harness/scripts/validate.py
python -m unittest discover -s plugins/better-harness/tests -v
```

For Hook configuration, when present:

```bash
python plugins/better-harness/scripts/validate_hooks_config.py path/to/hooks.json
```

When Claude Code CLI is installed, also run the current CLI plugin validator and test installation/loading in a clean test project. Static script success is not runtime validation.
