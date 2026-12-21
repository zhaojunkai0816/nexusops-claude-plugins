# Contributing

- Keep the marketplace catalog at `.claude-plugin/marketplace.json`.
- Put each installable plugin under `plugins/<name>/`.
- Keep the plugin manifest inside `<plugin>/.claude-plugin/plugin.json`; component directories sit beside it.
- Prefer standard component directories and explicit references.
- Use scripts for deterministic checks; use specialist skills for semantic judgments.

Run from the repository root:

```bash
python plugins/better-harness/scripts/inventory.py
python plugins/better-harness/scripts/validate.py
python -m unittest discover -s plugins/better-harness/tests
```

When Claude Code is installed, also run `claude plugin validate .` and `claude plugin validate plugins/better-harness`.
