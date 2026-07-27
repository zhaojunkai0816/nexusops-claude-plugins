---
description: CRG 一键诊断 —— 查 daemon/配置/注册/图谱/watcher 五项健康,指出缺哪步怎么修
argument-hint: (无需参数,自动读当前项目配置)
allowed-tools: Bash(code-review-graph *)
---

# CRG 诊断

你正在帮用户诊断 code-review-graph 在当前项目的健康状态。本命令把"图谱为什么是空的"这种排查固化成五项检查,逐项给 ✅/❌ + 修复建议。

## 检查项(逐项跑,输出 ✅/❌ + 详情)

### ① daemon 是否运行

```bash
code-review-graph daemon status
```

**踩坑**:daemon status 退出码恒为 0,必须解析输出内容。判定标准:输出含 `^Daemon:\s+running`。

- ✅ running → 进 ②
- ❌ not running → 告诉用户:`code-review-graph daemon start`(SessionStart hook 本会自动拉,但可能没生效)

### ② 项目配置是否就绪

读当前项目 `.claude/code-review-graph.yaml`(纯 YAML)。逐项判:

- 文件存在?缺 → ❌ 给 multi 模式模板,让用户建。
- `enabled: true`?否 → ❌ 让用户改 true。
- `mode` 是 `single`/`multi` 之一?
- `multi` 模式:`workspace_root` 非空 + `repos` 列表非空?
- `single` 模式:`repo_root` 非空?

输出配置摘要(mode / workspace_root / repos 数量)。

### ③ 配置的子仓库是否都注册

`code-review-graph repos` 列出全局注册表。比对配置里的每个子仓库路径是否在注册表中。

- 在 → ✅
- 不在 → ❌ 这是"图谱空覆盖"最常见根因。建议:跑 `/crg-setup`,或对单个缺的 `code-review-graph register <path>`。

### ④ 每个已注册子仓库的图谱是否非空

对配置里每个子仓库(或注册表里属本项目的):

```bash
code-review-graph status --repo <path>
```

判定:文件数 >0 且节点数 >0。

- ✅ 非空 → 显示文件数/节点数/边数/语言
- ❌ 空或 1 个无关文件 → 建议 `code-review-graph build --repo <path>`(首次建图,增量 update 建不了空图)

### ⑤ daemon watcher 是否覆盖且 alive

`code-review-graph daemon status` 的 watcher 表里,比对配置的子仓库是否都在、状态是否 `alive`。

**踩坑**:`daemon add` 后 watcher 常显示 `dead`,需 `daemon stop && daemon start` 重启才拉起。

- 全 alive 且覆盖 → ✅
- 有 `dead` 或缺 → ❌ 建议 `code-review-graph daemon stop && daemon start`,再 `daemon status` 复查

## 输出格式

给一个表格:

| 检查项 | 状态 | 详情 |
|---|---|---|
| ① daemon 运行 | ✅/❌ | ... |
| ② 配置就绪 | ✅/❌ | ... |
| ③ 子仓库已注册 | ✅/❌ | 缺:xxx |
| ④ 图谱非空 | ✅/❌ | 各仓库节点数 |
| ⑤ watcher alive | ✅/❌ | dead:xxx |

末尾给"下一步"建议:全绿则"CRG 健康,可正常使用";有 ❌ 则列出修复命令(优先建议 `/crg-setup` 一键修)。

## 不要做

- 不要自动执行修复(诊断只读 + 给建议,用户确认后再修)。
- 不要 `unregister`/`daemon remove` 任何仓库。
- 不要 kill MCP serve 进程(MCP 工具传 `repo_root` 参数即可路由,无需重启 serve)。
