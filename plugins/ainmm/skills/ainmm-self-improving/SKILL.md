---
name: ainmm-self-improving
description: AINMM Self-Improving 持续学习闭环——项目知识视角的自进化机制。任务收尾按五类学习事件（verified 已验证判断 / refuted 被排除路径与被驳回结论 / insufficient 证据不足取证线索 / correction 用户纠正 / outdated 知识过时）提取沉淀，判据自判宁缺毋滥，落项目既有知识载体（memory / known-bad-patterns，零新知识载体），稳定模式两型升维（知识 ≥3 次进 rules / 重复操作 ≥3 次固化项目 skill·hook），/ainmm:update 效果回写三态（更新/降权/停用）+ 固化效果对账，SOP ② 下次注入不重走已排除路径。当用户要「沉淀经验/记一下这次的教训/踩坑要不要记下来/用户纠正了什么记住/经验回写/学习事件提取/重复操作固化成 skill/这个流程每次都手写要不要沉淀成工具/提炼成 skill/Self-Improving/自我进化机制/认知闭环」，或任务收尾做回写、问某次试错值不值得记时使用。不要用于：skill 使用观测报告（用 ainmm:ainmm-observation）、成熟度评估打分（用 ainmm:ainmm-guide）、memory 存放格式细节（用 ainmm:ainmm-norms 的 memory-convention）、上下文初始化（/ainmm:init）、command/agent 编排层的设计（那是用户主动创建的，不在本 skill 升维路由内）。
user-invocable: false
---

# ainmm-self-improving —— Self-Improving 持续学习闭环

学习不是任务结束后的复盘模块，而是贯穿发现/分析/执行/修复全过程的机制：任务收尾按**五类学习事件**提取沉淀 + 识别**重复多步操作**，落项目既有知识载体、稳定模式两型升维（知识进 rules / 操作固化 skill·hook），`/ainmm:update` 效果回写，下次任务注入——「结论沉淀 → 知识增强 · 能力固化 → 结构更新 → 下次推理更准、流程少手写」的认知闭环（更早发现 · 更少试错 · 更准归因 · 更稳修复）。方法论详见 [references/self-improving.md](references/self-improving.md)。

## 架构（零新知识载体 + 操作固化能力载体）

知识沉淀的形态就是既有载体的条目——不建案例库、不加新知识文档类型、不在项目新建 rules 文件；操作固化走平台既有能力载体：

- **知识载体**：`.claude/memory/<name>.md`（+ 根 `MEMORY.md` 索引）+ `.claude/rules/known-bad-patterns.md` 反例条目（`/ainmm:init` 产的三层体系）。
- **能力载体**：项目 `.claude/skills/<name>/SKILL.md` 与 `.claude/settings.json` hooks——重复操作 ≥3 次跨会话、用户确认后固化（command/agent 是用户主动建的编排层，不在升维路由内）。
- **提取入口**：协作契约 SOP ⑧ 回写（`ainmm:ainmm-norms` 的 collaboration-contract.md——init 生成项目 rules 的骨架——携带钩子）。
- **注入入口**：SOP ② 状态恢复（同上，含项目 `.claude/skills/` 既有固化能力优先复用）。
- **回写入口**：`/ainmm:update` 对账三态 + 两型升维建议 + 固化效果对账。

## 何时用 / 何时不用

- **用**：任务收尾（SOP ⑧）提取学习事件 + 识别重复操作；用户说「沉淀一下/这次的教训记一下/用户纠正了什么/这个流程每次都手写」；`/ainmm:update` 做沉淀效果回写对账与固化提议。
- **不用**：skill 使用观测报告（`ainmm:ainmm-observation`——插件库维护视角的姊妹环）；memory 存放格式细节（`ainmm:ainmm-norms` 的 memory-convention）；成熟度评估（`ainmm:ainmm-guide`）；command/agent 编排设计。

## 流程

1. **提取**：按五类学习事件清单 + 重复操作清单过一遍会话——过程不边做边写（假设表/审查记录/驳回对话本身就是可回放记录），收尾一次提取；中途打断随未完成工作落 `.claude/todo/`。
2. **判据**：correction / refuted **全量**（用户纠正与失败路径不进值不值得判断）；verified 过「必沉淀 / 值得沉淀 / 不沉淀」判据 + 五问自检；操作型过「可复用 / 可指令化 / 先查重」三条，宁缺毋滥。
3. **路由**：知识按落点路由表进既有载体，元数据三件套（有来源 / 有边界 / 绝对日期）；操作型先记 memory（步骤清单 + 计数），≥3 次跨会话升维固化 skill/hook（update 提议、用户确认）。
4. **注入**：下次任务 SOP ② 按任务关键词查已有沉淀（含已排除路径/用户纠正/已固化 skill），边界匹配才用——不重走已证伪的弯路、不重写已固化的流程。

## 红线

- **零新知识载体**：不建案例库、不加知识文档类型；知识沉淀只进 memory / known-bad-patterns 等既有三层。操作固化走能力载体（项目 skill/hook，平台既有形态），≥3 次稳定 + 用户确认才落盘。
- **宁缺毋滥**：不沉淀清单（任务进度 / 未验证猜测 / 顺手能查到的）不过的不记，两步小操作不固化——防腐化第一道在入口。
- **outdated 不手改**：rules 是项目真相源，发现知识过时提示跑 `/ainmm:update`，不擅自改。
- **有来源有边界**：无证据的结论不沉淀；description 写清适用/不适用边界（不匹配则不使用）——固化出的 skill 同守两段式边界。

## 与 ainmm 其他能力的衔接

- **协作契约 SOP ②⑧ 钩子**：`ainmm:ainmm-norms` 的 collaboration-contract.md（init 生成项目 rules 的骨架）携带注入与提取入口；memory-convention 的写入时机含学习事件提取。
- **/ainmm:update**：效果回写三态（更新/降权/停用）+ 两型升维（知识 ≥3 次进 rules 自动加载层 / 操作 ≥3 次固化项目 skill·hook，用户确认后落盘）+ 固化效果对账（grep 观测台账 `~/.claude/observation/events.log` 拿 skill 用没用证据）。
- **跨项目通用操作 → 插件库**：升维时判定通用的操作提议进 nexusops-plugins（只提议 + 迁移草稿），observation 环台账验证使用——两环接成完整自循环。
- **ainmm-guide 评估**：学习闭环活跃度（memory/known-bad-patterns 学习事件 + 已固化 skill/hooks 更新痕迹）是 D5 自进化的证据。
- **ainmm-observation 是姊妹环**：observation 观测插件库 skill 体系（维护视角、全局台账），本 skill 沉淀项目业务知识（项目视角、项目 git）——两环并行不混。

## 何时读 reference

本 skill 给流程骨架。学习事件类型学、沉淀判据全文（含操作型三条）、落点路由表、两型升维与固化选型、注入匹配纪律、效果回写三态与固化效果对账、反模式（正反成对）在 [references/self-improving.md](references/self-improving.md)，提取/对账执行时必读。
