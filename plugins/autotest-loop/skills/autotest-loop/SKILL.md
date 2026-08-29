---
name: autotest-loop
description: >
  Methodology to drive automated test coverage using the local nexusops-jacoco CLI
  (report/analyze/suggest/store/diff loop, ROI-ranked补测). Use when the user wants
  coverage-driven test writing, AI 反哺补测, local .exec feedback loop, or autotest-loop.
  How to produce .exec → jacoco plugin skill jacoco. CLI flags → jacoco-cli.
  On first use in a repo, initialize .autotest-loop/ fully.
user-invocable: false
---

# autotest-loop

## 安装

```text
/plugin install jacoco@nexusops-plugins
/plugin install autotest-loop@nexusops-plugins
```

更新：`/plugin marketplace update` 后重启会话。  
**插件根解析（执行脚本前必做）**：本 SKILL.md 位于 `<插件根>/skills/autotest-loop/SKILL.md`，插件根即其**上两级目录**；jacoco 插件同 marketplace，通常在同级 `../jacoco`。执行前先解析（代入本 SKILL.md 的真实绝对路径，不猜安装缓存目录）：

```bash
AUTOTEST_LOOP_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
JACOCO_PLUGIN="$(cd "$AUTOTEST_LOOP_PLUGIN/../jacoco" 2>/dev/null && pwd)"   # cli-from-config.sh 自带同级探测,显式设 env 更稳
```

下文 `$AUTOTEST_LOOP_PLUGIN` / `$JACOCO_PLUGIN` 均指上述解析结果。

## First（初始化）

被测仓根若**没有**完整 `.autotest-loop/`，先脚手架（**不要只建空目录**）：

```bash
$AUTOTEST_LOOP_PLUGIN/bin/init-autotest-loop.sh <被测仓根>
```

应得到：

```text
.autotest-loop/
  README.md
  config.yaml      # 必填 exec / classfiles / label / db
  process.md
  rounds/README.md
  rounds/.gitkeep
  coverage.db      # store 后出现；gitignore
```

然后**立刻**改 `config.yaml`，钉死本仓相对路径（由当前仓自行填写，本 skill 不提供样例路径）。

读 [docs/autotest-loop.md](../../docs/autotest-loop.md) + [docs/project-dir.md](../../docs/project-dir.md)。  
如何挂 agent / 单元·运行时·jar·Docker 出 `.exec` → jacoco 插件 skill **`jacoco`**。  
CLI flags → **`jacoco-cli`**。

## CLI vs MCP

| | |
| --- | --- |
| **CLI（默认）** | 闭环只靠 `nexusops-jacoco` / `cli-from-config.sh` |
| **MCP** | 可选；不是前置条件 |

## One round

```text
1. 同源跑测 → 更新 config 指向的 exec/classes
2. cli-from-config.sh store
3. cli-from-config.sh archive analyze --top 10
4. cli-from-config.sh archive suggest --top 5
5. ROI 排队写自动化（翻源码看 linesMissed）
6. 再跑 → store → diff 验收
7. process.md 记一节；rounds/*.json 已归档
```

```bash
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh store
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh archive analyze --top 10
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh archive suggest --top 5
```

覆盖 label：`AUTOTEST_LOOP_LABEL=<id> … store`（`<id>` 自定）。

## Rules

- Tooling = **local CLI**（MCP 可选）  
- `suggest` 不写代码；翻源码看 `linesMissed`  
- 默认排除 mismatch；失配靠同源重测  
- 验收用 `diff` 类级 DELTA，勿只看全局%  
- 每轮至少 `archive analyze` + `archive suggest`（或等价 JSON 进 `rounds/`）  
- 本 skill **不**挂接任何具体仓、业务模块或样例路径  

## Not this plugin

平台推送 CLI、Job 绑定、凭证、dogfood 台账 → 各仓自有开发文档，不在本插件。
