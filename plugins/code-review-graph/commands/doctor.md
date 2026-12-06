---
description: "CRG 一键诊断 —— 查 配置/注册/图谱/git hook/MCP 读取端 五项健康,指出缺哪步怎么修。"
argument-hint: "无参数，自动读当前项目配置"
allowed-tools: Bash(code-review-graph *) Bash(nexusops-plugins *) Bash(test *) Bash(ls *) TodoWrite
disable-model-invocation: true
---

# CRG 诊断

你正在帮用户诊断 code-review-graph 在当前项目的健康状态。本命令把"图谱为什么是空的/没更新"这种排查固化成五项检查,逐项给 通过/不通过 + 修复建议。

**进度跟踪**：开工先用 TodoWrite 按五项检查建任务清单,进入某项置 in_progress、查完即置 completed,让用户全程看得到进度。

**交互约定**：收尾按最优先的不通过项汇一句「下一步精确命令」（修复命令可直接粘贴）,全绿则说明无需动作。

> 图谱更新由 git post-commit hook 触发。诊断检查 git hook 是否装到各仓库,另含第⑤项 MCP 读取端(高频踩坑)。

## FAQ 速查(先看常见坑,再跑下面五项)

| 症状 | 根因 | 修法 |
|---|---|---|
| MCP 返回源码片段但 0 changed/impacted nodes | 调 MCP 工具没传 `repo_root`,MCP server 连工作区根空库 | 调 CRG MCP 工具显式传 `repo_root=<子仓库绝对路径>`(见⑤) |
| 传了 `repo_root` 仍 0 节点 | 该子仓库没 `build`(register≠build),或 MCP server 缓存旧连接 | `cd <仓> && code-review-graph build`,或重开 IDE 会话 |
| 图谱"空覆盖"(某仓查不到) | 该仓没 register 或没 build | 跑 `/code-review-graph:setup` 或对该仓 `register + build` |
| git hook 装了但图谱不更新 | hook 不可执行,或 CLI 不在 PATH,或没 commit(hook 只在 commit 触发) | `test -x <仓>/.git/hooks/post-commit`;`which code-review-graph`;手动 `code-review-graph update --repo <仓>` 刷未提交改动 |
| daemon 停了影响查询吗? | 不影响:查询读静态 DB 文件,daemon 只管写入 | 无需处理;本插件用 git hook 不依赖 daemon |

> 完整 FAQ 见插件 README §FAQ。本命令 五项检查覆盖以上所有根因。

## 检查项(逐项跑,输出 通过/不通过 + 详情)

## ① 项目配置是否就绪

```bash
nexusops-plugins config code_review_graph -f json
```

- 命令失败或分节缺失 → 不通过,让用户在 `project.yaml` 加 `nexusops.code_review_graph`（`enabled: true`；多仓再加 `repos`）。
- `enabled: true`?否 → 不通过,让用户改 true。
- `repos` 非空 → 多仓模式，`workspace_root` 缺省 = `project.yaml` 所在目录。
- `repos` 为空 → 单仓模式，`repo_root` 缺省 = `project.yaml` 所在目录。

输出配置摘要（模式 / 仓库数 / 各仓库路径）。

## ② 配置的子仓库是否都注册

`code-review-graph repos` 列出全局注册表。比对配置里的每个子仓库路径是否在注册表中。

- 在 → 通过
- 不在 → 不通过,这是"图谱空覆盖"最常见根因。建议:跑 `/code-review-graph:setup`,或对单个缺的 `code-review-graph register <path>`。

## ③ 每个已注册子仓库的图谱是否非空

对配置里每个子仓库:

```bash
code-review-graph status --repo <path>
```

判定:文件数 >0 且节点数 >0。

- 非空 → 通过,显示文件数/节点数/边数/语言 + `Last updated` 时间
- 空或 1 个无关文件 → 不通过,建议 `code-review-graph build --repo <path>`(首次建图,增量 update 建不了空图)
- `Last updated` 偏旧 → 警告,提示用户:git hook 触发的是 commit 时点,若近期没 commit 不会更新;可手动 `code-review-graph update --repo <path>` 刷新

## ④ git post-commit hook 是否装到各仓库

对配置里每个子仓库:

```bash
test -x <repo>/.git/hooks/post-commit && echo OK || echo MISSING
```

判定:post-commit 存在且可执行。

- 全装 → 通过,显示各仓库 hook 状态
- 有缺 → 不通过,建议:跑安装器 `bash "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/install-git-hooks.sh"` 一键补齐
- 存在但非本插件版本(内容不含 `code-review-graph update --skip-flows`)→ 警告,提示可能被其他工具覆盖,重跑安装器覆盖为本插件版本

## ⑤ MCP 读取端验证(高频踩坑,必检)

前三项查"写入端"(图谱建好没、hook 装没),本项查"读取端":MCP server 能否真查到已建的图谱。这是"CRG 返回源码片段但 0 changed/impacted nodes"的核心诊断点。

对配置里每个子仓库,调 MCP `list_graph_stats_tool` **显式传 `repo_root=<子仓库绝对路径>`**:

- 返回的 `files_count` / `total_nodes` 与 ③ 的 CLI `status` 一致 → 通过,MCP 读取端通
- 返回 0 节点(0 files / 0 nodes) → 不通过,**没传 `repo_root`**(MCP server 默认连工作区根的空库)。修法:调任何 CRG MCP 工具都必须传 `repo_root=<子仓库绝对路径>`,见项目 `AGENTS.md`/`CLAUDE.md` §MCP Tools 硬约束 + `code-review-graph-guide.md` §子仓库路径速查表
- 传了 `repo_root` 仍 0 节点 → 不通过,该子仓库没 build(回 ③ 修),或 MCP server 进程缓存旧连接(重开会话)

> 根因:CRG 2.3.6 的 `serve` 单 repo 绑定,`.mcp.json` 的 `cwd` 是工作区根,MCP 默认 `repo_root=.` 连根目录空库;各子仓库图谱建在 `<子仓库>/.code-review-graph/graph.db`,MCP 不读。不传 `repo_root` = 白调。

## 输出格式

**对用户怎么说**：先给一句结论（图谱健康 / 哪一项不健康），再给表格与详情，最后给可粘贴的修复命令；用户可见文本不出现内部代号（脚本内部字段、环境变量），需要指代时换成结果语言。

给一个表格:

| 检查项 | 状态 | 详情 |
|---|---|---|
| ① 配置就绪 | 通过/不通过 | ... |
| ② 子仓库已注册 | 通过/不通过 | 缺:xxx |
| ③ 图谱非空 | 通过/不通过 | 各仓库节点数 / Last updated |
| ④ git hook 已装 | 通过/不通过 | 缺:xxx |
| ⑤ MCP 读取端 | 通过/不通过 | 各仓库 MCP 查到的节点数(应与③一致) |

末尾给"下一步"建议:全绿则"CRG 健康,提交代码即自动更新图谱,调 MCP 记得传 repo_root";有不通过项则列出修复命令(优先建议 `/code-review-graph:setup` 一键修,或单独跑安装器补 hook;第⑤项不通过则提示调 MCP 工具传 repo_root)。

## 不要做

- 不要自动执行修复(诊断只读 + 给建议,用户确认后再修)。
- 不要 `unregister` 任何仓库。
- 不要 kill MCP serve 进程(MCP 工具传 `repo_root` 参数即可路由,无需重启 serve)。
