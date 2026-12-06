---
description: "首次接入 code-review-graph —— 读项目配置,对子仓库 register+build,装 git post-commit hook,一键建图。"
argument-hint: "无参数，自动读 project.yaml 的 nexusops.code_review_graph"
allowed-tools: Bash(code-review-graph *) Bash(nexusops-plugins *) Bash(which *) Bash(bash *) Bash(cp *) Bash(chmod *) Bash(python3 *) Bash(python *) Bash(py *) TodoWrite
disable-model-invocation: true
---

# CRG 首次接入

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

你正在帮用户对一个新项目做 code-review-graph 首次接入。本命令把"手动几步"固化成一道流程,避免漏步导致图谱空覆盖。

- **进度跟踪**：开工先用 TodoWrite 按执行流程各步建任务清单——进入某步置 in_progress、完成即置 completed（multi 模式逐仓库各一条）,让用户全程看得到进度。
- **交互约定**：收尾必给「下一步精确命令」——`/code-review-graph:doctor`（验证五项健康），multi 模式提示首 commit 触发增量更新,可直接粘贴 + 一行理由。
- **对用户怎么说**：先说结论（接入成功/失败、哪些仓库已建图、哪些跳过），再说可复核的证据（命令与输出片段），最后给下一步；用户可见文本不出现内部代号（脚本内部字段、环境变量），需要指代时换成结果语言。

## 前置事实(已踩坑,务必遵守)

1. `code-review-graph` CLI 在 PATH(`which code-review-graph` 可查),二进制通常在 `~/.local/bin/code-review-graph`。
2. **CLI 子命令与 MCP 工具名不一致**:CLI 是 `repos`(不是 `list-repos`),`build`/`update`/`status` 都用 `--repo <path>` 传仓库路径(不吃位置参数)。
3. **本插件用 git post-commit hook 触发图谱更新,不用 daemon**——提交哪个仓库就 update 哪个仓库(cwd 自动检测)。
4. `register` 是纯增量加法,不会动其他项目的已注册仓库。
5. 配置在项目根 `project.yaml` 的 `nexusops.code_review_graph` 分节，解析由 `nexusops-plugins` CLI 负责（深合并 `project.local.yaml`），本命令不直接读 YAML。

## 执行流程

## ① 读配置

```bash
nexusops-plugins config code_review_graph -f json
```

- 命令失败（分节不存在）→ 告诉用户在 `project.yaml` 加一节再重跑，终止：

```yaml
nexusops:
  code_review_graph:
    enabled: true
    repos: [<子仓库目录名>, ...]   # 单仓项目可省略，默认项目根
```

- `enabled` 不为 true → 让用户改 true，终止。
- 解析出：
  - `repos` 非空 → 多仓模式；`workspace_root` 缺省 = `project.yaml` 所在目录（即当前项目根）。
  - `repos` 为空 → 单仓模式；`repo_root` 缺省 = `project.yaml` 所在目录。

## ② 注册 + 建图

对多仓模式的每个子仓库（或单仓的唯一仓库根），多仓路径拼成 `<workspace_root>/<repo_name>`：

```bash
# 1. 注册到全局注册表(纯增量,不动其他项目仓库)
code-review-graph register <path>

# 2. 全量构建图谱(Java 多模块可能 1-3 分钟,React/Python 几秒)
code-review-graph build --repo <path>
```

逐仓库执行,每步看输出。`register` 成功输出 `Registered: <path>`;`build` 成功输出 `Full build: N files, M nodes, K edges`。

## ③ 装 git post-commit hook

建图后,装 git hook 让后续提交自动增量更新图谱:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/install-git-hooks.sh" --yes
```

安装器读 `project.yaml` 的 `nexusops.code_review_graph`（经 CLI）,列出将装的仓库清单(`--yes` 跳过交互确认,供 /code-review-graph:setup 非交互调用),把 `crg-git-post-commit.sh` 拷到每个配置仓库的 `.git/hooks/post-commit` 并赋可执行。幂等——已装的覆盖为最新版,只碰配置内仓库,不动其他项目。

> 手动跑安装器(不通过 /code-review-graph:setup)时去掉 `--yes`,会列清单等 y/n 确认后再装。

## ④ 权限白名单(subagent 免弹窗——缺这步 CRG 优先名存实亡)

写入端/读取端齐了还差最后一环:`mcp__code-review-graph__*` 默认走权限弹窗,主会话能人工点允许,**subagent(后台/并行)的权限提示无法交互确认会被拒**——agent 试一次被拒就回退 Grep/Read,图谱白建(历史实测:dev 链 developer 全走 Read 的根因之一)。用 python3 最小 merge 往项目 `.claude/settings.json` 的 `permissions.allow` 追加 `"mcp__code-review-graph"`(server 级一条放行全部图谱工具):

```bash
python3 - <<'EOF'
import json, pathlib
p = pathlib.Path('.claude/settings.json')
d = json.loads(p.read_text()) if p.exists() else {}
allow = d.setdefault('permissions', {}).setdefault('allow', [])
if 'mcp__code-review-graph' not in allow:
    allow.append('mcp__code-review-graph')
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print('added mcp__code-review-graph to permissions.allow')
else:
    print('already allowed')
