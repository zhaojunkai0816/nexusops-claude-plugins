---
name: test-design
description: "测试设计与变异门方法论：test-design.md 的结构（AC 层矩阵、结果锚点证据映射、交互面清单、字段三方对账、状态转移矩阵）、Gate6 样例值变异与结果变异、ac-examples schema、runner 契约、变异覆盖率与检出率。当用户要「产测试设计、设计测试方案、test-design、AC 层矩阵、字段三方对账、结果锚点、样例变异、结果变异、变异覆盖率、变异检出率、ac-examples、mutation runner」时使用。不用于：生产代码改动、AC/需求定义（归产品侧）、源码变异与 CRAP/DRY 度量（autotest:quality-metrics）、接口/UI 测试落码（autotest:pytest-api-autotest / autotest:playwright-ui-autotest）。"
user-invocable: false
---

# test-design —— 测试设计与变异门

编码前产测试设计、验收时做变异验证的方法论唯一真相源。本 skill 只做设计与判定，不落测试码、不改生产代码、不定 AC。

## 产物与落点

| 产物 | 落点 | 是否入库 |
| --- | --- | --- |
| `test-design.md` | `.claude/specs/<specId>/test-design.md` | 否（过程产物） |
| `ac-examples.json` | `tests/mutation/examples/<specId>.json` | 是（版本化测试资产） |
| 通用 runner | `tests/mutation/runner/test_ac_mutation.py` | 是 |
| 变异工作目录 | `.claude/specs/<specId>/mutation/` | 否（gitignore） |

## 输入与前置

- AC / 业务规则 `R<n>` / 字段约束表 / story 交付设计中的结果锚点。
- 项目既有测试结构与真实 Gate 命令：先 Grep / CRG 摸现状，不假设项目有某套。
- 核心 skill：`autotest:autotest-loop`（分层判据）、`autotest:pytest-api-autotest`（断言与接口用例）、`autotest:playwright-ui-autotest` 的 `references/ui-case-design.md`（视觉 AC / 交互面 / 字段三方）。涉字段校验加载 `field-contract-consistency.md`。

## test-design.md 结构

1. **AC 层矩阵**：每行 `AC ID | 层（API/UI/E2E/UNIT/非用户可见）| 断言意图 | 状态（planned/gap/manual/n-a）`。视觉/交互 AC 必须映射到可观察断言；无法自动化的显式 `manual`，不虚标 covered。
2. **结果锚点证据映射**：每行 `锚点 | 断言层 | 证据断言 | 原产物读取方式`。锚点来自 story 交付设计；无锚点写「无结果锚点」。
3. **交互面清单**：逐项 planned/gap/manual/n-a；项目有 UI 状态契约时消费契约，不另写一份状态表。
4. **字段三方对账**：前端规则 × 后端注解 × DB 约束，逐字段一行；每行业务依据 `R<n>`，无依据同样上抛。
5. **状态转移矩阵**：命中状态机/审批流时给出状态 × 合法转移 × 角色；每条状态与转移转成用例并回指状态 ID。
6. **文案断言**：错误提示 / Toast / 空态 / 浮层以项目文案逐字表为唯一期望源；无表先上抛，不自行改写。

## 设计流程

```text
1. 读 AC/R/字段约束/结果锚点，跑 nexusops-rules autotest ac 拿机器清单
2. 摸项目既有测试与结构（CRG tests_for / Grep），复用现状
3. 三路对账：AC 覆盖 | 接口校验约束 | 字段三方契约
4. 映射结果锚点 → 证据断言与断言层
5. 收口 test-design.md（六节齐全，逐行状态与断言意图）
6. 命中 Gate6 触发条件时同批产 ac-examples.json 与 runner 命令
7. 设计缺口 / 不可验 AC / 未定义交互态上抛，不带病进编码
```

## Gate6 变异门（条件门）

触发条件（满足任一）：

