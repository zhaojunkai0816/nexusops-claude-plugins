---
description: 独立验证（手动触发，建议新会话跑）。执行者不给自己开证明——本命令在独立上下文重推导证据：每单元删构建产物后全量重跑测试（留 JUnit XML，模型手填计数不作数）、重录 test-runs.json 账本、跑 trace_rules.py 暴露 P0 规则背书缺口、复核新旧比对用例、跑 proof_pack.py 按固定规则算逐单元判定（PROVEN / PARTLY / NOT PROVEN）；不软化措辞不改判定不代答人工项（差异接受与签收留白给人）；NOT PROVEN 每条原因转一条可执行下一步。当用户要「验证重构保真/出证明/核这个重构能不能交付/复验」时使用。不要用于：基线录制与补测（归 @refactor:test-engineer）、返工修复（归 @refactor:refactor-executor）、日常 diff 审查（走 code-review）。
argument-hint: "<工作名> [单元名]，如：order-refactor payment；只验一个单元可只写单元名"
allowed-tools: Agent, Skill, Read, Bash, Grep, Glob, ToolSearch, mcp__code-review-graph, TodoWrite, AskUserQuestion
---

# /refactor:verify —— 独立验证（证明协议执行）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

你以独立验证者身份执行验证协议。**在全新会话跑本命令最理想**：执行过程的任何报告/笔记/口述计数对你不作数，一切从原始证据重推导。方法论真相源：`refactor:refactor-method` 先加载（MANDATORY），验证纪律在其 `references/proof-protocol.md`（Read 读，MANDATORY——未加载不开始）。

**进度跟踪**：开工先用 TodoWrite 按执行序固定步骤建任务清单——进入某步置 in_progress、完成即置 completed，让用户全程看得到进度。

## 前置

1. 定位工作区：`<工作区根>/.claude/refactor/<name>/`——工作名从用户话里取，没说且只有一个工作区就用它，多个并存 → AskUserQuestion 问；缺 `INTENT.md` 或什么都没建 → 不验证，如实说并指向 `/refactor:start` 的对应阶段
2. 读 INTENT（轨/保真口径）+ PLAN（单元/映射）+ UNITS（台账）；用户点名某单元就只验该单元，判定仍从当前证据全量重算
3. 项目真实测试命令优先（未定义如实标待确认，不阻塞、不凭记忆）
4. 安全检查：跑老代码前读其配置——连的不是本机/一次性实例就停下问；老代码一律 **scratch 副本**运行，绝不写老仓；起过的进程收尾前停掉并说明

## 执行序（协议固定步骤）

1. **重跑测试**：逐单元清构建产物/缓存（`target/`、`build/`、`__pycache__/`、`.pytest_cache/`、`node_modules/.cache/` 或栈 clean 命令）→ 跑**全量**套件（Maven 加 `-Dmaven.test.failure.ignore=true` 收集全量再判）→ JUnit XML + `2>&1 | tee` 原始日志落 `evidence/<unit>/`。环境性失败（缺工具/沙箱限制）也是失败：suite 记 `skippedReason` 说明——**执行 0 条不是通过**。
2. **重录账本**：`evidence/test-runs.json` 一次写就（schema 见 `scripts/proof_pack.py` 头注释）——每条 suite/canary 给真实结果文件路径；老侧没跑成 → `legacy.ran=false` + 原因，不装跑过；比对账（comparisons）指向各单元 cases 文件。
3. **规则追踪**：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/trace_rules.py" <工作区根> $name` → P0 缺口如实暴露，只报告不补测。
4. **比对复核**：dev/fresh 用例集重跑新侧（老侧输出是录好的基线；基线缺失如实记 `baseline.json` 缺口）；cases 文件禁改（考卷），发现被改过如实报告。
5. **判定**：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proof_pack.py" <工作区根> $name` → 逐单元判定（脚本算，你不口算；`exit 1` = 未 PROVEN，是有效产出不是故障）。
6. **呈现**：判定汇总（脚本原文照录）+ 逐单元原因 + P0 覆盖表 + 本证明不覆盖什么 + 待人工处置（差异接受/签收**全部留白**）。

## 不可代答（零例外）

不软化措辞、不改判定、不修测试、不删 skip、不编辑输出与 cases 文件、不手填计数；认为规则/判定有误 → 说出来，文件保持原样。差异接受写 `approvedDifference`、签收勾选——都是人的动作。

## 输出

**对用户怎么说**：先说结论（每个单元是「行为保持不变」还是「还不能证明」，为什么），再说可复核的证据（测试结果文件 / 命令），最后给下一步；用户可见文本不出现内部代号（PROVEN / NOT PROVEN / P0 / leftOut 等内部枚举），产物文件里保留。

验证报告 markdown（VERIFICATION.md 已由脚本落盘，你负责呈现）：先给一张表，逐单元写人话判定（通过 / 未通过 + 原因 + 下一步）→ 再附脚本原文与证据路径（判定汇总、逐单元原因、P0 覆盖、不覆盖清单）→ 最后是下一步命令清单 + 置信度；每条未通过的原因对应一条可执行动作：

- 缺测试 → 返回 `/refactor:start` S5，test-engineer 补钉
- 测试失败/差异 → 单元回炉 S6，executor 只核上轮问题点
- 基线型手填 → 基线重测重录
- 老侧被碰 → 立即停报用户，这是红线不是返工项
