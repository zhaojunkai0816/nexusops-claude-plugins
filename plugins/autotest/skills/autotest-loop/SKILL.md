---
name: autotest-loop
description: "覆盖率驱动的自动化补测闭环方法论与本地覆盖率 CLI（单元/接口/UI 运行时三链）。当用户要「按覆盖率补测、补测闭环、跑覆盖率报告/缺口分析/suggest、store 覆盖率入台账、diff 验收、开驾驶舱看板、autotest-loop、驱动单元/接口测试补全、UI 运行时覆盖率 live 拉取」或提到 nexusops-autotest-loop-cli、coverage.db、.autotest-loop、补测轮次时使用。"
user-invocable: false
---

# autotest-loop

## 脚本路径解析（执行脚本前必做）

CLI 用裸命令 `nexusops-autotest-loop-cli`（前置检查见 First 节；`cli-from-config.sh` 内部自做插件 bin 优先解析）。skill 脚本不在 PATH，执行前按本 SKILL.md 真实绝对路径解析，不猜安装缓存目录：

```bash
AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
LOOP_SCRIPTS="$AUTOTEST_PLUGIN/skills/autotest-loop/scripts"
```

## First（前置检查与初始化）

CLI 前置检查不过就给安装指引，不静默跳过；需 JRE 8+（Java 核）：

```bash
nexusops-autotest-loop-cli --version        # 前置检查
npm i -g nexusops-autotest-loop-cli         # 安装（全局包，jar 随包分发，PATH 常驻）
```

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

配置真相源是项目根 `project.yaml`（团队共享）/ `project.local.yaml`（机器私有路径）的 `nexusops.autotest_loop` 分节，立刻配好钉死本仓相对路径（深合并、相对路径按项目根解析，由 CLI 统一读取，不在插件里解析 YAML）：

```yaml
nexusops:
  autotest_loop:
    enabled: true            # false 时参数全透传
    db: .autotest-loop/coverage.db
    label: unit-01
    exec: target/site/jacoco/jacoco.exec
    classfiles:
      - target/classes
    project: myapp           # 缺省按 git 仓名推导
    jar: /path/to/jar        # 机器私有覆盖，写 project.local.yaml
```

CLI 裸命令按此分节自动注入缺项（旧仓的 `.autotest-loop/config.yaml` + `cli-from-config.sh` 兼容保留）。jar 三级定位：`AUTOTEST_LOOP_BIN` > 分节 `jar` > 包内置 `jars/`。

db 解析链（所有带 `--db` 的命令共用）：`--db` 显式 > `$AUTOTEST_LOOP_DB` > 分节 db > cwd 既有 `.autotest-loop/coverage.db` > 全局缺省 `~/.autotest-loop/coverage.db`。`config` 子命令打印生效配置（排障入口）。

目录布局读 [references/project-dir.md](references/project-dir.md)。

如何挂 agent / 单元·运行时·jar·Docker 出 `.exec` → `jacoco:jacoco`。

## 三链驱动：单元轮 / 接口轮 / UI 运行时轮

loop 靠 label 前缀分账三种轮型，勿混同一分析 label（混账 = 台账污染）：

| 轮型 | label 前缀 | 覆盖率来源 | 回答的问题 | 补测动作 |
| --- | --- | --- | --- | --- |
| 单元轮 | `unit-<id>` | 各栈单测跑测产出 | 红了之后定位有多快（开发内环信号） | 按缺口补单测 |
| 接口轮 | `autotest-<id>` | 接口自动化真栈跑测 → 运行时 dump | 行为是否已被上下层夹住（质量信号） | 接口用例按 AC 扩充 |
| UI 运行时轮 | `live-<id>` | 部署页人工操作/E2E 实时快照 | 哪些代码没被真实操作碰到 | 缺口先归因再补 |

- 单元轮来源：`mvn test` exec / vitest istanbul JSON。
- 接口轮来源：容器 JVM agent，接口用例扩充走 `autotest:pytest-autotest`。
- UI 运行时轮来源：istanbul 快照，采集件 nexusops-fe-coverage-agent。
- UI 运行时轮用途：缺口发现、死代码候选、回归圈定。
- 三种轮型共用下方 One round 骨架，仅 exec 来源与 label 不同。
- 缺口属于哪一层由测试分层边界定。
- 判定见 [testing-layer-boundaries.md](references/testing-layer-boundaries.md)。

UI 运行时轮缺口先归因再补：

| 缺口归因 | 补测动作 |
| --- | --- |
| 组件逻辑 / hooks | `web:web-unit-test` |
| 页面流程分支 | `autotest:pytest-autotest` 的 ui.md 视图 |
| 视觉呈现 | 截图/人工验收 |
| 无入口不可达 | 死代码候选入台账 |

页面流程分支的用例设计读 `autotest:pytest-autotest` 的 `references/ui-case-design.md`「补 UI 场景」节。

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

## CLI 命令面（优先 `--format json`）

### 命令表

| Goal | CLI | MCP（可选） |
| --- | --- | --- |
| One-shot | `report <exec\|json> [--source-root]` | `report_coverage` |
| Dashboard | `nexusops-ui serve [--port 7319]` | — |
| Persist | `store`（或 `cli-from-config.sh store`） | `store_coverage` |
| Hotspots | `analyze --by-exec … --top 10` | `analyze_coverage` |
| Suggest | `suggest … --top 10 --format md\|json` | `suggest_tests` |
| Diff | `diff <before> <after>` | `diff_coverage` |
| Trend | `trend [--prefix] [--last N]` | `trend_coverage` |
| List / show | `history` / `show <label>` | `history_builds` / `show_coverage` |

### 示例

