---
description: CRG 一键诊断 —— 查 配置/注册/图谱/git hook 四项健康,指出缺哪步怎么修
argument-hint: (无需参数,自动读当前项目配置)
allowed-tools: Bash(code-review-graph *) Bash(test *) Bash(ls *)
---

# CRG 诊断

你正在帮用户诊断 code-review-graph 在当前项目的健康状态。本命令把"图谱为什么是空的/没更新"这种排查固化成四项检查,逐项给 ✅/❌ + 修复建议。

> 本插件已停 daemon、改用 git post-commit hook 触发图谱更新。诊断项相应调整:不再查 daemon/watcher,改查 git hook 是否装到各仓库。

## 检查项(逐项跑,输出 ✅/❌ + 详情)

### ① 项目配置是否就绪

读当前项目 `.claude/code-review-graph.yaml`(纯 YAML)。逐项判:

- 文件存在?缺 → ❌ 给 multi 模式模板,让用户建。
- `enabled: true`?否 → ❌ 让用户改 true。
- `mode` 是 `single`/`multi` 之一?
- `multi` 模式:`workspace_root` 非空 + `repos` 列表非空?
- `single` 模式:`repo_root` 非空?

输出配置摘要(mode / workspace_root / repos 数量)。

### ② 配置的子仓库是否都注册

`code-review-graph repos` 列出全局注册表。比对配置里的每个子仓库路径是否在注册表中。

- 在 → ✅
- 不在 → ❌ 这是"图谱空覆盖"最常见根因。建议:跑 `/crg-setup`,或对单个缺的 `code-review-graph register <path>`。

### ③ 每个已注册子仓库的图谱是否非空

对配置里每个子仓库:

```bash
code-review-graph status --repo <path>
```

判定:文件数 >0 且节点数 >0。

- ✅ 非空 → 显示文件数/节点数/边数/语言 + `Last updated` 时间
- ❌ 空或 1 个无关文件 → 建议 `code-review-graph build --repo <path>`(首次建图,增量 update 建不了空图)
- ⚠️ `Last updated` 偏旧 → 提示用户:git hook 触发的是 commit 时点,若近期没 commit 不会更新;可手动 `code-review-graph update --repo <path>` 刷新

### ④ git post-commit hook 是否装到各仓库

对配置里每个子仓库:

```bash
test -x <repo>/.git/hooks/post-commit && echo OK || echo MISSING
```

判定:post-commit 存在且可执行。

- ✅ 全装 → 显示各仓库 hook 状态
- ❌ 有缺 → 建议:跑安装器 `bash <插件路径>/hooks/scripts/install-git-hooks.sh` 一键补齐
- ⚠️ 存在但非本插件版本(内容不含 `code-review-graph update --skip-flows`)→ 提示可能被其他工具覆盖,重跑安装器覆盖为本插件版本

## 输出格式

给一个表格:

| 检查项 | 状态 | 详情 |
|---|---|---|
| ① 配置就绪 | ✅/❌ | ... |
| ② 子仓库已注册 | ✅/❌ | 缺:xxx |
| ③ 图谱非空 | ✅/❌ | 各仓库节点数 / Last updated |
| ④ git hook 已装 | ✅/❌ | 缺:xxx |

末尾给"下一步"建议:全绿则"CRG 健康,提交代码即自动更新图谱";有 ❌ 则列出修复命令(优先建议 `/crg-setup` 一键修,或单独跑安装器补 hook)。

## 不要做

- 不要自动执行修复(诊断只读 + 给建议,用户确认后再修)。
- 不要 `unregister` 任何仓库。
- 不要 kill MCP serve 进程(MCP 工具传 `repo_root` 参数即可路由,无需重启 serve)。
- 不要去查/启 daemon(本插件已停 daemon,改用 git hook)。
