# 01 · 产品定位与总体架构

> 对应源码：[README.md](../docs/references/claude-plugins-official/plugins/code-modernization/README.md)、[plugin.json](../docs/references/claude-plugins-official/plugins/code-modernization/.claude-plugin/plugin.json)、[hooks/register.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/register.ts)

---

## 1. 它解决的不是「写新代码」，而是「证明新代码没坏」

现代化项目最常见的失败模式：

| 失败模式 | 典型表现 | 官方插件的对策 |
|---|---|---|
| 静默行为漂移 | 新代码通过了人写的测试，但在没人想到的输入上不同 | 新旧同输入逐字节比对 + ≥10 个发明输入 + 比较器自检 |
| 模型自称验证过 | 报告写「全部通过」，但没有可审计的证据文件 | 判决由脚本从 JUnit XML / 对比文件 / git 状态重算 |
| 规则是幻觉 | 抽出来的业务规则引用了不存在的代码行 | 每条规则一个裁判 agent 读引用区间；P0 再双审 |
| 大范围并行后失控 | 几十个 agent 各改各的，共享文件互相覆盖 | 写域隔离、依赖感知批次、每批熔断、单点提交 |
| 旧系统跑不起来 | 无法双跑，等价性无从证明 | 降级为录制输出 / trace 证明，并显式封顶 PARTLY PROVEN |
| 人的决定被代答 | 模型替用户批准计划、接受差异、签收 | 六个人工门，脚本永不代答 |
| 凭据进入共享产物 | 报告、补丁、规则卡里出现真实密码 | 掩码、隔离文件、gitignore 验证、双补丁拆分 |
| 大仓库状态丢失 | 换会话/换人后不知道做到哪 | 全部状态文件化，可从磁盘续跑 |

**核心命题**：

> 把「生成」和「判决」彻底分开。模型可以生成代码、规则、报告；但「是否通过」必须由一段不依赖模型判断的脚本，从原始证据文件重新计算。

---

## 2. 五层架构

```
┌──────────────────────────────────────────────────────────────┐
│ 1. Command 层（13 个手动入口）                                │
│    流程编排、门控、给人下一步精确命令                          │
├──────────────────────────────────────────────────────────────┤
│ 2. Agent 层（8 个角色）                                       │
│    语义工作：读代码、抽规则、审架构、写测试、迁移单元、scaffold │
├──────────────────────────────────────────────────────────────┤
│ 3. Workflow 层（6 个 JS 编排）                                │
│    大规模并行：分片、裁判、P0 小组、去重、熔断、可恢复          │
├──────────────────────────────────────────────────────────────┤
│ 4. Script 层（9 个 Python + 1 shell）                          │
│    确定性判定与渲染：比对、判决、基线、追踪、报告、遥测          │
├──────────────────────────────────────────────────────────────┤
│ 5. Hook/Mod 层（TypeScript）                                   │
│    观测：进度面板、estate 地图、X-ray、复核台、签署、机群视图    │
└──────────────────────────────────────────────────────────────┘
```

### 2.1 各层的权限边界

| 层 | 能写文件 | 能改代码 | 能计算判决 | 依赖模型 |
|---|---|---|---|---|
| Command | 通过主会话落盘 | 否（命令本身是提示词） | 否 | 是 |
| Agent | 仅指定目录（多数只读） | 仅 executor/migrator/scaffolder | 否 | 是 |
| Workflow | 否（无文件系统访问） | 否 | 部分（汇总/熔断/去重） | 是（调 agent） |
| Script | 是（限定路径） | 否 | 是（唯一判决来源） | 否 |
| Hook/Mod | 部分（面板状态/复核台账） | 否 | 否（只读磁盘） | 否 |

这张表本身就是设计声明：**能改代码的角色不能算判决；能算判决的脚本不调用模型；负责观测的面板不执行命令。**

### 2.2 为什么脚本层必须独立

如果把「判断是否通过」也交给模型，会出现三个不可控：

1. **不可复现**：同一份证据，两次询问可能得到不同结论；
2. **可被说服**：报告写得漂亮、理由听起来合理，就会软化判决；
3. **不可审计**：没有固定规则，第三方无法复核。