```bash
# Java：report / store（默认排除实体类）
nexusops-autotest-loop-cli report target/site/jacoco/jacoco.exec --classfiles target/classes --format json
nexusops-autotest-loop-cli store target/site/jacoco/jacoco.exec --classfiles target/classes --label unit-01 --project myapp

# 前端 istanbul JSON：report / store（无需 --classfiles）
nexusops-autotest-loop-cli report coverage/coverage-final.json --source-root . --format json
nexusops-autotest-loop-cli store coverage/coverage-final.json --source-root . --label live-01

# 分析 / 建议 / 对比 / 趋势 / 驾驶舱
nexusops-autotest-loop-cli analyze --by-exec target/site/jacoco/jacoco.exec --classfiles target/classes --top 10 --format json
nexusops-autotest-loop-cli suggest --by-exec target/site/jacoco/jacoco.exec --classfiles target/classes --top 10 --format md
nexusops-autotest-loop-cli diff unit-01 unit-02 --format json
nexusops-autotest-loop-cli trend --last 10 --format json
# 驾驶舱（项目级，TS 服务；经 @nexusops/plugins-ui 分发）
nexusops-ui serve --port 7319
```

### 全参数

```bash
report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]
report coverage-final.json [--source-root <dir>] [--format table|json|csv] [--min-rate 0..1]

store <exec> --classfiles <dir> --label <id> [--db <path>] [--project <name>] [--fail-on-existing]
store coverage-final.json [--source-root <dir>] --label <id> [--db <path>] [--project <name>] [--fail-on-existing]

history [--db <path>] [--prefix] [--pattern] [--last N] [--format json]
show <label> [--db <path>] [--format json] [--include-mismatch]

analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
analyze --label <id> --db <path> --top 10 --format json
suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md

diff <baseline> <new> [--db <path>] --format json
trend [--db <path>] [--prefix] [--pattern] [--last N] --format json
```

## Rules

### 闭环纪律

- Tooling = local CLI（MCP 可选）。
- `suggest` 是弱信号：枚举/常量 `<clinit>`、纯 DTO、生成代码不是测试任务，直接跳过。
- 其余 suggest 必须翻源码看 `linesMissed` 定性后再排队。
- 四区分级见 [references/methodology.md](references/methodology.md)「ROI」节。
- 迭代终止四选一：达目标线 / 边际成本超限 / 豁免清单确认 / suggest 弱信号枯竭，不恋战。
- 项目归属先定：首轮 store 即注册（`--project`，缺省 git 仓名推导）。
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

### CLI 判定与防护

- 禁基于 mismatch 补测，因为 mismatch 是 `.exec` 与 `classfiles` 不同源，补测消除不了，同源重测才解决。
- `report` 默认排除 mismatch，`--include-mismatch` 纳入。
- 禁反向读 `diff A B` 的 DELTA，因为 `diff A B` 是 A→B，正 DELTA 表示 B 覆盖率更高。
- 禁在两轮间改 `--source-root`，因为跨轮 diff 靠同一基准根对齐，换了根路径就对不上。
- `--source-root` 是路径规范化基准根，缺省调用方 cwd。
- HTML / ratchet / agent 挂载 → `jacoco:jacoco`。
- 可选直查台账：`sqlite3 .autotest-loop/coverage.db`。
- 输入格式自动识别（`.exec` 魔数 / JSON 首字符），歧义宁可报错。
- istanbul 输入给 `--classfiles` / `--exclude` → exit 1。
- exec 输入缺 `--classfiles` → exit 2。
- 跨源防护：`diff` 拒绝 java×web（exit 1）。
- `store` 同标识跨源覆盖拒绝（exit 1），同源幂等覆盖不变。
- `history` 表格带 SOURCE（JAVA / WEB）与 PROJECT 列，`show` stderr 提示 build project。
- istanbul 分支维度不入台账（行 / 语句 / 函数三维）。

### label 与项目维度

- label canonical 四形态，序号同项目内自增，新轮建议纯数字：
  - `<链前缀>-<序号>`：unit-01 / autotest-02 / live-14，闭环三链专属。
  - `<主题>-<序号>`：security-1。
  - `r<序号>`：r01，说不出主题的默认。
  - `<主题>`：before / after 一次性对照。
  - `autotest-r1` 旧形态容忍不提示。
- store 软提示：label 不合规范时 stderr 出 `[hint]` 结构化建议。
  - `unit-` / `autotest-` / `live-` 链前缀豁免，失败路径不提示，退出码与 stdout 不变。
- Java `.exec` 默认排除实体类，词表 [dto, vo, entity, po] 全段匹配，repository 不误伤。
- `--no-default-exclude` 关闭默认排除，store 全量入账。
- istanbul 输入不适用默认排除，传 `--no-default-exclude` 明确报错。
- unassigned 是保留字（拒绝作项目名）且为独立分组，unassigned 轮与项目轮 diff 互拒。
- 跨项目防护：diff 异项目（含一方 unassigned）→ exit 1 `cross-project diff not supported`。
- 驾驶舱 `nexusops-ui serve` 项目级只读（127.0.0.1，默认端口 7319），覆盖 coverage 模块。
- 项目=租户域 IA：首页跨项目总览逐项目卡片，绝不跨项目合并数字。
- 域内列表 / 明细 / 趋势，包路径过滤为纯呈现层，API 契约零改动。

## MCP（可选）

MCP 形态由 npm 全局包附带提供：`npm i -g nexusops-autotest-loop-cli` 后按包内 README 配置 report_coverage / store_coverage / analyze_coverage / suggest_tests / diff_coverage / trend_coverage / history_builds / show_coverage。闭环不依赖 MCP；相对路径相对 MCP 进程 cwd（指向被测仓根）。
