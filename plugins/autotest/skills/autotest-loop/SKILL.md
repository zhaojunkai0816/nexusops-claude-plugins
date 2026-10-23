---
name: autotest-loop
description: >
  覆盖率驱动的自动化补测闭环方法论（原 jacoco-autotest-loop）：本地 nexusops-autotest-loop-cli CLI 的 store/analyze/suggest/diff
  循环、ROI 排队补测、.autotest-loop/ 工作区（config/rounds/台账）。当用户要「按覆盖率补测、
  补测闭环、AI 反哺补测、autotest-loop」，或提到 coverage.db、.autotest-loop、补测轮次时使用。
  产出 .exec（单元/运行时/jar/Docker 采集）→ jacoco:jacoco；CLI 命令细节 → autotest:autotest-loop-cli。
  首次进仓先初始化完整 .autotest-loop/。不要用于：agent/Maven 采集接入与 ratchet 门禁（jacoco:jacoco 管）、
  一次性查看覆盖率报告（autotest:autotest-loop-cli report 即可）。
user-invocable: false
---

# autotest-loop

覆盖率驱动的自动化补测闭环：看缺口 → 按优先级写/改自动化测试 → 再跑再量，循环。

## 安装与插件根解析

```text
/plugin install autotest@nexusops-plugins
```

更新：`/plugin marketplace update` 后重启会话。  
**脚本路径解析（执行脚本前必做）**：脚本不在 PATH（插件 `bin/` 才上 PATH），执行前先解析（代入本 SKILL.md 的真实绝对路径，不猜安装缓存目录）；**CLI 本体（`nexusops-autotest-loop-cli`）裸命令即可**——插件启用即挂 PATH，`cli-from-config.sh` 内部也已做 bin 优先解析：

```bash
AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
LOOP_SCRIPTS="$AUTOTEST_PLUGIN/skills/autotest-loop/scripts"
```

下文 `$AUTOTEST_PLUGIN` / `$LOOP_SCRIPTS` 均指上述解析结果。

## First（初始化）

被测仓根若**没有**完整 `.autotest-loop/`，先脚手架（**不要只建空目录**）：

```bash
"$LOOP_SCRIPTS/init-autotest-loop.sh" <被测仓根>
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

细读 [references/methodology.md](references/methodology.md) + [references/project-dir.md](references/project-dir.md)。  
如何挂 agent / 单元·运行时·jar·Docker 出 `.exec` → **`jacoco:jacoco`**。  
CLI flags → **`autotest:autotest-loop-cli`**。

## CLI vs MCP

| | |
| --- | --- |
| **CLI（默认）** | 闭环只靠 `nexusops-autotest-loop-cli` / `cli-from-config.sh` |
| **MCP** | 可选；不是前置条件 |

## One round

```text
1. 同源跑测 → 更新 config 指向的 exec/classes
2. cli-from-config.sh store
3. cli-from-config.sh archive analyze --top 9999
4. cli-from-config.sh archive suggest --top 5
5. ROI 排队写自动化（翻源码看 linesMissed）
6. 再跑 → store → diff 验收
7. process.md 记一节；rounds/*.json 已归档
```

```bash
"$LOOP_SCRIPTS/cli-from-config.sh" store
"$LOOP_SCRIPTS/cli-from-config.sh" archive analyze --top 9999
"$LOOP_SCRIPTS/cli-from-config.sh" archive suggest --top 5
```

覆盖 label：`AUTOTEST_LOOP_LABEL=<id> … store`（`<id>` 自定）。

## Rules

- Tooling = **local CLI**（MCP 可选）  
- `suggest` 不写代码；翻源码看 `linesMissed`  
- 默认排除 mismatch；失配靠同源重测  
- 验收用 `diff` 类级 DELTA，勿只看全局%  
- 每轮至少 `archive analyze` + `archive suggest`（或等价 JSON 进 `rounds/`）  
- 归档用全量 `--top`（如 `--top 9999`）——历史轮点可还原（覆盖率看板趋势/对比依赖）；ROI 优先级看 suggest `--top 5`  
- 本 skill **不**挂接任何具体仓、业务模块或样例路径  

## 插件分工

| Skill | 管什么 |
| --- | --- |
| `jacoco:jacoco` | 采集（跨插件）：单元 / 运行时 / jar / Docker 出 `.exec`；Maven HTML；ratchet |
| `autotest:autotest-loop-cli` | CLI / MCP 命令细节（report / store / analyze / suggest / diff / trend） |
| `autotest:autotest-loop`（本 skill） | 循环、ROI、验收、`.autotest-loop/` 工作区 |

平台推送 CLI、Job 绑定、凭证、dogfood 台账 → 各仓自有开发文档，不在本插件。
