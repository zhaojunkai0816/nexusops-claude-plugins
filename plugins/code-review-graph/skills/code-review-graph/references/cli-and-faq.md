# CLI 命令参考 + FAQ

CLI 与 MCP 读同一个图谱 DB。agent 日常用 MCP；CLI 用于**建图维护、人看面板、脚本化查询**。子命令全量选项 `code-review-graph <command> --help`。

## CLI 按用途分组

### 建图与更新（写入端）

```bash
code-review-graph build                       # 全量首建（空库必须用它，update 建不了空图）
code-review-graph build --skip-flows          # 只解析+签名+FTS（快）
code-review-graph build --skip-postprocess    # 裸解析（后处理留给 postprocess）
code-review-graph update                      # 增量更新（从上次构建 commit diff；基线缺失回落全量）
code-review-graph update --base origin/main   # 指定基线
code-review-graph update --brief [--verify]   # 增量 + 风险面板（--verify 用 tiktoken 交叉核 token 数）
code-review-graph postprocess                 # 重跑流/社区/FTS（hook 只更签名+FTS，要流数据时跑）
code-review-graph forget <path> [--dry-run]   # 把文件从图里删掉（免全量重建，自动修引用/流/索引）
code-review-graph embed --provider local      # 算向量嵌入（语义搜索）
```

### 状态与检查

```bash
code-review-graph status [--json]             # 图谱统计（无图 exit 1，不建库）
code-review-graph repos                       # 全局注册表
code-review-graph register <path> [--alias N] # 注册仓库（纯增量，不动别家）
code-review-graph unregister <path|alias>     # 移出注册表
```

### 分析（人看 / 脚本）

```bash
code-review-graph detect-changes [--base REF] [--brief] [--churn]   # 风险面板（只读，~1s）
code-review-graph dead-code [--kind Function] [--path SUBSTR] [--json]
code-review-graph query callers_of <target>             # 其余 pattern 同 MCP query_graph_tool
code-review-graph impact [--files F ...] [--depth N]
code-review-graph search <query> [--kind Function] [--limit N]
code-review-graph flows [--sort criticality] [--kind KIND]
code-review-graph flow --id ID | --name NAME [--source]
code-review-graph communities [--sort size] / community --id ID [--members]
code-review-graph architecture [--detail-level minimal|standard]
code-review-graph large-functions [--min-lines N] [--path SUBSTR]
code-review-graph refactor rename --old-name A --new-name B
code-review-graph refactor dead_code [--kind Function] / suggest
```

**detect-changes --brief vs update --brief**：前者**只读**（图已新时用，快 ~1s）；后者先增量重解析再出同款面板（rebase/大改集/怀疑图旧时用）。

### 可视化与 wiki

```bash
code-review-graph visualize                       # 交互式 D3 HTML（graph.html，可发人）
code-review-graph visualize --seed-symbol login [--depth 3]   # 画邻域而非全仓（大仓友好）
code-review-graph visualize --seed-changed        # 画本次审查涉及的文件邻域
code-review-graph visualize --path-from A --path-to B         # 高亮最短路径
code-review-graph visualize --format graphml|json|cypher|obsidian|svg
code-review-graph wiki                            # 按社区生成 markdown wiki
```

### 不用的（团队约定）

```bash
code-review-graph install / init      # ❌ 不跑——写 PostToolUse/SessionStart hooks + 4 英文 skill + pre-commit hook，与我们机制重复（存量清理见 FAQ Q5）
code-review-graph daemon ...          # ❌ 不用——写入端已由 git post-commit hook 覆盖
code-review-graph watch               # ❌ 不用——同上
code-review-graph serve [--http] [--tools ...]   # MCP server 本体；项目侧 .mcp.json 配置，agent 不手动起
```

## FAQ

### Q1: MCP 返回源码片段但 0 changed/impacted nodes？

**没传 `repo_root`。** serve 绑 `.mcp.json` 的 cwd（多仓工作区=工作区根），默认连根空库；源码片段来自 git diff（不依赖图谱）所以有，节点查询落空所以 0。修法：任何工具显式传 `repo_root=<仓库绝对路径>`。例外：`cross_repo_search_tool`/`list_repos_tool` 不需要。

### Q2: 传了 repo_root 仍 0 节点？