EOF
```

幂等(已在 allow 里则跳过);settings.json 不存在则新建;`json.loads` 解析失败立即停、不覆盖原文件。项目若约定 settings.json 不进 git,同结构写 `settings.local.json`。

## ⑤ 验证(必须全过才算接入成功)

并行验证五项:

1. **注册表**:`code-review-graph repos` 输出含本次接入的仓库路径。
2. **图谱非空**:`code-review-graph status --repo <path>` 对每个子仓库,文件数 >0、节点数 >0、语言正确(Java 仓库应有 java,React 应有 tsx/typescript)。
3. **git hook 已装**:每个子仓库 `.git/hooks/post-commit` 存在且可执行。
4. **🔴 MCP 读取端可查(必检,高频踩坑)**:对每个子仓库,调 MCP `list_graph_stats_tool` **显式传 `repo_root=<子仓库绝对路径>`**,确认返回的 `files_count` 与第 2 项 CLI `status` 一致。

   - **踩坑**:不传 `repo_root` 时 MCP server 默认连工作区根的空库(`.mcp.json` 的 `cwd` 是工作区根,`serve` 单 repo 绑定),返回 0 节点——这是"CRG 返回源码片段但 0 changed/impacted nodes"的根因,不是插件 bug。
   - **硬约束**:此后调任何 CRG MCP 工具(`detect_changes`/`get_review_context`/`query_graph`/...)都必须传 `repo_root=<子仓库绝对路径>`,查哪个仓传哪个。路径速查见项目 `code-review-graph-guide.md` §子仓库路径速查表;规范见项目 `AGENTS.md`/`CLAUDE.md` §MCP Tools 硬约束 + `known-bad-patterns.md`「CRG MCP 工具不传 repo_root → 0 nodes」。
   - 传了 `repo_root` 仍 0 节点 → 该仓没 build(回第 2 项修);MCP server 缓存旧连接则重开会话。
5. **权限白名单**:项目 `.claude/settings.json` 的 `permissions.allow` 含 `"mcp__code-review-graph"`(缺了 subagent 调 CRG 必被拒,回第 ④ 步补)。

## ⑥ 交付小结

给用户一个表:每个子仓库一行(路径 / 文件数 / 节点数 / 边数 / 语言),git hook 状态一行,权限白名单状态一行,总接入仓库数。说明自此提交代码会自动增量更新该仓库图谱。

**末尾必须提醒用户(及后续 AI 会话)一条硬约束**:此后调任何 CRG MCP 工具都必须传 `repo_root=<子仓库绝对路径>`,否则 MCP server 连工作区根空库返回 0 节点。把项目 `code-review-graph-guide.md` §子仓库路径速查表的链接给用户。

## 失败处理

- `register` 报已存在 → 跳过该仓库的 register,仍需 build。
- `build` 报错 → 看是否 base 未装(Java 项目消费团队 base 快照需先 `mvn install`),或仓库路径无源码。
- 安装器报"非 git 仓库" → 该子目录不是独立 git repo,跳过(不装 hook)。
- MCP `list_graph_stats` 不传 `repo_root` 返 0 节点 → **必传 `repo_root=<子仓库绝对路径>`**(serve 进程锁工作区根上下文,传参路由即可,不必 kill);详见第 ④ 项踩坑说明。

## 不要做

- 不要 `unregister` 任何已有仓库(会影响其他项目)。
- 不要改 `~/.code-review-graph/` 全局配置文件(用 CLI 命令改,不手编辑)。
- 不要动配置外的仓库(其他项目共用注册表)。
