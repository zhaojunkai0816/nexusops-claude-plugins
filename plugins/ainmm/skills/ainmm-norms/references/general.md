# 通用 / 协作陷阱清单

> 跨技术栈的公共陷阱（commit / 协作流程 / Claude Code workflow）。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `ainmm:initialize` 探索代码库提取填实到项目 `.claude/rules/`，不在此。

## commit

### commit 禁 AI 署名 trailer
- ❌ 末尾加 `Co-Authored-By: Claude ...` / `🤖 Generated with [Claude Code]` / `Generated-by:`
- ✅ 正文结束即结束，无任何 trailer；commit message 中文 + conventional-commits
- **为什么**：项目规范明确禁止，**覆盖 Claude 的默认署名行为**。
- **脚本兜底**：`scripts/check-ai-signature.sh`（commit-msg hook）剥自动注入项 + 拦截剩余 AI 署名——LLM 遵守是第一道，脚本是兜底（Cursor 等环境会自动注入，光靠自觉拦不住）。

### 提交最小化，禁夹带无关改动
- ❌ 修一个 bug 顺手重排全文件格式、改无关命名、夹带别的半成品改动——diff 膨胀到 review 无法聚焦，出问题无法精准 revert
- ✅ 一个提交一个意图：只含本任务必需改动；发现无关问题记 TODO / 另开任务，不顺手修；大面积机械格式化单独提交
- **为什么**：最小 diff 是 review / revert / blame 的前提——夹带让「这次提交到底改了什么」不可判定，无关改动混入后问题定位与回退粒度全被污染。
- **无脚本兜底**：「任务相关」是语义判断，机械化门禁误报高，靠本红线 + review 门把关（代码改动范围超出任务即打回）。

## 协作流程

### 协作流程偏航（触发即停）

详见 [collaboration-contract.md](collaboration-contract.md)。

- ❌ 绕过「成功标准」直接谈总目标 → ✅ 每步给可验证标准（编译过 / 测试绿 / `code==0`）
- ❌ 不读 rule / memory / 代码就改（如没看 known-bad-patterns 就写 `javax`）→ ✅ 先读相关约束
- ❌「应该」「大概」「通常」替代证据 → ✅ 客观证据（Gate 跑过）
- ❌「这块改完了」当「整个需求完成了」→ ✅ 所有单元 + 所有 Gate 都过
- **为什么**：偏航 = 脱离契约，AI 产出不可预测。详见 D4 协作契约 rule。

## Claude Code workflow

### workflow 子 agent 写文件被权限拒（AbortError，非脚本错）
- ❌ 手写 workflow 脚本让 subagent `agent()` 调 `Write` 写产出物（如 spec 文档）→ workflow 在后台跑、权限提示无法交互确认 → `AbortError: The user doesn't want to proceed with this tool use` → 整条 workflow 失败，journal 只有 `started` 没 result
- ✅ **验证过的正解（方案 B）**：subagent **不碰文件系统**，产出内容经 schema 字段返回（如 `spec_content`/`report_content`/`plan_content`），workflow 把内容传给下游 agent（当字符串）或 return 给主会话，**由主会话（有交互权限）统一落盘**。下游 agent 不读文件、读 workflow 传入的字符串——这同时保证独立会话质检（reviewer 只看内容，不看 analyst 产出过程）。
- ✅ 应急修法（已弃用，改方案 B）：从 transcript 的 `tool_use.Write.input.content` 抠被拒内容、主会话 `Write` 落盘——能救但不可持续，每次失败都得人工抠
- ✅ 未验证的备选：subagent 定义加 `permissionMode: acceptEdits`（文档说 workflow 子 agent 始终 acceptEdits 并继承允许列表，但项目 settings 若覆盖写权限仍可能拦，未实测）
- **为什么**：workflow 子 agent 在后台独立 context 跑，权限提示没有交互终端可确认，被拒即 AbortError。这不是脚本逻辑错——script 没问题、subagent 产出也对，纯粹是权限交互在非交互通道失效。方案 B 把"写文件"这个需要权限的动作移出 workflow 子 agent、归主会话，从根上避坑。且 workflow 脚本本身无文件系统访问（文档约束），本来就不能在脚本里 Write。诊断：看 transcript 末尾 `tool_result.is_error=true` + 错误信息含 "user doesn't want to proceed" = 权限拒，非 bug。
