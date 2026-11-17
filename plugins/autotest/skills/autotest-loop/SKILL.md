---
name: autotest-loop
description: >
  覆盖率驱动的自动化补测闭环方法论：本地 nexusops-autotest-loop-cli CLI 的 store/analyze/suggest/diff
  循环、ROI 四区分级排队、.autotest-loop/ 工作区（config/rounds/台账）；三链驱动——单元轮（单测口径）/ 接口轮（真栈运行时合并口径）/
  UI 运行时轮（live 快照，采集件 nexusops-fe-coverage-agent）。
  当用户要「按覆盖率补测、补测闭环、AI 反哺补测、autotest-loop、驱动单元测试/接口测试补全、单测与接口测试边界、双口径、UI 运行时覆盖率
  实时拉取（live 轮）」，或提到 coverage.db、.autotest-loop、补测轮次时使用。产出 .exec（单元/运行时/jar/Docker 采集）→ jacoco:jacoco；
  前端运行时快照 → nexusops-fe-coverage-agent；CLI 命令细节 → autotest:autotest-loop-cli。首次进仓先初始化完整 .autotest-loop/。
  不要用于：agent/Maven 采集接入与 ratchet 门禁（jacoco:jacoco 管）、一次性查看覆盖率报告（autotest:autotest-loop-cli report 即可）、
  接口用例设计本身（autotest:pytest-api-autotest 管）、前端插桩构建配置（nexusops-fe-coverage-agent 仓管）。
user-invocable: false
---

# autotest-loop

覆盖率驱动的自动化补测闭环：看缺口 → 按优先级写/改自动化测试 → 再跑再量，循环。

## 脚本路径解析（执行脚本前必做）

插件 `bin/` 挂 PATH——CLI 本体（`nexusops-autotest-loop-cli`）裸命令即可（`cli-from-config.sh` 内部也已做 bin 优先解析）；**skill 脚本不在 PATH**，执行前先解析（代入本 SKILL.md 的真实绝对路径，不猜安装缓存目录），下文 `$AUTOTEST_PLUGIN` / `$LOOP_SCRIPTS` 均指解析结果：

```bash
AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
LOOP_SCRIPTS="$AUTOTEST_PLUGIN/skills/autotest-loop/scripts"
```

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
  coverage.db      # store 后出现；gitignore（CLI ≥2.5.0 裸调 CLI 缺省落全局
                   #   ~/.autotest-loop/coverage.db；闭环经 config.yaml db 恒钉工作区）
