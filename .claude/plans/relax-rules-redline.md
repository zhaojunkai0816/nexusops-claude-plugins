# 放松红线：feature-e2e-dev agent 读项目 .claude/rules/ —— ainmm 协作闭环打通

## 问题根因

ainmm init 探索代码库，把项目真实的东西填实进 `.claude/rules/`：`verification-gates.md` 填项目真实 Gate 命令、`known-bad-patterns.md` 填项目特有陷阱、`collaboration-contract.md` 填项目协作契约。但 feature-e2e-dev agent 被仓库红线（known-bad-patterns 反模式一）禁止读 `.claude/rules/`，只加载 `ainmm:project-rules` skill 的**通用骨架** + Grep 代码。

断点：
- Gate 命令：agent 靠 Grep pom.xml 推断，不如读填好的 `verification-gates.md` 准
- 约定级陷阱：`known-bad-patterns.md` 里"不该怎么写"的坑，Grep 代码**发现不了**（代码里没有反例）
- 协作契约：`collaboration-contract.md` 纯约定，Grep 代码看不到

结果：ainmm 填实的项目特化规则 agent 用不上，两插件协作闭环在 rules 层断了（ainmm README 闭环图也只画 agent 读 AGENTS.md/MEMORY、没画读 rules）。

红线当初理由"skill 自包含、跨项目通用"——被"存在则读、缺失跳过、不凭记忆"化解（AGENTS.md 现就这么读，没掏空 skill）。skill 通用规则仍在 `ainmm:project-rules` reference（自包含不丢），项目 rules 是"项目对通用规则的实例化补充"。

## 边界（关键，动错会掏空通用 skill）

**放松红线的只有 feature-e2e-dev 引擎的 agent**（端到端引擎，跑在"已被 ainmm init 过的具体项目"里，读该项目 rules 拿项目特化事实合理）。

**不改（保留自包含）**：
- 原子能力 skill（java/react/pytest/playwright/code-review/product-design）的"不读项目本地 rules、自包含"——它们是跨项目通用方法论，正确
- ainmm-guide 评分分支第 29 行"不消费其规则内容"——评分靠"有无 rules 文件"判 D1 成熟度，吃规则内容会破坏评分客观性

**红线加例外**：通用方法论 skill 自包含不读项目 rules（保留）；feature-e2e-dev 引擎 agent 读项目 rules（存在则读、缺失跳过、不凭记忆）作为例外。

## 改动清单

### A. 红线定义（核心）

#### A1. `.claude/rules/known-bad-patterns.md` 反模式一重写

反模式一"skill/agent 读项目本地 rules"重写为：
- 反例不变（skill description / agent 约束读项目本地 `.claude/rules/` 硬编码路径的写法仍错）
- 为什么错：保留"skill 读项目 rules 依赖具体项目"的核心论点
- 正例补例外条款：**通用方法论 skill 自包含不读项目 rules**（保留）；**feature-e2e-dev 端到端引擎 agent 读项目 `.claude/rules/`（存在则读、缺失跳过、不凭记忆）作为例外**——它是端到端引擎不是通用 skill，跑在已被 ainmm init 的具体项目里，读项目 rules 拿项目特化 Gate 命令/陷阱/契约的实例化，与 AGENTS.md 同模式；skill 通用规则仍在 `ainmm:project-rules` reference 不丢
- checklist 第 176 行相应改：通用 skill 不读项目 rules；feature-e2e-dev 引擎 agent 读项目 rules（存在则读缺失跳过不凭记忆）

#### A2. `.claude/rules/plugin-development.md` 第 114 行红线改

"禁 skill/agent 读项目本地 .claude/rules/"改为：通用方法论 skill 自包含不读（保留）；feature-e2e-dev 引擎 agent 读项目 rules 为例外（存在则读、缺失跳过、不凭记忆，同 AGENTS.md 模式）。skill 型插件的红线约束（第二节 skill 自包含）保留。

### B. feature-e2e-dev 引擎（5 处 agent prompt + workflow + agent .md + README）

#### B1. workflow mjs 5 处状态恢复段