因此脚本层的每个判定都把「规则原文」写进输出（`proof_pack.py` 的 `RULES_TEXT`、`COMPARE` 的 docstring、`VERIFICATION.md` 末尾），让审计者能逐条对照。

---

## 3. 三种迁移路线（track）

官方没有把「迁移」当成一件事，而是三种不同的工程动作：

| 路线 | 命令 | 保留什么 | 改变什么 | 证明方式 | 适用 |
|---|---|---|---|---|---|
| `transform` 重写 | `modernize-transform` | 行为契约 | 语言/框架/结构 | 新旧同输入输出比对 | 跨栈重写，按模块 strangler fig |
| `uplift` 升级 | `modernize-uplift` | 整份代码结构 | 运行时/框架版本 | 同一测试套件在旧/新运行时各跑一遍 | 同栈版本升级 |
| `reimagine` 重建 | `modernize-reimagine` | 业务意图/能力 | 架构/服务边界 | 行为契约 → 可执行验收测试 | 新架构重建 |

### 3.1 三条路线共享同一条发现链

```
preflight → assess → map → extract-rules → review → brief
                                                   │
                    ┌──────────────────────────────┼──────────────────────────────┐
                    ▼                              ▼                              ▼
                 uplift                        transform                      reimagine
            delta catalog                   per-module rewrite            spec + architecture
            baseline + pilot                characterization tests        scaffold + acceptance tests
            playbook + fan-out              equivalence compare           acceptance suite
                    │                              │                              │
                    └──────────────────────────────┴──────────────────────────────┘
                                                   ▼
                                               verify
                                                   ▼
                                               harden
```

设计意图：**发现阶段只做一次**。评估、地图、规则、计划对三种路线都成立；路线差异只体现在构建方式和证明细节上。

### 3.2 track 自动识别

[reader/tracks.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/reader/tracks.ts) 比较三条路线各自「专属产物」的最新 mtime，最新者胜：

```ts
// 伪代码
transformAt = newest(modernized/<system>/ 目录, 各模块最新 mtime)
upliftAt    = newest(DELTA_CATALOG.md, PLAYBOOK.md, <system>-uplifted/ 目录)
reimagineAt = newest(AI_NATIVE_SPEC.md, REIMAGINED_ARCHITECTURE.md, <system>-reimagined/)
```

发现类产物（preflight/assess/map/rules/brief）不参与选路，因为它们三条路线共用。`track` 配置可固定，避免同一工作区并行时面板来回跳。

---

## 4. 六个人工决策点

官方 README 明确列了六个「插件永远不替你做」的点：

| # | 决策点 | 发生在 | 产物 | 不做的后果 |
|---|---|---|---|---|
| 1 | preflight 五问 | `modernize-preflight` Check 0 | `PREFLIGHT.md` 的 Answers 节 | 范围/构建/历史/禁区全靠猜，计划建在沙上 |
| 2 | 规则对错 | `modernize-review` | `RULE_REVIEWS.json/.md` | 错规则成为测试 oracle，越验越错 |
| 3 | 批准计划 | `modernize-brief` 结束 | `MODERNIZATION_BRIEF.md` 审批块 | 没批就开工 = 范围失控 |
| 4 | 接受差异 | `modernize-verify` 发现差异 | 用例文件的 `approvedDifference` / `approvedInputs` | 模型替人接受差异 = 证明失效 |
| 5 | 签署证明 | `modernize-verify` 结束 | `VERIFICATION.md` 签收块 | 证据不等于批准 |
| 6 | 应用安全补丁 | `modernize-harden` 结束 | `security_remediation.patch` | 自动改旧代码 = 基线被破坏 |

### 4.1 门控的工程化细节

