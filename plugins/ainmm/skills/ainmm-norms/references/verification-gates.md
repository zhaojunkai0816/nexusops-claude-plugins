# Verification Gates（验证门禁方法论）

把项目已有的验证手段显式映射到 AINMM 的 Gate0-6，让人与 AI 都清楚**「改完跑什么、什么算过」**。

## 术语与归属（先读）

- **语义名是契约，编号只是顺序索引**。插件里的方法论/执行内容用语义名、不写编号；编号只在本文件、各栈 gates reference 与 `agile-dev` 编排侧出现：提交前门禁（Gate0）、编译/类型（Gate1）、架构/约束（Gate2）、单元测试（Gate3）、集成/E2E（Gate4）、性能（Gate5）、AC 样例变异（Gate6）。
- **归属分层**：编号与判定口径只在本文件维护；各栈命令形态在对应栈插件的 gates reference；某类测试的执行方法论在域插件（接口/UI → `autotest`，性能 → `performance`，样例变异 → `autotest:test-design`）；项目真实命令在 `.claude/rules/verification-gates.md`；门序与放行策略在 `agile-dev` 编排侧。
- **单独使用域插件不需要上游 Gate 上下文**：域插件按自己的判定口径执行；只有编排侧按交付链决定跑哪些门、何时放行。

**本文件是方法论**（Gate 是什么、怎么判）。各栈的具体命令形态 / 通过标准 / 可视化验证见对应栈插件的 Gate reference：

- Java 后端 → `java:java-coding-style` 的 [`references/java-gates.md`](../../../../java/skills/java-coding-style/references/java-gates.md)
- Python/FastAPI 后端 → `python:python-quality-gates` 的 Gate 命令节 + [`references/pyproject-template.md`](../../../../python/skills/python-quality-gates/references/pyproject-template.md)
- React 前端 → `react:react-coding-method` 的 [`references/react-gates.md`](../../../../react/skills/react-coding-method/references/react-gates.md)
- Vue 前端 → `vue:vue-coding-method` 的 [`references/vue-gates.md`](../../../../vue/skills/vue-coding-method/references/vue-gates.md)

**项目填实版**（真实模块名/命令/覆盖率基线）由 `ainmm:initialize` 按检测到的栈 + 项目现状生成到项目规则（自动加载），编码时以项目版为准。

配合陷阱清单（各栈插件 pitfalls reference + [general.md](general.md)，项目侧填实为 `.claude/rules/known-bad-patterns.md`）：门禁报错时应能回答「违反了什么规则 + 为什么是问题 + 怎么修」。

## Gate 0 - 提交前门禁（pre-commit hook）

提交前自动校验，拦截不合规提交。由 git pre-commit hook 触发，无需手动跑。

**核心校验①（版本模块，选装）：普通提交禁带版本字段变更**——版本字段只由发版脚本改（方法见 `ainmm:ainmm-versioning` 的 versioning.md；发版提交 `--no-verify` 过）。门禁实现在 `nexusops-rules version check --mode freeze`（判定细节 `nexusops-rules explain version-freeze`），薄入口 `references/scripts/version-gate.sh`（`MODE=freeze`）。

**核心校验②（版本模块，选装；Java/Maven）：pom 版本一致性**——拦「bump 后跟全没有」（判定细节 `nexusops-rules explain version-pom-sync`）。门禁实现在 `nexusops-rules version check --pom-sync`，薄入口同上（`POM_SYNC=1`）。

**核心校验③（默认装）：commit 署名校验 + 溯源注入**——原生 AI 署名放行（溯源显示层），`signature-unknown-identity`（W 提醒）只对不在已知 AI 工具清单内的 `Co-Authored-By` 身份提醒确认（防编造人名）；`rules.provenance.enabled: true` 时同批注入 `Provenance-Session` 溯源键。挂 **commit-msg hook**（只有它拿得到 message 文件路径），脚本模板：[scripts/check-ai-signature.sh](scripts/check-ai-signature.sh)。

