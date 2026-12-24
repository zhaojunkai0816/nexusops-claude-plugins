---
name: lucide-icons
description: "Search, download, and customize Lucide icons (1000+ SVG icons). Generates SVG files and typed React components with color/size/stroke-width customization. Use when the user needs icons in UI code: searching icon names, downloading SVG or React icon components, customizing icon color/size/stroke-width."
allowed-tools: Bash(node *)
---

# Lucide Icons

Search, download, and customize icons from Lucide, a consistent stroke-based library with 1000+ icons.

## Invocation

This skill's CLI lives inside the plugin; invoke it with node (the `lucide` shorthand used throughout this document means this command):

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts/lucide.js" <command>
```

Before first use, install dependencies: `cd "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts" && npm install`. Optional offline support: `npm install lucide-static`.

## Hard rules

- Reuse the project's existing icon source; a second library bloats the bundle.
- Generate components with the CLI instead of hand-copying SVG paths.
- Use `currentColor` so CSS drives appearance; bake a literal color only when required.
- Do not use emojis as UI icons; they cannot take stroke, size, or color.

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

## Choosing the output format

- React/TSX → `--format react`: typed component with size/color/strokeWidth props.
- Other stacks → `--format svg`: 24x24 viewBox, stroke-based, `currentColor`.

The React output also takes className/style, aria-label, and onClick, so it composes with the project's component tree. The SVG output lets CSS control appearance.

Color accepts any CSS value: named, hex, rgb(), hsl(), `var(--css-variable)`. Use variables when the icon must follow a theme. Size and stroke-width are numbers (defaults 24 / 2).

## Data sources and caching

Data source fallback order: `lucide-static` (npm package, fastest, offline) → GitHub Raw Content (no rate limit, no auth) → GitHub API (fallback for listing). Icon metadata is cached in the skill's `cache/` directory (TTL 24h); `lucide refresh` forces an update.

Error handling: unknown icon suggests similar names; existing file prompts `--overwrite`; network failure falls back to cache or the local package.

## Troubleshooting

- "Cannot find module" → run the npm install under Invocation.
- GitHub rate limiting → install `lucide-static` for local icon access.
- Outdated icon list → run `lucide refresh`.

Icons are fetched from the official [Lucide repository](https://github.com/lucide-icons/lucide).
