# 最小骨架模板

本文件给可复制的骨架，**由人按自己的组件库适配**，不是开箱即用的完整实现。每段只保留结构与关键分支，省去参数校验、日志、边界处理。

## 一、`package.json` 脚本

```json
{
  "name": "@scope/<lib>-cli",
  "type": "module",
  "bin": { "<lib>": "dist/index.js" },
  "files": ["dist", "data", "skills"],
  "scripts": {
    "build": "tsup",
    "dev": "tsup --watch",
    "test": "vitest run",
    "typecheck": "tsc --noEmit",
    "extract": "tsx scripts/extract.ts",
    "validate:data": "tsx scripts/validate-data.ts",
    "prepack": "npm run build && tsx scripts/compress-data.ts"
  },
  "engines": { "node": ">=20" }
}
```

## 二、`src/types.ts`

```ts
export interface PropData {
  name: string;
  type: string;
  default: string;
  description?: string;
  descriptionZh?: string;
  since?: string;
  deprecated?: boolean | string;
  required?: boolean;
}

export interface DemoData {
  name: string;
  title: string;
  titleZh?: string;
  description: string;
  descriptionZh?: string;
  code: string;
}

export interface TokenData {
  name: string;
  type: string;
  default?: string;
  description?: string;
  descriptionZh?: string;
}

export interface SemanticKey {
  key: string;
  description: string;
  descriptionZh?: string;
}

export interface ComponentData {
  name: string;
  nameZh?: string;
  since?: string;
  category: string;
  categoryZh?: string;
  description: string;
  descriptionZh?: string;
  whenToUse?: string;
  whenToUseZh?: string;
  props: PropData[];
  demos?: DemoData[];
  tokens?: TokenData[];
  semanticStructure?: SemanticKey[];
  faq?: { question: string; answer: string }[];
  subComponents?: string[];
  subComponentProps?: Record<string, PropData[]>;
  doc?: string;
  docZh?: string;
}

export interface MetadataStore {
  version: string;
  majorVersion: string;
  components: ComponentData[];
  globalTokens?: TokenData[];
  changelog?: ChangelogEntry[];
}

export interface ChangelogEntry {
  version: string;
  date: string;
  changes: { component: string; type: string; description: string }[];
}

export type OutputFormat = 'json' | 'text' | 'markdown';

export interface GlobalOptions {
  format: OutputFormat;
  version?: string;
  lang: 'en' | 'zh';
  detail: boolean;
}

export interface CLIError {
  error: true;
  code: string;
  message: string;
  suggestion?: string;
}

export function localize(en: string | undefined, zh: string | undefined, lang: string): string {
  return lang === 'zh' && zh ? zh : (en ?? '');
}
```

## 三、`src/data/version.ts`

```ts
import semver from 'semver';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export interface VersionInfo {
  version: string;
  majorVersion: string;
  source: 'flag' | 'node_modules' | 'package.json' | 'fallback';
}

export function detectVersion(flagVersion?: string): VersionInfo {
  if (flagVersion) {
    const parsed = semver.parse(flagVersion) ?? semver.coerce(flagVersion, { includePrerelease: true });
    if (parsed) return { version: parsed.version, majorVersion: `v${parsed.major}`, source: 'flag' };
  }

  const nm = join(process.cwd(), 'node_modules', '<lib>', 'package.json');
  if (existsSync(nm)) {
    const v = JSON.parse(readFileSync(nm, 'utf-8')).version;
    if (v) return { version: v, majorVersion: `v${v.split('.')[0]}`, source: 'node_modules' };
  }

  const pkg = join(process.cwd(), 'package.json');
  if (existsSync(pkg)) {
    const data = JSON.parse(readFileSync(pkg, 'utf-8'));
    const dep = data.dependencies?.['<lib>'] ?? data.devDependencies?.['<lib>'] ?? data.peerDependencies?.['<lib>'];
    const parsed = dep && (semver.parse(dep) ?? semver.coerce(dep, { includePrerelease: true }));
    if (parsed) return { version: parsed.version, majorVersion: `v${parsed.major}`, source: 'package.json' };
  }

  return { version: '<latest>', majorVersion: 'v<major>', source: 'fallback' };
}
```

`fallback` 不要写死常量——运行时探测打包数据里的最高 major（见 [data-contract.md](data-contract.md)）。

## 四、`src/data/loader.ts`

```ts
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { MetadataStore, ComponentData } from '../types.js';

const DATA_DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'data');

function readData(file: string): string {
  const gz = file + '.gz';
  return existsSync(gz) ? gunzipSync(readFileSync(gz)).toString('utf-8') : readFileSync(file, 'utf-8');
}

export function loadMetadata(majorVersion: string): MetadataStore {
  try {
    return JSON.parse(readData(join(DATA_DIR, `${majorVersion}.json`))) as MetadataStore;
  } catch {
    return { version: majorVersion, majorVersion, components: [] };
  }
}

export function findComponent(store: MetadataStore, name: string): ComponentData | undefined {
  return store.components.find((c) => c.name.toLowerCase() === name.toLowerCase());
}
```