脚本模板项目侧复制到 `scripts/` 并接入（前端 husky 挂 `.husky/`；无 npm 仓库直装 `.git/hooks/`——追加一行转发、逻辑本体在版本化 scripts/，重克隆重接一次；check-ai-signature.sh 挂 commit-msg）。

- **①② 选装判定**：由命令按版本化交付信号判定选装（非版本化项目无此二校验），`.claude/rules/versioning.md` 填实方法见 `ainmm:ainmm-versioning`。
- **③ 默认装**：署名校验与版本无关（见 [scripts/check-ai-signature.sh](scripts/check-ai-signature.sh)）；溯源台账需另接 post-commit（脚本 `--post-commit` 形态），见脚本头接入说明。

| 校验项 | 触发条件 | 通过标准 |
| --- | --- | --- |
| lint + format（前端 / Python） | staged 含 `src/*.ts/tsx`（排除 test）或 `*.py` | eslint/prettier 零错（lint-staged）或 ruff format --check + ruff check 零错 |
| 版本字段冻结（版本模块，选装） | staged 含版本文件的修改 / 重命名（pom.xml/package.json/manifest.json；新建 / 删除 / 移动清单文件不算） | 普通提交不带版本字段变更（自身 `version` / `<revision>`）；发版提交 chore(release) 走 `--no-verify` |
| pom 版本一致性（版本模块，选装；Java） | staged 含任意 `pom.xml` | 子模块 `<parent><version>` == 父 pom 自身版本；`<properties><xxx.version>` == 对应模块自身版本（脚本见 `ainmm:ainmm-versioning`） |

## Gate 1 - 编译 / 类型

最低门槛：代码能编译通过、类型正确。各栈命令形态与通过标准见对应栈 Gate reference（Java → `java:java-coding-style` 的 `references/java-gates.md`；Python → `python:python-quality-gates`；前端 → 对应栈的 gates reference），项目填实版在 `.claude/rules/verification-gates.md`。

## Gate 2 — 架构 / 约束

分层/组织合规、无循环依赖、不违反陷阱清单。手段：code-review-graph `detect_changes` 风险打分 + `get_impact_radius` 爆炸半径 + 栈规范自检 + 踩坑逐条对照。各栈的具体检查项见栈 Gate reference。

## Gate 3 — 单元测试

相关单测全绿。**作用域默认只跑受影响集**：改动文件对应的测试 + 被改符号的调用方测试，**不是全量套件**。受影响集命令按栈见各栈 Gate reference，项目填实版在 `.claude/rules/verification-gates.md`。

全量只在以下触发条件跑，并在证据里写明：交付基线/发版/CI、跨模块公共契约变更、影响面无法判定、用户明确要求。**项目只给了全量命令时，命令形态照项目、作用域按本节自行限定**（按栈选受影响集参数），不因项目命令是全量就每次跑全量。

覆盖率要求（ratchet 不下降、改模型时迁移检查）随栈 Gate reference；返工只重跑失败 + 受影响用例，不整轮全量重跑。

## Gate 4 — 集成 / 端到端

需要后端服务在跑（按项目实际用 compose/启动脚本起全栈）。**若项目有网关，网关是唯一入口**：测试、调试、前端一律走网关端口，禁止直连后端服务端口（绕过网关 = 越权，可伪造可信头）。命令形态见 `autotest:pytest-api-autotest`；**作用域同样受影响优先**：接口按受影响用例/marker，UI 按受影响 spec；全量回归只在交付基线/公共契约/影响面不可判时跑，证据写触发条件。

## Gate 5 — 性能（条件门）

**触发条件**（满足任一即做，不是每次改代码都跑）：spec/需求有性能目标（P95/QPS/并发数/首屏指标）；改动命中热点路径（高频接口、大表查询、批量导入、首屏渲染、高频交互）。

最低门槛：

