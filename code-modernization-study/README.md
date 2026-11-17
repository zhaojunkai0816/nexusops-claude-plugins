# Claude 官方 code-modernization 插件深入学习资料

> 对象：`docs/references/claude-plugins-official/plugins/code-modernization/`（v1.0.0，Apache-2.0）
> 目的：把官方插件的产品设计、流程设计、脚本判定、安全模型、测试体系拆开讲透；并对照
> `bosssoft-pcx-refactor/.claude` 给出差距与补全路线。
> 写法：每篇都可以独立阅读；文中路径均相对本仓库根；引用源码时给到文件与行号。

---

## 这套资料怎么读

### 如果你只想快速理解它是什么

读 [01-architecture.md](01-architecture.md) → [03-commands.md](03-commands.md) → [06-proof-system.md](06-proof-system.md)。

### 如果你要照着做一套自己的迁移插件

读 [01-architecture.md](01-architecture.md) → [02-state-and-artifacts.md](02-state-and-artifacts.md) → [05-workflows.md](05-workflows.md) → [06-proof-system.md](06-proof-system.md) → [11-lessons-and-patterns.md](11-lessons-and-patterns.md) → [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。

### 如果你要评审/改造现有迁移体系

读 [13-bosssoft-gap-analysis.md](13-bosssoft-gap-analysis.md) → [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)，再回查 [06-proof-system.md](06-proof-system.md) 与 [09-security-threat-model.md](09-security-threat-model.md)。

### 如果你要维护面板/hook

读 [08-hooks-and-pane.md](08-hooks-and-pane.md) + [10-testing-strategy.md](10-testing-strategy.md)。

---

## 文件索引

| # | 文件 | 内容 |
|---|---|---|
| 01 | [architecture.md](01-architecture.md) | 产品定位、五层架构、三种迁移路线、核心设计命题 |
| 02 | [state-and-artifacts.md](02-state-and-artifacts.md) | 目录与状态模型、每个产物的作用、关键 JSON/Markdown schema |
| 03 | [commands.md](03-commands.md) | 13 个 command + 3 个运行时命令逐条拆解：输入、门控、产物、失败模式 |
| 04 | [agents.md](04-agents.md) | 8 个 agent 的职责、工具边界、提示词纪律、角色分工 |
| 05 | [workflows.md](05-workflows.md) | 6 个 JS workflow：分片、并行、裁判、去重、P0 小组、熔断、恢复 |
| 06 | [proof-system.md](06-proof-system.md) | 核心：compare / proof_pack / baseline_diff / trace_rules / uplift_checks 的判决代数 |
| 07 | [scripts-reference.md](07-scripts-reference.md) | 9 个 Python 脚本 + telemetry.sh 的 CLI、输入、输出、退出码、不变量 |
| 08 | [hooks-and-pane.md](08-hooks-and-pane.md) | register.ts 事件流、reader、treemap/raster、fleet、xray、review deck、sign、views |
| 09 | [security-threat-model.md](09-security-threat-model.md) | 不可信代码、凭据、路径穿越、XML、正则 DoS、HTML/CSP、模型伪造证据 |
| 10 | [testing-strategy.md](10-testing-strategy.md) | TypeScript 引擎级测试 + Python 单测 + hostile 输入测试 |
| 11 | [lessons-and-patterns.md](11-lessons-and-patterns.md) | 20 条可复用设计模式 + 5 条不该照抄的地方 |
| 12 | [file-by-file-guide.md](12-file-by-file-guide.md) | 官方插件逐文件阅读顺序与每个文件解决什么问题 |
| 13 | [bosssoft-gap-analysis.md](13-bosssoft-gap-analysis.md) | 与 `bosssoft-pcx-refactor/.claude` 的逐维度对比与差距清单 |
| 14 | [bosssoft-action-plan.md](14-bosssoft-action-plan.md) | 按 P0/P1/P2 排的补全计划：改哪个文件、加哪个脚本、验收标准 |

---

## 一句话结论

官方插件把「AI 做代码现代化」从**模型自称正确**，改造成了一套**可审计的交付系统**：

1. **模型做语义工作**：理解、抽取、改写、找证据；
2. **脚本做判决**：PROVEN / PARTLY PROVEN / NOT PROVEN 从原始证据文件重算；
3. **人做不可替代的决定**：范围、规则对错、计划批准、差异接受、签收、补丁应用；
4. **过程状态全在磁盘**：换会话、换人、断点续跑、团队协作都成立；
5. **被分析的旧代码是敌意输入**：防注入、防凭据外泄、防路径逃逸、防证据伪造贯穿每一层。

它的技术含量不在 prompt，而在三处：

- `scripts/proof_pack.py` 的 9 条固定判决规则；
- `scripts/compare.py` 的「比较器自检」；
- `workflows/*.js` 的「分片 + 裁判 + P0 双审 + 缺口可重跑」编排。

---

## 官方插件文件规模速览

| 类别 | 数量 | 说明 |
|---|---|---|
| command | 13 | `modernize*`，手动入口 |
| 运行时 command | 3 | `modernize-panel` / `modernize-review-pane` / `modernize-sign`，由 mod 注册 |
| agent | 8 | 只读为主，两个写入型角色有严格写域 |
| workflow | 6 | 大规模并行 + 对抗验证 + 可恢复 |
| Python 脚本 | 9 | compare / proof_pack / baseline_diff / trace_rules / uplift_checks / make_shards / render_rules / build_report / telemetry |
| shell | 1 | telemetry.sh，解释器探测与 Python 缺失上报 |
| TypeScript hook | ~30 文件 | 面板、地图、机群、X-ray、复核台、签署、视图 |
| 测试 | 6 TS + 7 Python | 含 10 万字符 hostile 输入测试 |

---

## 与 `bosssoft-pcx-refactor/.claude` 的关系

两者不是同一层东西：

- 官方是**可分发插件**：通用、无项目知识、通过 `userConfig` 配置、能装到任何仓库。
- bosssoft 是**项目内方法论 + 工作空间**：深绑 pcx 业务、需求 ID、三仓只读、DDD 五模块、Vue 2 前端、CI Gate。

最佳实践不是把官方插件直接搬过去，而是**把官方那些「可机械验证的机制」补进 bosssoft 已有的强流程里**。具体见 [13-bosssoft-gap-analysis.md](13-bosssoft-gap-analysis.md) 与 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。