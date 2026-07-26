# CRG 自动更新插件（nexusops-plugins marketplace 第二个插件）

## 背景

nexusops 工作区现有 CRG hook（`.claude/hooks/crg-post-update.sh` + `crg-session-start.sh`）写死 8 个子仓库绝对路径，不可复用。做成插件，配置化"单仓库/多仓库"模式，跨项目可用。

## 目标 + 成功标准（前置断言）

**目标**：在 `nexusops-plugins` marketplace 加第二个插件 `crg-auto-update`，把 CRG 的 PostToolUse + SessionStart hook 插件化，用户通过 `.claude/crg-auto-update.local.md` 配置单/多仓库。

**成功标准（可验证）**：
1. 插件结构符合标准（`.claude-plugin/plugin.json` + `hooks/`）。
2. marketplace.json 加 crg-auto-update 项。
3. 配置文件支持 `mode: single|multi`，多仓库用 `repos`（子目录名）+ `workspace_root`。
4. 单仓库模式：编辑文件后对该仓库跑 incremental update。
5. 多仓库模式：按 file_path 前缀路由到对应子仓库（复用现有脚本的路由逻辑，但仓库列表从配置读）。
6. SessionStart hook 通用（自动拉起 daemon），无需配置。
7. 配置缺失或 disabled 时静默退出，不报错、不阻塞 Claude。
8. push 到远程 master + dev。

## 已确认的事实

- **配置机制**：`.claude/<plugin-name>.local.md`，YAML frontmatter，不进 git。脚本 sed/grep 解析（plugin-settings skill 标准模式）。
- **frontmatter 列表字段**：YAML 内联数组 `["a","b"]` 用 sed 解析脆。改用**多行 YAML 列表**格式（`repos:` 下 `- name`），或解析时把内联数组当字符串 split。实现细节脚本内处理。
- **现有脚本可参考**：nexusops 工作区 `.claude/hooks/crg-post-update.sh` 的路由逻辑（前缀匹配）+ `crg-session-start.sh` 的 daemon 自启逻辑（`grep -qE "^Daemon:\s+running"`）。
- **CRG 命令**：`code-review-graph` 在 PATH（`/Users/zhaojunkai/.local/bin/`），脚本直接调。
- **daemon 自启脚本通用**：SessionStart 不依赖仓库配置（daemon watch config 持久在 `~/.code-review-graph/`），无需参数化。

## 配置设计（.claude/crg-auto-update.local.md）

```markdown
---
enabled: true
mode: multi                              # single | multi
workspace_root: /Users/zhaojunkai/Code/nexusops   # multi 模式：repos 子目录的父路径
repos:                                    # multi 模式：子目录名列表（多行 YAML 列表）
  - nexusops-base
  - nexusops-devops-common
  - nexusops-devops-platform
repo_root: /path/to/single/repo           # single 模式：唯一仓库根路径
---

# CRG Auto Update 配置

多仓库模式：编辑文件按路径前缀匹配 repos 下的子目录，命中则 update 该子仓库。
单仓库模式：编辑文件直接 update repo_root。
配置文件不进 git（.local.md 约定）。
```

## 仓库结构（新增部分）

```
nexusops-plugins/
├── .claude-plugin/marketplace.json         # 加 crg-auto-update 项
└── plugins/
    ├── wechat-notify/                       # 已有
    └── crg-auto-update/                     # 新增
        ├── .claude-plugin/plugin.json
        ├── hooks/
        │   ├── hooks.json                   # PostToolUse + SessionStart
        │   └── scripts/
        │       ├── crg-post-update.sh       # 读配置 → 路由 update
        │       └── crg-session-start.sh     # daemon 自启（通用，无配置）
        └── README.md                         # 配置说明 + 安装
```

## 改动清单

### 1. 插件 `plugins/crg-auto-update/.claude-plugin/plugin.json`

```json
{
  "name": "crg-auto-update",
  "version": "0.1.0",
  "description": "code-review-graph 图谱自动更新：PostToolUse 按配置路由子仓库增量更新 + SessionStart 自启 daemon",
  "author": { "name": "zhaojunkai" }
}
```

### 2. 插件 `plugins/crg-auto-update/hooks/hooks.json`

