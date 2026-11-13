# 插件配置规范

> 插件可配置行为**全部项目级**，且**工具中立**：机器私有值统一放项目根 `project.local`（KEY=value，gitignore）+ `project.example`（入库模板）；MCP 放项目 `.mcp.json` / `.mcp.json.example`；复杂结构放工具名 YAML。**不建用户级自造配置文件**（`~/.claude/nexusops.*` 等），**不依赖某一家工具的 settings 注入**（`.claude/settings.local.json` / `.zcode` 只留给该工具自己的权限等设置）。都不用 frontmatter、不用 bash sed/awk 解析 YAML。

## 一、载体选型（全部项目级、跨工具）

| 场景 | 载体 | 解析方式 | 例子 |
| --- | --- | --- | --- |
| 机器私有值（绝对路径/署名/账号/连接信息/凭据） | `project.local`（gitignore）+ `project.example`（入库模板） | 纯 `KEY=value`；bash `source` / Python 逐行解析 | `MYSQL_HOST` · `MYSQL_PASSWORD` · `DOC_AUTHOR` |
| 团队共享的代码规范（无凭据/环境路径） | `.claude/<plugin>.yaml`（入 git）或 `.claude/settings.json` | Python pyyaml / 工具原生 | scoped css 的 `css_prefix` |
| MCP 配置（项目级、按需启用） | `.mcp.json`（本地，gitignore）/ `.mcp.json.example`（入库模板） | Claude Code / ZCode 均原生支持 | `code-review-graph` serve（command 用 `uvx`） |
| 仍自带 MCP/LSP 的插件凭据 | `plugin.json` `userConfig`（`sensitive: true` 进安全存储） | `${user_config.KEY}` / `CLAUDE_PLUGIN_OPTION_<KEY>` | 仅限插件确实自带 MCP/LSP server |

- **全部项目级**：不写 `~/.claude/nexusops.*` 之类用户级自造配置；用户级只保留 Claude Code 官方 `~/.claude/settings.json`（它自己的设置），插件不依赖它读机器私有值。
- **机器私有值唯一载体 = `project.local`**：纯 KEY=value，Claude Code / ZCode / Codex / 脚本都能直接读，**不依赖** `.claude/settings.local.json` 或 `.zcode` 的 env 注入。文件本体 gitignore，模板 `project.example` 入库。
- **Claude Code 的 `.claude/settings.local.json` 只放 Claude 自己的权限/MCP 批准**，插件不得把它当作机器私有值载体；ZCode 用自己的 `.zcode` 设置页，同理。
- **`.mcp.json` 不写绝对路径**：command 用标准命令（`uvx code-review-graph serve`），不写 wrapper、不写本机路径；GUI 应用 PATH 不包含 `~/.local/bin` 时，只改本机 `.mcp.json`（gitignore）为绝对路径，不提交。
- **凭据只放 `project.local`**（gitignore）；仅插件自带 MCP/LSP 时用 `userConfig`（安全存储）。**禁**自造第二个配置文件、**禁**凭据进 git。
- **复杂结构用 YAML**：项目根 `.claude/<plugin>.yaml`，文件名用工具名（`code-review-graph.yaml` / `react.yaml`），**不加 `nexusops-` 之类产品前缀**。
- **禁用 frontmatter**（`.local.md` + `---`）。

## 二、`project.local`（机器私有，不进 git）

### 文件格式

```bash
# project.local —— 机器私有，gitignore；同目录 project.example 是入库模板
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=<账号>
MYSQL_PASSWORD=<密码>
DOC_AUTHOR=<署名>
REPO_<仓库名大写>=/path/to/sibling-repo
```

- 本体 `project.local` 由 `.gitignore` 排除（`*.local` 或显式行）；模板 `project.example` 入库，只放 KEY + 空值/占位符。
- 值含空格时用单/双引号；`#` 开头为注释。KEY 用语义化大写名，**不加组织/品牌前缀**（`DOC_AUTHOR` / `DATABASE_URL` / `REPO_<仓库名大写>`）：`project.local` 是项目级单文件，不存在跨项目键名冲突。按服务/组件归属用限定词（`MYSQL_HOST`、`MYSQL_PASSWORD`），避免与通用环境变量（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）同名。

### 脚本读取（工具中立）

```bash
ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"   # ZCode 也注入 CLAUDE_PROJECT_DIR
ENV_FILE="$ROOT/project.local"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  . "$ENV_FILE" 2>/dev/null || true
  set +a
fi
mysql_host="${MYSQL_HOST:-localhost}"
[[ -z "${MYSQL_USER:-}" ]] && exit 0  # 缺失/空 → hook 静默退出
```

- 不假设任何工具把 `project.local` 注入 env——脚本自己 source；agent 也可在 Bash 里先 `source project.local` 再执行命令。
- 缺失/空 → hook 静默 `exit 0`；工具脚本（agent 主动调）如实报错退出，不适用 hook 静默红线。