按序排查：① 该仓没 build——`register` 只写注册表不建图，跑 `build --repo <path>`；② MCP server 缓存旧连接——重开会话/重载 MCP；③ 路径写错——确认 `<path>/.code-review-graph/graph.db` 存在且 >0 字节。一键诊断跑 `/code-review-graph:doctor`。

### Q3: build vs update？图谱数据在哪？删了怎样？

`build` 全量（首建/图坏了重建），`update` 增量（日常刷新；基线缺失自动回落全量）。图谱在各仓 `<repo>/.code-review-graph/graph.db`（SQLite）；`~/.code-review-graph/` 只放注册表/守护配置，**不存图谱**。删 graph.db = 该仓图谱丢，重新 build 即可，不影响源码与他仓。

### Q4: 图谱没算上我刚写的（未提交）代码？

图谱只含**已提交**改动（团队体系靠 git post-commit hook 更新）。查图前想反映未提交改动：`update --repo <path>` 或 MCP `build_or_update_graph_tool`。注意 `update`/`detect-changes` 需要 git 仓库。

### Q5: 项目跑过上游 `code-review-graph install`，怎么清理？

`install` 写了 4 样：`.mcp.json` 条目（保留，检查 command 是绝对路径）；`.claude/settings.json` 的 PostToolUse/SessionStart hooks（**建议移除**——与 git post-commit 双机制重复 update，SessionStart 每次开会对全仓跑 status）；`.claude/skills/` 4 个英文 skill（explore-codebase/review-changes/debug-issue/refactor-safely，**可删**——本插件手册 skill 是超集）；git pre-commit hook 带 `# >>> code-review-graph pre-commit hook >>>` 标记块（可删）。一键：`code-review-graph uninstall --platform claude-code`（2.3.8+，只解绑该平台配置、保留图谱数据与其他平台），再补跑我们的 hook 安装（`hooks/scripts/install-git-hooks.sh`，见插件 README「安装」节）。

### Q6: daemon status 显示不对 / 想确认 daemon 状态？

团队不用 daemon。若临时检查：**`daemon status` 退出码恒 0**，且 `not running` 含 `running` 子串——判定必须 `grep -qE "^Daemon:\s+running"`，不能只 grep `running` 或看退出码（历史踩坑）。

### Q7: `Warning: N file(s) failed to parse`？

部分文件解析失败，**旧图行保留**（不是数据丢了），summary 点名文件。偶发语法边缘或生成代码；持续出现查 TROUBLESHOOTING（`get_docs_section_tool(section_name="troubleshooting")`）。

### Q8: 图谱怎么变旧了 / 想重置？

怀疑过期：`update --brief` 先增量看面板；图彻底不对（大重构/历史改写）：`build --repo <path>` 全量重建。**2.3.9 起关键词搜索重建**——从 ≤2.3.8 升级后 FTS 召回异常时全量 build 一次（迁移 v10）。

### Q9: 语义搜索不生效？

`semantic_search_nodes_tool` 无匹配嵌入时自动回落关键词模式（不报错）。要语义：先 `embed --provider local`（需 `pip install "code-review-graph[embeddings]"`）或云厂商（openai/google/minimax/voyage，走环境变量，默认有外发警告，`CRG_ACCEPT_CLOUD_EMBEDDINGS=1` 确认）。换 provider/model 不迁移旧向量，需重嵌。

### Q10: 哪些语言能解析？怎么排除文件？

30+ 语言：Python/JS/TS(TSX)/Java/Go/Rust/C(C++)/C#/Kotlin/Swift/Ruby/PHP/Scala/Dart/Vue/Svelte/Astro/Jupyter 等（无扩展名脚本按 shebang 识别）。git 仓按 `git ls-files` 取文件（gitignore 自动跳过）；排除已跟踪文件建 `.code-review-graphignore`（gitignore 语法）。默认已忽略 node_modules/dist/build/target/.next 等。

### Q11: 版本差异注意？

本手册按 **2.3.9** 写。分页参数（`max_results`/`max_flows`/`max_steps`/`max_files` 等）、`resolution`、`cross_repo_search` 的 `repos`、build/postprocess 的 embedding 刷新参数为 **2.3.8+**；旧版传未知参数可能报错——先 `code-review-graph --version` 对齐，或工具报参数错就降级去掉可选参数重试。