5 个 agent 的"状态恢复"段统一改：
- 现："读 AGENTS.md/MEMORY（存在则读缺失跳过）...不读 .claude/rules/（规则在上一步已加载）"
- 改："读 AGENTS.md/MEMORY（存在则读缺失跳过）+ **读项目 .claude/rules/ 拿项目特化 Gate 命令/陷阱/契约的实例化**（存在则读、缺失跳过不臆测；通用方法论已在 skill 加载，项目 rules 是实例化补充）"
- 顶部注释第 39 行"不读项目本地 .claude/rules/"同步改

各 agent 读 rules 的侧重：
- product-owner：`known-bad-patterns.md` 的 requirements 禁掺技术条目（项目特化陷阱）
- architect：`verification-gates.md`（Gate 命令）+ `known-bad-patterns.md`（后端/前端 section）+ `collaboration-contract.md`（协作契约）
- code-developer：`verification-gates.md`（Gate1-3 命令）+ `known-bad-patterns.md`（全条）
- code-reviewer：`known-bad-patterns.md`（审查对照）+ `verification-gates.md`（Gate2）
- tester：`verification-gates.md`（Gate4）+ `known-bad-patterns.md` + cases-e2e 判例四

#### B2. 4 个 agent .md 定义

architect.md / code-developer.md / tester.md / code-reviewer.md 的"工作流程"状态恢复段 + "约束"段：
- "不读 .claude/rules/" → "读项目 .claude/rules/（存在则读缺失跳过不凭记忆）拿项目特化实例化"
- product-owner.md 同步（约束段第 39 行"不绑项目本地文件路径"改为"读项目 rules 拿项目特化，存在则读缺失跳过"）

#### B3. start.md 执行规则

第 64 行"规则来自我们自己的 skill...不读项目本地 rules（公共插件不绑项目本地文件）"改为：
- 通用方法论来自 skill（自包含）；feature-e2e-dev 引擎 agent 额外读项目 .claude/rules/ 拿项目特化 Gate 命令/陷阱/契约（存在则读、缺失跳过、不凭记忆，同 AGENTS.md 模式）

#### B4. feature-e2e-dev README

- 第 9 行"Harness 约束...不读项目本地 .claude/rules/" → 改为"读项目 .claude/rules/ 拿项目特化（存在则读缺失跳过），通用方法论在 skill"
- 第 108 行"不读项目本地 rules" → 同步改

### C. ainmm 协作闭环叙事

#### C1. ainmm README 协作闭环图

第 72-88 行"与 feature-e2e-dev 的协作闭环"段：
- 闭环图加一条：feature-e2e-dev agent 读 `.claude/rules/`（项目特化 Gate 命令/陷阱/契约）——补上断的那环
- 第 88 行"关键区分（合规）：e2e agent 读的是上下文层...不是规则层（.claude/rules/ 禁读）"改为：e2e agent 读上下文层（AGENTS.md/MEMORY）**+ 规则层**（.claude/rules/，项目特化实例化，存在则读缺失跳过）；通用方法论在 ainmm:ainmm-guide skill
- 第 70 行"不读项目本地 .claude/rules/"改为 ainmm-guide 评分时的客观性约束（评分不消费规则内容），不针对 e2e agent

#### C2. collaboration-contract.md reference SOP ②

第 34 行"状态恢复...不读项目本地 .claude/rules/"改为："读 AGENTS.md / MEMORY + `git log` 核现状 + **读项目 .claude/rules/ 拿项目特化 Gate 命令/陷阱/契约实例化**（存在则读缺失跳过；通用规则在 ainmm:ainmm-guide skill 加载）"

## 不做

- 不改原子能力 skill（java/react/pytest/playwright/code-review/product-design）的自包含——它们是通用方法论，正确
- 不改 ainmm-guide 评分分支"不消费规则内容"——评分客观性需要
- 不改 init/update 产 rules 的逻辑——只改消费方（agent）读 rules

## 红线遵守

- "存在则读、缺失跳过、不凭记忆"模式（同 AGENTS.md），skill 自包含不丢
- 仅 feature-e2e-dev 引擎 agent 例外，通用 skill 红线保留
- hook 静默不变

## 验证

改完 grep 确认：feature-e2e-dev 下不再有"不读 .claude/rules/"；原子 skill 下"自包含不读项目 rules"保留；known-bad-patterns 反模式一含例外条款。在 nexusops-test-ledger 实跑确认 agent 读到项目 `verification-gates.md` 的 Gate 命令（而非 Grep 推断）。
