---
description: 重构进度查询（手动触发）。纯读 .claude/refactor/<name>/ 状态文件报进度：轨与保真口径（INTENT）、阶段完成度（哪些产物文件在）、逐单元台账状态（UNITS.md：pending/executing/verified/proven + 判定 + 提交哈希 + 轮次）、最近判定（VERIFICATION.md 汇总行）、待人工门（规则确认/计划批准/差异接受/签收各是过是留白），并给「下一步精确命令」——换会话、换人、中断续跑全靠它，不依赖对话记忆。当用户问「重构进行到哪了/下一步干什么/接着上次继续」时使用。不要用于：推进执行（走 /refactor:start）、执行验证（走 /refactor:verify）。
argument-hint: "<工作名，如：order-refactor；只有一个工作区可省略>"
allowed-tools: Read, Glob, Grep, AskUserQuestion
---

# /refactor:status —— 进度查询（只读）

纯读状态文件，不动任何东西。状态在文件不在会话——本命令是断点续跑的入口指南。

## 执行

1. 定位 `<工作区根>/.claude/refactor/<name>/`：工作名从用户话里取；没说且只有一个工作区就用它；多个并存 → 列全部供选择（AskUserQuestion）。不存在 → 列 `.claude/refactor/` 下全部 `<name>/` 供选择，仍无 → 如实报「该工作区没有进行中的重构」，指向 `/refactor:start`
2. 逐文件读并按下面格式汇总（文件缺失如实标「未产」，不臆造）：
   - **INTENT.md** → 轨、范围、必须保真的行为、out-of-scope
   - **产物清单** → ASSESSMENT / BUSINESS_RULES / PLAN / UNITS / BASELINE / VERIFICATION 各自在不在（在 = 对应阶段有产出）
   - **BUSINESS_RULES.md** → 门①状态：待人工确认 N 条 / 已确认 / 已修正 / 已否决各几条
   - **UNITS.md** → 单元台账表照录（单元/状态/判定/提交/轮次）
   - **VERIFICATION.md** → 判定汇总行照录（PROVEN x / PARTLY y / NOT z）+ 生成日期
   - **DECISIONS.md** → 待用户确认 M 条（列出来）/ 自主 / 遗留
3. **下一步精确命令**：按阶段推进语义给一条可直接粘贴的命令——
   - 无 INTENT → `/refactor:start <目标>`
   - 有 INTENT 无 BUSINESS_RULES → `/refactor:start 继续从盘点开始`（start 自动续跑到规则提取）
   - 门①留白 → 「P0 规则待确认 N 条，见 BUSINESS_RULES.md」→ `/refactor:start 继续过规则门`
   - 有 PLAN 未批准 → 「计划待批准，见 PLAN.md」
   - 执行中 → `/refactor:start 继续`（从最新未过门单元续）
   - 有 VERIFICATION 且 NOT PROVEN → `/refactor:verify <工作名>`（建议新会话）+ 待人工项提示
   - 全 PROVEN 未签收 → 「证明待签收（VERIFICATION.md 末尾签收块）」

## 输出

**对用户怎么说**：先说结论（做到哪了、下一步是什么、有没有卡住的地方），再给证据路径；用户可见文本不出现内部代号（枚举值 / 脚本名 / 环境变量），判定翻成结果语言（行为保持不变 / 还不能证明），需要指代时换成结果语言。

进度汇总 markdown：轨与阶段进度（一行一阶段：✅/⏳/未开始）+ 单元台账表 + 人工确认门状态 + 待你确认清单 + 下一步命令。只读，不改任何文件。