版本快照解析、缓存、回填规则见 [data-contract.md](data-contract.md)。

## 五、`src/commands/info.ts`

```ts
import type { Command } from 'commander';
import type { GlobalOptions } from '../types.js';
import { detectVersion } from '../data/version.js';
import { loadMetadataForVersion, findComponent } from '../data/loader.js';
import { output } from '../output/formatter.js';
import { createError, printError } from '../output/error.js';

export function registerInfoCommand(program: Command): void {
  program.command('info <component>')
    .description('Query component API')
    .option('--detail', 'Include full detail')
    .action((component: string, cmdOpts: { detail?: boolean }) => {
      const opts = program.opts<GlobalOptions>();
      const { version } = detectVersion(opts.version);
      const store = loadMetadataForVersion(version);
      const comp = findComponent(store, component);
      if (!comp) {
        return printError(createError('COMPONENT_NOT_FOUND', `Component '${component}' not found`), opts.format);
      }
      output({ name: comp.name, props: comp.props }, opts.format);
    });
}
```

## 六、`scripts/extractors/props.ts`

```ts
import type { PropData } from '../../src/types.js';

export interface PropsResult {
  props: PropData[];
  subComponentProps: Record<string, PropData[]>;
}

export function extractProps(sourceDir: string, componentDir: string, componentName: string): PropsResult {
  // 1. 读组件文档/类型
  // 2. 定位 API section
  // 3. 解析表格或类型属性
  // 4. 分离主组件/子组件
  // 5. 清洗（转义竖线/HTML 实体/版本标记）
  return { props: [], subComponentProps: {} };
}
```

## 七、`src/mcp/tools.ts`

```ts
export const TOOL_DEFINITIONS = [
  {
    name: '<lib>_info',
    description: 'Get component API information including props, types, and default values.',
    inputSchema: {
      type: 'object',
      properties: {
        component: { type: 'string', description: 'Component name' },
        detail: { type: 'boolean', description: 'Include full detail' },
      },
      required: ['component'],
    },
    annotations: {
      title: 'Get Component Info',
      readOnlyHint: true,
      destructiveHint: false,
      idempotentHint: true,
      openWorldHint: false,
    },
  },
];

export function createToolHandler(ctx: { version: string; lang: string }) {
  return async (name: string, params: Record<string, unknown>) => {
    // switch name → 复用 commands 的业务函数 → 返回 { content: [{ type: 'text', text: JSON.stringify(data) }] }
  };
}
```

## 八、`setup` 配置合并

```ts
function mergeMcpConfig(existing: Record<string, unknown>, serverKey: 'mcpServers' | 'servers', entry: unknown) {
  const servers = (existing[serverKey] as Record<string, unknown>) ?? {};
  return { ...existing, [serverKey]: { ...servers, '<lib>': entry } };
}

const MANAGED_START = '<!-- <lib>-cli setup start -->';
const MANAGED_END = '<!-- <lib>-cli setup end -->';

function writeManagedBlock(file: string, body: string) {
  // 读到旧内容 → 替换 start/end 之间 → 没有块则追加 → 其他内容原样保留
}
```

客户端路径：

| 客户端 | MCP 文件 | server key | 指令文件 |
| --- | --- | --- | --- |
| Claude | `.mcp.json` | `mcpServers` | `CLAUDE.md` |
| Cursor | `.cursor/mcp.json` | `mcpServers` | `AGENTS.md` |
| VS Code | `.vscode/mcp.json` | `servers` | `AGENTS.md` |
| Codex | — | — | `AGENTS.md` |

## 九、`scripts/validate-data.ts` 接口

```ts
// 输入：data/*.json
// 输出：问题列表 + 退出码（0 无问题 / 1 有问题）
// 至少检查：
//   - versions.json 每条索引指向存在快照
//   - 有 API 文档但 props 为空
//   - type/default 尾部反斜杠
//   - HTML 实体 / markdown 转义残留
//   - 组件名重复
```

## 十、适配提示

- 把 `<lib>` / `<scope>` / `<latest>` 换成你的组件库信息。
- 骨架不含版本快照解析、缓存、回填、fuzzy match、分析命令——按 [data-contract.md](data-contract.md) / [command-surface.md](command-surface.md) 补。
- 先让 `list/info/doc/demo` 跑通，再加 token/semantic/changelog 与分析命令。
- 不要在模板里保留任何真实凭据/内部地址。
