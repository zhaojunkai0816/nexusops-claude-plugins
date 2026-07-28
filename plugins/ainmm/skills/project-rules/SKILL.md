---
name: project-rules
description: 项目通用协作规范：协作契约（Design by Contract + 置信度路由 + 8 阶段 SOP + 偏航检测）、memory 存放约定、版本规范、验证门禁、known-bad-patterns 陷阱清单。当用户要「协作流程、置信度路由、前置/后置断言、SOP、memory 怎么存、版本号怎么升、Gate 验证门、AI 易踩的坑、known-bad-patterns」，或问到项目协作约定、验证门禁、陷阱清单时使用。
user-invocable: false
---

# project-rules —— 项目通用协作规范

本 skill 是项目协作的通用方法论，跨项目适用。具体陷阱清单与验证门细节查 `references/`。

## 一、协作契约（Design by Contract）

执行任务遵循四步契约：

1. **前置断言**：复述目标 + 成功标准（可验证），不模糊。
2. **置信度路由**：按置信度决策行动：
   - 高 >90%：自动执行
   - 中 60-90%：标记后执行
   - 低 30-60%：暂停问用户
   - 极低 <30%：拒绝
   - 越红线一律拒绝
3. **8 阶段 SOP**：目标→状态→上下文→分块→链路→校准→验证→回写
4. **后置断言用证据**：用 Gate 证据（见 references/verification-gates.md），不用"我觉得对了"。

**偏航信号**（触发即停，回归契约）：绕过标准 / 跳过产物 / 主观代客观 / 混淆阶段全局。

## 二、Memory 存放约定

- 项目经验沉淀在**项目内** `.claude/memory/`，索引是根 `MEMORY.md`（跟 repo 走、团队共享）。
- **唯一源——不写全局** `~/.claude/projects/...`（覆盖 harness 默认）。
- 结构化陷阱清单另见 `references/known-bad-patterns.md`。
- 详细约定查 `references/memory-convention.md`。

## 三、版本规范（SemVer）

- 版本号语义化：MAJOR.MINOR.PATCH
- 共享 base 改动 bump 版本，下游同步引用版本
- 详细查 `references/versioning.md`。

## 四、验证门禁（Gate）

任务完成前跑 Gate，用证据做后置断言：
- **Gate1**：编译/类型检查通过
- **Gate2**：代码审查（风险打分 + 多维度）
- **Gate3**：单测通过 + 覆盖率不下降
- **Gate4**：后端在跑 + 接口测试通过

各 Gate 的具体命令与判定查 `references/verification-gates.md`（按项目实际命令替换）。

## 五、Known Bad Patterns（AI 易踩陷阱）

AI 容易写错的高频陷阱清单，编码/审查时对照避坑：
- 后端：javax→jakarta、saveOrUpdate 禁用、业务枚举 code+label、Snowflake 序列化 String、base 改动须重装等
- 前端：原生色阶/硬编码色值、@reference 相对路径、scoped CSS 前缀、Snowflake ID 禁 Number() 等
- 需求：requirements 文档禁掺权限码/作用域/技术机制

完整清单查 `references/known-bad-patterns.md`（按项目实际栈替换具体类/包名）。

## 何时读 reference

本 skill 给方法论骨架。具体细节查：
- `references/collaboration-contract.md` —— 协作契约全文
- `references/memory-convention.md` —— memory 存放全文
- `references/versioning.md` —— 版本规范全文
- `references/verification-gates.md` —— 各 Gate 命令与判定（项目专属命令按实际替换）
- `references/known-bad-patterns.md` —— 陷阱清单全文（项目专属类/包名按实际替换）

不凭记忆，以规则原文为准。项目专属内容（部署/主题/架构）不在本 skill，agent 运行时 Grep 项目代码现状判断（不读项目本地 `.claude/rules/`，符合公共插件自包含原则）。
