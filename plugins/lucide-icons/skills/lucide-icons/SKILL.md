---
name: lucide-icons
description: "Search, download, and customize Lucide icons (1000+ SVG icons). Generates SVG files and typed React components with color/size/stroke-width customization. Use when the user needs icons in UI code — searching icon names, downloading SVG/React icon components, customizing icon color/size/stroke-width. Not for: projects whose icon system already exists (antd Icon / element-icons / project iconfont) — follow the existing source; one-off inline SVG tweaks; emoji used deliberately as text content.。"
allowed-tools: Bash(node *)
---

# Lucide Icons Skill

Search, download, and customize Lucide icons — a consistent stroke-based icon library with 1000+ icons.

## Invocation

This skill's CLI lives inside the plugin; invoke it with node (the `lucide` shorthand used throughout this document means this command):

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts/lucide.js" <command>
```

Before first use, install dependencies: `cd "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts" && npm install`. Optional offline support: `npm install lucide-static`.

## NEVER

- **NEVER mix icon systems in one project** — if the project already uses antd Icon / element-icons / its own iconfont, use that source; a second icon library forks the visual language and bloats the bundle.
- **NEVER hand-copy SVG paths when the package can generate the component** — generated React components carry typed props, aria handling, and stay regenerable; hand-copied `<svg>` drifts from the library.
- **NEVER hardcode colors when `currentColor` fits** — the default inherits from CSS; bake a literal color only when the design explicitly requires it.
- **NEVER use emojis as UI icons** — emoji rendering varies per platform and can't take stroke/size/color customization.

## Commands

```bash
# Search by name or keyword (fuzzy matching)
lucide search heart --limit 10

# Download as SVG + React component with customization
lucide download heart --format svg,react --output ./src/icons/
lucide download star --color "#ffd700" --size 32 --stroke-width 1.5

# Maintenance
lucide list --limit 50        # list all icons
lucide info heart             # icon details
lucide refresh                # force metadata cache update
```

`download` options: `-o/--output <dir>` (default: cwd) · `-f/--format svg|react|svg,react` (default `svg`) · `-c/--color <color>` · `-s/--size <px>` · `-w/--stroke-width <n>` · `--overwrite` · `--json`.

## SVG or React component?

- **React/TSX project** → `--format react`: emits a typed functional component (size/color/strokeWidth props, className/style, aria-label, onClick) — composes with the project's component tree.
- **Non-React context** (plain HTML, templates, other frameworks) → `--format svg`: 24x24 viewBox, stroke-based, `currentColor` so CSS controls appearance.

Color accepts any CSS value: named, hex, rgb(), hsl(), `var(--css-variable)` (use variables when the icon must follow a theme). Size and stroke-width are numbers (defaults 24 / 2).

## Data sources and caching

Data source fallback order: **lucide-static** (npm package — fastest, offline) → **GitHub Raw Content** (no rate limit, no auth) → **GitHub API** (fallback for listing). Icon metadata is cached in the skill's `cache/` directory (TTL 24h); `lucide refresh` forces an update.

Error handling: unknown icon suggests similar names; existing file prompts `--overwrite`; network failure falls back to cache or the local package.

## Troubleshooting

- **"Cannot find module"** → dependencies not installed; run the `npm install` under Invocation.
- **GitHub rate limiting** → install `lucide-static` for local icon access.
- **Outdated icon list** → `lucide refresh`.

Icons are fetched from the official [Lucide repository](https://github.com/lucide-icons/lucide).