- **preflight 五问只允许问五个**，不许扩展；每题都要有「不知道」选项；答案逐字记录，不许转述掉限定条件。
- **规则复核**用 `RULE_REVIEWS.json`，不编辑 agent 写的 `BUSINESS_RULES.md`；`wrong` 规则不做 oracle，P0 `discuss` 规则阻塞构建。
- **计划批准**：brief 的判据是「可检查的条件」，构建命令只能打勾/加注，不能改写；想改必须加 `Proposed revision:` 行交给审批人。
- **差异接受**：批准理由必须写进用例文件；脚本只认字段，不认聊天记录。
- **签署**：`VERIFICATION.md` 的签收块由人填；脚本每次重算判定，但永不填签收。
- **补丁**：`harden` 只产出 patch，不应用；凭据补丁单独放 `.local.patch`。

---

## 5. 状态模型：文件即状态

官方没有任何数据库、没有会话内存依赖。所有状态是：

```
analysis/<system>/...      分析产物（可提交、可分享）
modernized/...             构建产物
legacy/<system>/           只读输入（符号链接或副本）
```

后续命令、面板、报告、第二个人、CI 都只读磁盘。这条设计带来四个能力：

1. **断点续跑**：中断后重跑命令，读已有文件决定从哪继续；
2. **换人/换会话**：不需要交接聊天记录；
3. **可审计**：每个结论都能追溯到文件；
4. **可并包**：多条路线共用发现产物，不重复分析。

详见 [02-state-and-artifacts.md](02-state-and-artifacts.md)。

---

## 6. 为什么它敢让模型大规模并行

官方在 README 里承认 `extract-rules` 会启动 50–200 个 agent，某次 44 程序 / 3 万行用了 466–647 个 agent。敢这么做的原因不是模型可靠，而是**并行被四层护栏包住**：

| 护栏 | 机制 |
|---|---|
| 分片 | 每模块一个抽取器，上下文不膨胀；空列表显式报错，不静默退回全量 |
| 裁判 | 每条规则一个裁判读引用，refuted 的不进目录 |
| P0 双审 | 合规视角 + 保真视角，两个独立裁判 |
| 去重 | 同行为多处实现合并，被折叠规则逐个记录 |
| 容量 | agent 上限 1000、token 预算、尾部队列预留；不够就跳过并命名缺口 |
| 可恢复 | spawn 顺序是 args + 已有结果的纯函数，resume 命中缓存 |
| 缺口可重跑 | `rerunModules` / `failedModules` / `skippedModules` 可直接回传 |

这套模式在 [05-workflows.md](05-workflows.md) 展开。

---

## 7. 与「普通重构 skill」的区别

普通重构 skill 通常是一段流程提示词：

> 先读代码，再列问题，然后改，最后跑测试。

官方插件的区别在于它把每个「最后」都变成了**可机械检查的产物**：

| 普通做法 | 官方做法 |
|---|---|
| 「跑测试」 | 从干净状态跑，保留 JUnit XML，脚本解析执行数/失败数 |
| 「对比新旧」 | 用例文件 + 掩码 + 容差 + 比较器自检 + 人工批准字段 |
| 「抽规则」 | 规则卡 + file:line + 裁判 + P0 双审 + 覆盖缺口 |
| 「写计划」 | 固定阶段格式 + 可检查判据 + 审批块 + 脚本解析 |
| 「验证」 | 9 条固定规则算判决 + 每次重算 + 不继承上次 |
| 「安全」 | 五类 finder + 逐条反驳 + 双确认 + 覆盖缺口 + 双补丁 |

---

## 8. 一句话记住每一层

- **Command 层**：把工程流程变成可执行的检查清单，并管理人的介入点。
- **Agent 层**：只做语义工作，不做判决，不越写域。
- **Workflow 层**：把「大量 agent」变成「可恢复、有裁判、有缺口账」的流水线。
- **Script 层**：唯一判决来源；证据层级明确；规则写进输出。
- **Hook/Mod 层**：只读观测；不调用模型；不执行命令；未知就显示未知。

---

## 9. 继续阅读

- 产物与 schema → [02-state-and-artifacts.md](02-state-and-artifacts.md)
- 命令逐个拆 → [03-commands.md](03-commands.md)
- 判决怎么算 → [06-proof-system.md](06-proof-system.md)
- 与 bosssoft 的差距 → [13-bosssoft-gap-analysis.md](13-bosssoft-gap-analysis.md)