## 三、`.mcp.json`（项目级，按需）

### 文件格式

```json
{
  "mcpServers": {
    "code-review-graph": {
      "command": "uvx",
      "args": ["code-review-graph", "serve"],
      "type": "stdio"
    }
  }
}
```

- command 用标准命令（`uvx`），不写绝对路径、不写 wrapper；Claude Code 与 ZCode 都按 PATH 解析。
- GUI 应用 PATH 不含 `~/.local/bin` 时，只改本机 `.mcp.json`（gitignore）为绝对路径，不提交。
- `.mcp.json.example` 入库；`.mcp.json` 本地生成并 gitignore；新增 server 必须同步 example。

## 四、YAML（复杂结构配置）

### 文件格式（`.claude/<plugin>.yaml`，项目根，按需入库）

```yaml
enabled: true
mode: multi
workspace_root: /path/to/workspace
repos:
  - repo-a
  - repo-b
repo_root: /path/to/repo
```

- 纯 YAML，无 `---` 包裹；列表用多行格式。
- 含凭据/环境路径 → gitignore；**代码规范类配置（如 `css_prefix`）随项目提交共享**。

### 脚本读取（Python pyyaml）

```bash
CONFIG_FILE=".claude/<plugin>.yaml"
[[ -f "$CONFIG_FILE" ]] || exit 0
PARSED=$(python3 -c "
import yaml, sys
try:
    c = yaml.safe_load(open('$CONFIG_FILE'))
except Exception:
    sys.exit(1)
if not c or c.get('enabled') is not True:
    sys.exit(1)
print(c.get('enabled', False)); print(c.get('mode', ''))
print(c.get('workspace_root', '') or ''); print(c.get('repo_root', '') or '')
for r in (c.get('repos') or []): print(r)
" 2>/dev/null) || exit 0
```

- **容错**：Python `try/except` 吞语法错 + `sys.exit(1)` → bash `|| exit 0` 静默退出。

## 五、必备字段与失败处理（硬约束）

- YAML 配置含 `enabled`：`true` 启用，缺省/`false` 脚本静默退出。
- `project.local` / `.mcp.json` 由用户按需创建，缺失不阻塞；hook 读不到配置静默 `exit 0`。
- YAML 语法错 → Python 异常被吞，静默 `exit 0`。
- 凭据缺失 → hook 静默 `exit 0`；工具脚本如实报错并给排查方向。
- **不报错、不弹 stderr、不阻塞 Claude**（hook）；工具脚本失败如实报。

## 六、前置依赖

- `project.local`：bash 内置 `source`，无外部依赖。
- YAML：`python3` + `pyyaml`（`pip install pyyaml`），README 注明。

## 红线

- **禁**用户级自造配置文件（`~/.claude/nexusops.*` 等）；用户级只用官方 settings。
- **禁**插件依赖某一家工具的 settings 注入（`.claude/settings.local.json` / `.zcode`）读机器私有值——统一走 `project.local`。
- **禁**凭据进插件 git 仓库或项目 tracked 文件（放 `project.local`，gitignore；占位符写文档）。
- **禁**复杂配置用 bash sed/awk 解析 YAML（用 Python pyyaml）。
- **禁**配置用 frontmatter（`.local.md` + `---`）。
- **禁**含凭据/环境路径的配置进 git；**代码规范类配置**随项目提交共享。
- **禁**committed `.mcp.json` 写绝对路径/明文 token（用标准命令 `uvx` + `project.local`）。
- **禁**脚本因配置缺失/格式错报错或阻塞 Claude（hook 静默 `exit 0`；标准缺失在 lint 层 fail-closed 提示）。

## Checklist（写可配置插件时）

- [ ] 全部项目级且工具中立：机器私有 `project.local`、MCP `.mcp.json(.example)`、复杂结构工具名 YAML。
- [ ] 机器私有值只放 `project.local`；模板 `project.example` 入库，本体 gitignore。
- [ ] 脚本自己 `source project.local`，不假设 Claude/ZCode 注入 env；`.mcp.json` 用标准命令，不写绝对路径。
- [ ] Claude `.claude/settings.local.json` 只放 Claude 自己的权限/MCP 批准，不作插件依赖。
- [ ] 凭据只放 `project.local`（或自带 MCP/LSP 的 `userConfig`），不进 git、文档占位符。
- [ ] `.gitignore` 排除 `project.local`、`.mcp.json`、含凭据的 YAML；代码规范类配置提交共享。
- [ ] YAML 含 `enabled`，缺省/`false` 静默退出；Python 解析 `try/except` 容错。
- [ ] README 写清载体格式 + 字段语义 + 依赖（pyyaml）。