- 同一场景、同一环境、同一数据量可复现；结论必须带**环境 + 数据量 + 场景**三要素。
- 有目标：P95 ≤ 目标、错误率 < 1%、吞吐 ≥ 目标。
- 无目标：有基线且不比基线退化 > 10%；无基线先建基线，本次标「基线建立」，不宣告通过。
- 手段：接口/服务负载默认 **k6**（场景脚本进仓库、thresholds 超阈值退出码 99，CI 可直接判红）；通用场景、判定与基线见 `performance:performance-testing`。
  - 按验证面加载栈专项——Java 热点方法/JVM 取证 `java:java-performance-testing`（JMH / async-profiler / arthas）。
  - Python profiling/内存 `python:python-performance-testing`（cProfile / py-spy / tracemalloc）。
  - 前端指标 `web:web-performance-testing`（Lighthouse CI / bundle / Profiler）。
  - SQL 执行计划 `db:db-performance-testing`（EXPLAIN / 慢查询，在生产量级数据上测）。
- 不触发或项目无压测条件 → 交付证据中如实标「未做性能验证 + 原因」，不阻塞、不伪造数据。

## Gate 6 — AC 样例变异（条件门）

**触发条件**（满足任一即做，不是每次改代码都跑）：story 有非空业务规则表 / 字段约束表（`R<n>`）或状态机；涉及金额/计费/权限/审批流转；样例能表达为「输入 + 期望」的机器可核对对；story spec 有结果锚点。纯 UI 布局/视觉走查、文档/配置/基建、无业务规则的 CRUD 透传不触发。

最低门槛：

- 测试按 `AC_EXAMPLES_FILE` 表驱动；样例与 runner 作为版本化测试资产（`tests/mutation/examples/<specId>.json` + `tests/mutation/runner/test_ac_mutation.py`），不散落魔法值；变异作业独立于默认测试套件，可进 CI（PR 受影响 + 夜间全量，manifest 走 cache）。
- 变异只改样例单元格（布尔/整数/浮点/日期/时长/列表/字符串抖动），一次一格；有结果锚点时另做结果变异（码置坏/文件截断/读回旧值/回执拒绝）；runner 退出码 0 = 通过、1 = 失败、其他 = 基础设施错误。
- `PASS`：全部执行变异 killed 且无 error；`survived` 说明断言弱、测试没消费样例或没读原产物，返工补断言；`error` 修 runner/环境，修不了记 `SKIP(未验: 原因)`，不算 PASS。
- 分报变异覆盖率（有变异的锚点 / 应变异锚点）与变异检出率（被杀死 / 已执行），两个数不合并。
- 差分复用：examples 内容哈希 + 测试实现哈希；默认 hard 级，单 story ≤50 个变异，只跑受影响用例。
- 执行器：`nexusops-rules autotest ac-mutation`（CLI ≥ 5.1.0）；触发、schema 与 runner 契约见 `autotest:test-design` 的 `references/ac-example-mutation.md`。
- 不替代 Gate4/Gate5，也不替代源码质量度量（CRAP/变异/DRY 归 `autotest:quality-metrics`）。

## 默认改动后的最小验证集

- 纯后端：Gate0（pre-commit 自动）→ Gate1 → Gate2（`detect_changes` + 分层自检）→ 触及逻辑则 Gate3（受影响集，不全量）
- 纯前端：Gate0 → Gate1 → Gate2（图谱 + 组织自检）→ 涉及逻辑则 Gate3 → 涉及交互则可视化验证
- 跨端 / 接口变更：补 Gate4（受影响用例/marker/spec）
- 全量构建与全量测试属交付基线/发版/CI，不在每批内环与每次返工跑
- 命中性能触发条件：补 Gate5（按验证面取证，目标或基线 + 三要素证据）
- 命中 AC 样例变异触发条件：补 Gate6（表驱动 + runner，全 killed 且无 error 才算过；survived 返工补断言）
- 改项目 base（若有）：先 `install` base，再验依赖它的服务
