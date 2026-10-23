# autotest-loop — 本地覆盖率驱动自动化补测（方法论）

> 用 **本地覆盖率 CLI**（`nexusops-autotest-loop-cli`）看缺口 → 按优先级写/改自动化测试 → 再跑再量，循环。  
> **MCP 可选**（非前置）。不写平台推送 / Job / 凭证规程。

## 项目目录

被测仓根建完整 **`.autotest-loop/`**（`config.yaml` + `process.md` + `rounds/` + 默认 `coverage.db`）。  
首次：本 skill `scripts/init-autotest-loop.sh` 或 skill 初始化。说明见 [project-dir.md](project-dir.md)。

把「覆盖率报告」变成可执行的补测队列：

```text
跑测拿 .exec → CLI 分析/建议 → 写自动化用例 → 再跑 → diff 验证 → 下一轮
```

| 层 | 典型落点 | 本方法论 |
| --- | --- | --- |
| 单测 | `*Test.java` / 模块 `mvn test` | ✅ 主场景 |
| 接口/UI 自动化 | 仓内或独立自动化工程 | ✅ 若能打到被测进程并产出同源 `.exec` |
| 平台快照 / 报告推送 | 各仓自有工具链 | ❌ 不在本插件范围 |

## 2. 工具

- **CLI（默认、够用）**：autotest 插件 `$AUTOTEST_PLUGIN/bin/nexusops-autotest-loop-cli`；本 skill `$LOOP_SCRIPTS/cli-from-config.sh`（`$LOOP_SCRIPTS` = `$AUTOTEST_PLUGIN/skills/autotest-loop/scripts`）  
  - **插件根解析**：`$AUTOTEST_PLUGIN` = 本插件根。skill **autotest-loop** 的 SKILL.md 里有可直接执行的解析命令。  
- **MCP**：可选，不是闭环条件  
- **硬约束**：`.exec` 与 `classfiles` 必须**同一次构建**

命令速查（细节 → `autotest:autotest-loop-cli`）：

| 目的 | 命令 |
| --- | --- |
| 初始化目录 | `"$LOOP_SCRIPTS/init-autotest-loop.sh" <仓根>` |
| 按 config 入库 | `"$LOOP_SCRIPTS/cli-from-config.sh" store` |
| 热点并归档 | `"$LOOP_SCRIPTS/cli-from-config.sh" archive analyze --top 10` |
| 建议并归档 | `"$LOOP_SCRIPTS/cli-from-config.sh" archive suggest --top 5` |
| 看全局 | `nexusops-autotest-loop-cli report <exec> --classfiles <dir> --format json` |
| 涨跌 | `nexusops-autotest-loop-cli diff <before> <after> --db …` |

## 3. 一轮循环（检查清单）

### 3.0 双口径与 label 前缀（勿混账）

| 口径 | label 前缀 | exec 来源 | 回答的问题 |
| --- | --- | --- | --- |
| **纯单测口径** | `unit-<id>` | 各栈单测跑测产物（单测框架挂采集：Maven Surefire exec / vitest istanbul JSON） | 红了之后**定位有多快**（内环反馈信号） |
| **单元+自动化合并口径** | `autotest-<id>` | 接口自动化真栈运行时 dump（容器 JVM agent；OFF/enabled 多栈态取并集） | 行为**是否已被上下层夹住**（质量信号） |

- 合并口径高 ≠ 单测冗余——价值定位（内环速度/审计出示/钉高价值分支）见 SKILL.md「双链驱动」。
- 工作区 `config.yaml` 保持其默认档位语义（如接口轮档 4），另一轮型用 `AUTOTEST_LOOP_LABEL` / `AUTOTEST_LOOP_EXEC` 环境变量覆盖，**不改 config 默认值**。

### 3.1 检查清单

```text
[ ] 1. 同源产物：跑测 → 得到 .exec + 对应 classes
[ ] 2. analyze --top N（默认排除 mismatch）
[ ] 3. suggest → 打开源码看 linesMissed / 分支（勿只信空洞 suggestions）
[ ] 4. 按 ROI 排队：高 missed、低改动成本、可测路径优先
[ ] 5. 写/改自动化（单测或 API），提交
[ ] 6. 再跑 → 新 .exec → store before/after + diff，看 DELTA
[ ] 7. 失配类：同源重 store，不据此乱补测
```

## 4. ROI（四区分级）

