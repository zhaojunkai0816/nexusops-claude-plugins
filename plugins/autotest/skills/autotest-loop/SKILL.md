---
name: autotest-loop
description: "覆盖率驱动的自动化补测闭环方法论（单元/接口/UI 运行时三链）。当用户要「按覆盖率补测、补测闭环、AI 反哺补测、autotest-loop、驱动单元/接口测试补全、双口径、UI 运行时覆盖率 live 拉取」或提到 coverage.db、.autotest-loop、补测轮次时使用。"
user-invocable: false
---

# autotest-loop

## 脚本路径解析（执行脚本前必做）

CLI 本体 `nexusops-autotest-loop-cli` 挂插件 `bin/`，裸命令即可（`cli-from-config.sh` 内部也做 bin 优先解析）。skill 脚本不在 PATH，执行前按本 SKILL.md 真实绝对路径解析，不猜安装缓存目录：

```bash
AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
LOOP_SCRIPTS="$AUTOTEST_PLUGIN/skills/autotest-loop/scripts"
```

## First（初始化）

被测仓根无完整 `.autotest-loop/` 时先脚手架，不要只建空目录：

```bash
"$LOOP_SCRIPTS/init-autotest-loop.sh" <被测仓根>
```

应得到：

```text
.autotest-loop/
  README.md
  process.md
  rounds/README.md
  coverage.db      # store 后出现；gitignore（闭环 db 经 project.yaml 分节恒钉工作区，
                   #   不配置则 CLI 走 cwd 既有 → 全局缺省链）
```

立刻在项目根 `project.yaml`（团队共享）或 `project.local.yaml`（机器私有路径）配 `nexusops.autotest_loop` 分节，钉死本仓相对路径（由当前仓自行填写，本 skill 不提供样例路径）：

```yaml
nexusops:
  autotest_loop:
    db: .autotest-loop/coverage.db
    label: unit-01
    exec: target/site/jacoco/jacoco.exec
    classfiles:
      - target/classes
```

CLI 裸命令按此分节自动注入（旧仓的 `.autotest-loop/config.yaml` + `cli-from-config.sh` 兼容保留）。

目录布局读 [references/project-dir.md](references/project-dir.md)。

如何挂 agent / 单元·运行时·jar·Docker 出 `.exec` → `jacoco:jacoco`。

CLI flags → `autotest:autotest-loop-cli`。

## 三链驱动：单元轮 / 接口轮 / UI 运行时轮

loop 靠 label 前缀分账三种轮型，勿混同一分析 label（混账 = 台账污染）：

| 轮型 | label 前缀 | 覆盖率来源 | 回答的问题 | 补测动作 |
| --- | --- | --- | --- | --- |
| 单元轮 | `unit-<id>` | 各栈单测跑测产出 | 红了之后定位有多快（开发内环信号） | 按缺口补单测 |
| 接口轮 | `autotest-<id>` | 接口自动化真栈跑测 → 运行时 dump | 行为是否已被上下层夹住（质量信号） | 接口用例按 AC 扩充 |
| UI 运行时轮 | `live-<id>` | 部署页人工操作/E2E 实时快照 | 哪些代码没被真实操作碰到 | 缺口先归因再补 |

- 单元轮来源：`mvn test` exec / vitest istanbul JSON。
- 接口轮来源：容器 JVM agent，接口用例扩充走 `autotest:pytest-api-autotest`。
- UI 运行时轮来源：istanbul 快照，采集件 nexusops-fe-coverage-agent。
- UI 运行时轮用途：缺口发现、死代码候选、回归圈定。
- 三种轮型共用下方 One round 骨架，仅 exec 来源与 label 不同。
- 缺口属于哪一层由测试分层边界定。
- 判定见 [testing-layer-boundaries.md](references/testing-layer-boundaries.md)。

UI 运行时轮缺口先归因再补：

| 缺口归因 | 补测动作 |
| --- | --- |
| 组件逻辑 / hooks | `web:web-unit-test` |
| 页面流程分支 | `autotest:playwright-ui-autotest` |
| 视觉呈现 | 截图/人工验收 |
| 无入口不可达 | 死代码候选入台账 |

页面流程分支的用例设计读 [ui-case-design.md](../playwright-ui-autotest/references/ui-case-design.md)「补 UI 场景」节。

死代码候选纪律读 [references/methodology.md](references/methodology.md)「live 快照」节。

- 合并口径高 ≠ 单测冗余：接口流量说明行为被夹住，但接口红了要往下分层定位、跑一轮要起栈。
- 单元口径的价值在内环反馈速度、审计出示、钉高价值分支。
- 同源硬约束：exec 与 classfiles 必须同一次构建。
- 接口轮 agent 与 classfiles 同源，store 校验 0 mismatch 才算成立。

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

- Tooling = local CLI（MCP 可选）。
- `suggest` 是弱信号：枚举/常量 `<clinit>`、纯 DTO、生成代码不是测试任务，直接跳过。
- 其余 suggest 必须翻源码看 `linesMissed` 定性后再排队。
- 四区分级见 [references/methodology.md](references/methodology.md)「ROI」节。
- 迭代终止四选一：达目标线 / 边际成本超限 / 豁免清单确认 / suggest 弱信号枯竭，不恋战。
- label 用 canonical 四形态，序号同项目内自增。
- label 细则见 `autotest:autotest-loop-cli`「看板 / 项目维度 / 默认排除 / label 规范」节。
- 项目归属先定：首轮 store 即注册（`--project`，缺省 git 仓名推导）。
- unassigned 是独立分组，与项目轮互不可 diff。
- 默认排除 mismatch，失配靠同源重测。
- store 失败回退：报 mismatch 或校验不过 → 同一次构建重出 exec/classes 后同源重测再 store，不落脏账。
- diff 拒绝（跨项目/跨源）→ 先核 label 归属与两轮同源性，不绕过防护强行对比。
- 验收用 `diff` 类级 DELTA，勿只看全局%。
- 每批验收门读 [references/methodology.md](references/methodology.md)「验收门防退化」节。
- 每轮至少 `archive analyze` + `archive suggest`（或等价 JSON 进 `rounds/`）。
- 归档用全量 `--top`（如 `--top 9999`），历史轮点可还原（覆盖率看板趋势/对比依赖）。
- ROI 优先级看 suggest `--top 5`。
- 风险排序增强：三库为必需依赖，缺任一工具即停并引导安装，不降级继续。
- 三库探测命令见 `code-quality:quality-metrics`「安装布局」节。
- ROI 排队叠加 crapper `--changed` CRAP 分，按分降序。
- 覆盖率说「没测到」，CRAP 说「没测到且复杂」。
- mutator 幸存者 → 断言薄弱，补断言而非补覆盖。
- 本 skill 不挂接任何具体仓、业务模块或样例路径。
- 覆盖率轮次的全量跑测是采集口径，不替代开发内环单元测试。
- 日常编码/返工只跑受影响集（全量触发条件见交付链测试作用域纪律）。