- story 有非空业务规则表或字段约束表 `R<n>`；
- 命中状态机 / 审批流 / 权限流转；
- 涉及金额、计费、价格、折扣、额度；
- story spec 有结果锚点。

不触发记 `SKIP(不触发: 理由)`：纯 UI 布局/视觉走查、纯文档/配置/基建、无业务规则的 CRUD 透传、全部展示链且已写「无结果锚点」。

两类变异：

- **样例值变异**：改 AC 样例的输入/期望值，验证断言接在样例数据上。
- **结果变异**：破坏产物本身（码置坏 / 文件截断 / 写后读回旧值 / 回执拒绝），验证测试真的读取并消费产物。

样例 schema、runner 契约、CLI 执行命令与等价变异处置见 [references/ac-example-mutation.md](references/ac-example-mutation.md)。要点：

- `mutation` 缺省 `value`；`mutation: result` 时 `anchor` 必填。
- 结果样例的 `closure_break` 基线为 `none`，破坏令牌由项目 runner 定义。
- runner 读 `AC_EXAMPLES_FILE` 执行当前 case；环境不可用返回非 0，全 skip 不算通过。
- 默认测试套件跑基线样例必须绿；变异作业独立 CI job。

判定与指标：

| 指标 | 定义 | 低值处置 |
| --- | --- | --- |
| 变异覆盖率 | 有结果变异的锚点 / 应做结果变异的锚点 | 设计缺口，回设计补样例，不得交付 |
| 变异检出率 | 被杀死变异 / 已执行变异（两类变异分列，等价变异豁免不计分母） | 断言弱或没读原产物，返工补断言 |

`PASS` = 两类变异全 killed 且无 error；`survived` 返工；`error` 修 runner/环境，修不了记 `SKIP(未验)`，不算 PASS。两个指标分开报，不合并成一个「通过率」。

## 验收模式

1. 有 `test-design.md` 时逐条对照：设计条目未落码 / 断言不到位 / 实现偏离设计；设计外新缺口单独列出，不重新枚举整套场景。
2. 无设计产物时做整体覆盖核对：逐条 AC 标覆盖/缺口/冗余，核对层级别错配（UI/E2E 型 AC 不得只被 API 用例覆盖）。
3. 有结果锚点时执行结果变异，分报覆盖率与检出率，survived 逐条给返工建议。
4. 业务链路覆盖矩阵：以用户旅程为一等单位，列 `业务链 | 需求 ID | 层 | 机检结论 | 缺口/备注`；每 story 有行，纯后端行为用 `非用户可见` 显式记账，不写测试路径/nodeid。

## 自查门

- 六节齐全，每行有状态 + 断言意图 + AC ID，无静默遗漏。
- 每条结果锚点有证据映射；无映射项已上抛。
- 字段三方对账逐行有业务依据；UI 负向与 API 直调负向成对。
- 视觉/交互 AC 逐条映射到可观察断言；manual 显式登记。
- 命中 Gate6 时样例已产：每 AC 有样例、每锚点有结果变异样例、值全为字符串、runner 命令已写明。
- 验收时两个变异指标已分报；survived/error 已处置；全覆盖不造、有缺口不瞒。

## 输出

- 设计模式：`test-design.md` 全文交调用方落盘；命中 Gate6 时另附 `ac-examples.json` 全文与 runner 命令。
- 验收模式：测试覆盖报告 markdown，含 AC 覆盖统计、结果锚点核验、Gate6 结果（两类变异分列 + 两个指标）、覆盖矩阵、待确认点与置信度。
- 返回时结论先行，再给证据（命令/路径）；不裸内部代号。

## 边界

- 不写生产代码、不写测试码、不定义或改 AC；补测落码归 `autotest` 的落码 skill。
- 源码变异（改算符/常量）与 CRAP/DRY 硬门归 `autotest:quality-metrics`；本 skill 只做测试资产变异。
- 结果锚点由设计侧产出；本 skill 负责映射与验证，不自行定义「什么算成功」。