```

然后**立刻**改 `config.yaml`，钉死本仓相对路径（由当前仓自行填写，本 skill 不提供样例路径）。

细读 [references/methodology.md](references/methodology.md) + [references/project-dir.md](references/project-dir.md)。  
单元/接口测试分层判定 → [references/testing-layer-boundaries.md](references/testing-layer-boundaries.md)。  
如何挂 agent / 单元·运行时·jar·Docker 出 `.exec` → **`jacoco:jacoco`**。  
CLI flags → **`autotest:autotest-loop-cli`**。

## 三链驱动：单元轮 / 接口轮 / UI 运行时轮

loop 驱动三种测试轮型，**靠 label 前缀分账，勿混同一分析 label**（单元产物与长驻进程 dump 混账 = 台账污染）：

| 轮型 | label 前缀 | 覆盖率来源 | 回答的问题 | 补测动作 |
| --- | --- | --- | --- | --- |
| **单元轮** | `unit-<id>` | 各栈单测跑测产出（`mvn test` exec / vitest istanbul JSON） | 红了之后**定位有多快**（开发内环信号） | 按缺口补单测 |
| **接口轮** | `autotest-<id>` | 接口自动化真栈跑测 → 运行时覆盖 dump（容器 JVM agent） | 行为**是否已被上下层夹住**（质量信号） | 接口用例按 AC 扩充（→ `autotest:pytest-api-autotest`） |
| **UI 运行时轮** | `live-<id>` | 部署页人工操作/E2E 实时快照（采集件 **nexusops-fe-coverage-agent**：CDP 拉取 / 页内 beacon 上报，istanbul 快照） | 哪些代码**没被真实操作碰到**（缺口发现/死代码/回归圈定） | 缺口先归因再补：组件逻辑/hooks → `autotest:frontend-unit-test`；页面流程分支 → `autotest:playwright-ui-autotest` 的 [ui-case-design.md](../playwright-ui-autotest/references/ui-case-design.md) §五补场景；视觉呈现 → 截图/人工验收；无入口不可达 → 死代码候选入台账 |

- 三种轮型共用下方 One round 骨架，仅 exec 来源与 label 不同；缺口属于哪一层由**测试分层边界**定（→ [references/testing-layer-boundaries.md](references/testing-layer-boundaries.md)）。
- **合并口径高 ≠ 单测冗余**：接口流量合并口径说明行为被夹住，但接口红了要往下分层定位、跑一轮要起栈——单元口径的价值是内环反馈速度 + 审计出示 + 钉高价值分支。
- 同源硬约束不变：exec 与 classfiles 必须同一次构建（接口轮 = agent 与 classfiles 同源，store 校验 0 mismatch 才算同源成立）。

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
- `suggest` 是**弱信号**：枚举/常量 `<clinit>`、纯 DTO、生成代码不是测试任务——翻源码定性后再排队（四区分级见 methodology.md §4）  
- 迭代终止四选一：达目标线 / 边际成本超限 / 豁免清单确认 / suggest 弱信号枯竭——不恋战  
- label 用 canonical 四形态（`<链前缀>-<序号>` / `<主题>-<序号>` / `r<序号>` / 一次性主题对照），序号同项目内自增——详见 `autotest:autotest-loop-cli` SKILL.md「看板 / 项目维度 / 默认排除 / label 规范」节  
- 项目归属先定：首轮 store 即注册（`--project`，缺省 git 仓名推导）；unassigned 是独立分组，与项目轮互不可 diff  
- 默认排除 mismatch；失配靠同源重测
- store / diff 失败回退：store 报 mismatch 或校验不过 → 同一次构建重出 exec/classes 后同源重测再 store（不落脏账）；diff 拒绝（跨项目/跨源）→ 先核 label 归属与两轮同源性，不绕过防护强行对比  
- 验收用 `diff` 类级 DELTA，勿只看全局%  
- 每轮至少 `archive analyze` + `archive suggest`（或等价 JSON 进 `rounds/`）  
- 归档用全量 `--top`（如 `--top 9999`）——历史轮点可还原（覆盖率看板趋势/对比依赖）；ROI 优先级看 suggest `--top 5`  
- 风险排序增强：三库为必需依赖（探测命令见 `autotest:quality-metrics` 第一节），缺任一工具即停并引导安装，不降级继续。
- ROI 排队叠加 crapper `--changed` CRAP 分（覆盖率说「没测到」，CRAP 说「没测到**且复杂**」，按分降序）与 mutator 幸存者（断言薄弱→补断言非补覆盖）。
- 本 skill **不**挂接任何具体仓、业务模块或样例路径  
- **覆盖率轮次的全量跑测是采集口径**，不替代开发内环 Gate3——日常编码/返工仍只跑受影响集（全量触发条件见交付链的测试作用域纪律）。

## 插件分工

| Skill | 管什么 |
| --- | --- |
| `jacoco:jacoco` | 采集（跨插件）：单元 / 运行时 / jar / Docker 出 `.exec`；Maven HTML；ratchet |
| `autotest:autotest-loop-cli` | CLI / MCP 命令细节（report / store / analyze / suggest / diff / trend；双源：.exec + istanbul JSON） |
| `autotest:autotest-loop`（本 skill） | 循环、ROI、验收、`.autotest-loop/` 工作区 |
| `autotest:frontend-unit-test` | 前端组件/单元测试补测落码（组件逻辑、hooks、schema、覆盖率阈值）；UI 运行时轮的组件层缺口去向 |
| `autotest:quality-metrics` | 质量硬门 + 度量信号：crapper CRAP 风险排序 / mutator 变异幸存者 / dryer 重复检测（外置 CLI，三库必需） |
| nexusops-fe-coverage-agent（独立仓） | UI 运行时轮采集件（CDP 拉取器 / 页内 beacon reporter / collector 聚合，`live-` 前缀 istanbul 快照）；前端插桩构建配置 |

平台推送 CLI、Job 绑定、凭证、dogfood 台账 → 各仓自有开发文档，不在本插件。