```json
{
  "PostToolUse": [
    {
      "matcher": "Edit|Write",
      "hooks": [
        {
          "type": "command",
          "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/crg-post-update.sh",
          "timeout": 30
        }
      ]
    }
  ],
  "SessionStart": [
    {
      "matcher": "",
      "hooks": [
        {
          "type": "command",
          "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/crg-session-start.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

### 3. 脚本 `crg-post-update.sh`

逻辑（相对现有脚本的改动）：
1. 读 stdin（PostToolUse payload）。
2. **读配置** `.claude/crg-auto-update.local.md`（相对于 cwd，Claude 启动 cwd 是项目根）：
   - 不存在 → 静默 exit 0（未配置，不更新）。
   - `enabled: false` → 静默 exit 0。
   - 解析 `mode`、`workspace_root`、`repos`、`repo_root`。
3. 校验 tool_name 是 Edit|Write，取 file_path。
4. **单仓库模式**（mode: single）：直接 `update --repo <repo_root>`（file_path 不必匹配，single 只有一个仓库）。
   - 但更稳：仍校验 file_path 在 repo_root 下，不在则跳过（避免误更新）。
5. **多仓库模式**（mode: multi）：把 repos 子目录名 + workspace_root 拼成绝对路径前缀，按 file_path 前缀匹配，命中则 update 该子仓库（复用现有路由逻辑，仓库列表从配置读而非写死）。
6. 不命中 → 静默 exit 0（交给 daemon 兜底）。
7. `update --skip-flows --repo <matched>`，stderr 静默，`|| true` 兜底。

**YAML 列表解析**：repos 用多行格式（`repos:` 下 `- name`），脚本用 `awk '/^repos:/{f=1;next} f&&/^- /{gsub(/^- /,"");print}'` 提取列表。比内联数组稳。

### 4. 脚本 `crg-session-start.sh`

直接复用 nexusops 工作区现有版本（daemon 自启逻辑通用，无配置依赖）。`grep -qE "^Daemon:\s+running"` 判断 + `daemon start` 兜底。

### 5. 插件 `plugins/crg-auto-update/README.md`

说明：配置文件格式、单/多仓库模式、安装、与 wechat-notify 的关系（同 marketplace）。

### 6. marketplace.json 加项

`plugins[]` 加：
```json
{
  "name": "crg-auto-update",
  "source": "./plugins/crg-auto-update",
  "description": "code-review-graph 图谱自动更新：PostToolUse 按配置路由子仓库增量更新 + SessionStart 自启 daemon",
  "version": "0.1.0"
}
```

### 7. 启用配置 `~/.claude/settings.json`

`enabledPlugins` 加 `"crg-auto-update@nexusops-plugins": true`。

### 8. 项目配置 `.claude/crg-auto-update.local.md`（nexusops 工作区）

在 nexusops 工作区根建配置文件，mode: multi，repos 列 8 个子目录名，workspace_root 指向工作区根。**这个文件不进 git**（.local.md 约定，加 .gitignore）。

## 验证（Gate）

1. **JSON 合法性**：marketplace.json / plugin.json / hooks.json。
2. **脚本独立测试**：
   - 写配置文件 → 模拟 PostToolUse payload → 脚本路由到正确子仓库 update。
   - 删配置文件 → 静默 exit 0。
   - mode: single → 脚本对 repo_root update。
3. **YAML 解析**：多行 repos 列表正确解析成数组。
4. **daemon 自启**：复用现有验证（停 daemon → 跑脚本 → 自动起）。
5. **重启 Claude**：`/hooks` 看 crg-auto-update 的两个 hook 注册。

## 置信度自评

- **插件结构**：高 >90%（wechat-notify 已成功参照）。
- **配置 frontmatter 解析**：高（plugin-settings skill 标准模式 + 实例）。
- **多行 YAML 列表解析**：中——awk 提取比 sed 内联数组稳，但仍依赖格式严格。标记 ⚠ 待测试。
- **路由逻辑**：高（复用已验证的 nexusops 工作区脚本逻辑）。
- **daemon 自启**：高（已验证过）。

## 不做的事

- **不删 nexusops 工作区现有 CRG hook**：先做插件并验证，验证通过后用户再决定是否删工作区版本（避免双 hook 重复触发）。⚠ 标记：插件启用后，工作区 .claude/settings.json 的旧 CRG hook 要移除，否则两套都触发。
- **不把 daemon watch config 参数化**：daemon 的 8 仓库 watch 持久在 `~/.code-review-graph/`，SessionStart 只负责拉起 daemon，watch config 由用户单独 `daemon add` 配（一次性），不在插件配置范围。
- **不依赖未确认字段**。

## 提交规划

仓库内文件建完 → commit（中文 conventional-commits，无 AI 署名）→ 合 master → push master + dev。
