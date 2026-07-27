---
description: 首次接入 code-review-graph —— 读项目配置,对子仓库 register+build+daemon add,一键建图
argument-hint: (无需参数,自动读 .claude/code-review-graph.yaml)
allowed-tools: Bash(code-review-graph *) Bash(which *) Bash(sleep *)
---

# CRG 首次接入

你正在帮用户对一个新项目做 code-review-graph 首次接入。本命令把"手动三步"固化成一道流程,避免漏步导致图谱空覆盖。

## 前置事实(已踩坑,务必遵守)

1. `code-review-graph` CLI 在 PATH(`which code-review-graph` 可查),二进制通常在 `~/.local/bin/code-review-graph`。
2. **CLI 子命令与 MCP 工具名不一致**:CLI 是 `repos`(不是 `list-repos`),`build`/`update`/`status` 都用 `--repo <path>` 传仓库路径(不吃位置参数)。
3. **`daemon add` 后 watcher 状态是 `dead`**,必须 `daemon stop && daemon start` 重启 daemon 才能拉起新 watcher。README 说"pick up automatically"不准。
4. daemon 是**全机单例**,`register`/`daemon add` 是纯增量加法,不会动其他项目的已注册仓库。
5. 配置文件 `.claude/code-review-graph.yaml` 是纯 YAML(非 frontmatter),Python pyyaml 解析,不进 git。

## 执行流程

### ① 读配置

读当前项目 `.claude/code-review-graph.yaml`。若不存在 → 告诉用户先建配置(给 multi 模式模板),终止。

解析出:
- `enabled`(必须 true)
- `mode`(`single` 或 `multi`)
- `single` 模式:`repo_root`
- `multi` 模式:`workspace_root` + `repos` 列表(子目录名)

### ② 注册 + 建图 + 加监听

对 `multi` 模式的每个子仓库(或 `single` 的唯一仓库),路径拼成 `<workspace_root>/<repo_name>`:

```bash
# 1. 注册到全局注册表(纯增量,不动其他项目仓库)
code-review-graph register <path>

# 2. 全量构建图谱(Java 多模块可能 1-3 分钟,React/Python 几秒)
code-review-graph build --repo <path>

# 3. 加入 daemon 监听
code-review-graph daemon add <path>
```

逐仓库执行,每步看输出。`register` 成功输出 `Registered: <path>`;`build` 成功输出 `Full build: N files, M nodes, K edges`;`daemon add` 输出 `Added repository: <path>`。

### ③ 重启 daemon 拉起 watcher

全部加完后(踩坑 3):

```bash
code-review-graph daemon stop
sleep 2
code-review-graph daemon start
sleep 5
code-review-graph daemon status
```

### ④ 验证(必须全过才算接入成功)

并行验证四项:

1. **注册表**:`code-review-graph repos` 输出含本次接入的仓库路径。
2. **图谱非空**:`code-review-graph status --repo <path>` 对每个子仓库,文件数 >0、节点数 >0、语言正确(Java 仓库应有 java,React 应有 tsx/typescript)。
3. **daemon watcher alive**:`code-review-graph daemon status` 所有本次接入仓库状态为 `alive`(不是 `dead`)。
4. **MCP 工具可查**:调 MCP `list_graph_stats_tool` 传 `repo_root=<path>`,确认返回的 files_count 与 CLI `status` 一致(踩坑:MCP 不传 repo_root 会锁旧仓库上下文)。

### ⑤ 交付小结

给用户一个表:每个子仓库一行(路径 / 文件数 / 节点数 / 边数 / 语言),daemon 状态一行,总接入仓库数。说明自此编辑文件会自动增量更新,SessionStart 自动拉 daemon。

## 失败处理

- `register` 报已存在 → 跳过该仓库的 register,仍需 build + daemon add。
- `build` 报错 → 看是否 base 未装(Java 项目消费 nexusops-base 快照需先 `mvn install`),或仓库路径无源码。
- `daemon status` 显示 `dead` → 再 `daemon stop && daemon start` 一次(偶发)。
- MCP `list_graph_stats` 仍显示旧仓库 → 传 `repo_root` 参数绕过(serve 进程锁上下文,不必 kill)。

## 不要做

- 不要 `unregister` 或 `daemon remove` 任何已有仓库(会影响其他项目)。
- 不要改 `~/.code-review-graph/` 全局配置文件(用 CLI 命令改,不手编辑)。
- 不要在根目录 `git add`(test-ledger 根是 workspace repo,子仓库独立)。