简规：优先**未覆盖行多**、**公共路径**、**改一处能踩一片**；多候选增量按**行号并集**估，勿简单相加；成效看**类/方法 missed↓**（`diff`），不要只盯全局行%。

### 4.1 四区分级判定表（自上而下，先命中先归区）

| 区 | 判定特征（满足任一） | 补全方式 | 经济学 |
| --- | --- | --- | --- |
| **0 豁免区** | 兜底 catch 且注释自证不可达；生成代码；纯数据载体 getter/setter；接口无方法体 | 逐行登记豁免台账（`file:line` + 理由 + 日期，跨轮携带），**不写测试** | 免费 |
| **1 便宜区** | 无容器/网络/真库依赖，`new` 即可测；输入输出皆值（计算/钳制/格式化/字节流解析）；I/O 可被临时目录/内存流替身 | 纯单测直测 | ~1 人日捡完一片 |
| **2 容器区** | 行为依赖 SQL 方言 / ORM 拦截链（分页方言、乐观锁、软删、审计填充）/ JSON 列映射 / 手写 SQL 参数形态 | 真库容器集成测试（共享 fixture，禁替身内存库——放不过方言 bug） | 每类 0.5~1 人日 |
| **3 mock 区** | 编排逻辑，协作方是仓储/客户端接口；行为=分支守卫+调用编排+聚合 | mock **行为断言**（每个测试至少一个产出侧断言），按「业务规则钉子清单」逐条推进，**不刷行数** | 钉子按条计；全量刷行数=维护税，不做 |

### 4.2 suggest 是弱信号

suggest 只做结构化推断、不写代码；必须翻源码看 `linesMissed` 定性。枚举/常量类的 `<clinit>`（随任意使用点自然覆盖）、纯 DTO、生成代码类建议——**不是测试任务**，直接跳过。真正可执行的建议长这样：某解析函数 50 行 + 42 分支（byte[] 入参、格式分支矩阵）——**有输入输出矩阵的才是缺口**。

### 4.3 迭代终止条件（四选一即停，不恋战）

1. 达本轮目标线；2. 边际成本超限（单类实际耗时 > 预估 2×，或剩余 missed 全是 `<clinit>`/DTO/薄委托）；3. 剩余缺口逐行落豁免台账且每条能回答「为什么不可达/不值得」；4. suggest 队列全是弱信号形态。轮型时间盒：轻量轮（便宜区捡漏）≤1 人日；标准轮（容器区一类或钉子清单 3~4 条）2~3 人日；超 3 人日必须拆轮，每轮独立走完 3.1 闭环。

### 4.4 验收门防退化（每批必过，任一红即返工本批）

1. 单测门全绿 + ratchet 不下降（门禁归属 `jacoco:jacoco` / 项目 verification-gates，本 loop 不另立门禁）
2. **变异抽查**：资金/状态机/安全语义类钉子每轮抽 2~3 个，人工单点变异生产逻辑（`>=`→`>`、拒绝→放行、公式删一项），跑测试**必须变红**——红=钉子有效，绿=没钉到点、修测试；结果记 `process.md` 台账
3. **凑行数三查**：断言数/用例数比例异常低或断言全为 `assertTrue(x != null)` 型；verify-only 用例占比 ≥ 1/3；测试名无行为描述、同参数多 mock 变体只为踩行
4. **mock 剧场判定**：把 mock 返回值改掉、断言结果不变 = 剧场；每个测试至少一个**产出侧断言**（返回值/异常/参数捕获内容三选一），`verify(times())` 只能作辅助——断言纪律细节 → `tdd:tdd-method`
5. **AC 对照**：新测试类文头注明对应 story AC / 业务规则条目号，对不上任何 AC/规则的「覆盖型测试」退回
6. **豁免纪律**：只允许防御性不可达（注释自证）与生成代码/纯数据载体两类；禁「难测所以豁免」式兜底豁免

## 5. 插件分工（jacoco 采集在隔壁插件）

| | **jacoco:jacoco** | **autotest:autotest-loop-cli** | **autotest:autotest-loop**（本 skill） |
| --- | --- | --- | --- |
| 内容 | 安装；单元/运行时/jar/Docker 采集；Maven HTML；ratchet | 解析 / suggest / diff | 循环、ROI、验收、`.autotest-loop` |
| 命令 | agent / `mvn test` | `nexusops-autotest-loop-cli …` | `cli-from-config.sh` 等同套 CLI |

平台推送与 Job 规程 → 各仓自有文档，不进本插件。
