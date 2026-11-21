# 通用 / 协作陷阱清单

> 跨技术栈的公共陷阱（commit / Claude Code workflow；协作偏航指向 collaboration-contract）。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `ainmm:initialize` 探索代码库提取填实到项目 `.claude/rules/`，不在此。

## commit

### commit 署名：原生 AI 署名放行，禁编造人类身份
- ❌ 模型在 commit message 里编造人类身份署名（`Co-Authored-By: 张三 <...>`——人没参与却署名，拉人背锅）
- ✅ 工具自署的原生 AI 署名（`Co-Authored-By: Claude ...` 等生成标记）保持原样不动；人类身份只有真实共同参与（结对/review）才署；commit message 中文 + conventional-commits
- **为什么**：原生 AI 署名是跨工具溯源的显示层（哪个工具产的，clone 即查），剥掉反而丢信息（插件仓 ADR-20261121）；编造人类身份是责任伪造，唯一要拦的形态。
- **脚本兜底**：`scripts/check-ai-signature.sh`（commit-msg hook）跑 `nexusops-rules commit`——原生署名放行，`signature-unknown-identity`（W 提醒）对不在已知 AI 工具清单内的身份提醒确认；同时注入 `Provenance-Session` 溯源键（`rules.provenance.enabled: true` 时）。

### 提交最小化，禁夹带无关改动
- ❌ 修一个 bug 顺手重排全文件格式、改无关命名、夹带别的半成品改动——diff 膨胀到 review 无法聚焦，出问题无法精准 revert
- ✅ 一个提交一个意图：只含本任务必需改动；发现无关问题记 TODO / 另开任务，不顺手修；大面积机械格式化单独提交
- **为什么**：最小 diff 是 review / revert / blame 的前提——夹带让「这次提交到底改了什么」不可判定，无关改动混入后问题定位与回退粒度全被污染。
- **无脚本兜底**：「任务相关」是语义判断，机械化门禁误报高，靠本红线 + review 门把关（代码改动范围超出任务即打回）。

## 协作流程

偏航检测与协作契约条目归 [collaboration-contract.md](collaboration-contract.md)（项目侧 `.claude/rules/collaboration-contract.md`，自动加载），本文件不重复——两处同时加载时同一条会过两次上下文。

## Claude Code workflow

### workflow 子 agent 写文件被权限拒（AbortError，非脚本错）
- ❌ 手写 workflow 脚本让 subagent `agent()` 调 `Write` 写产出物（如 spec 文档）→ workflow 在后台跑、权限提示无法交互确认 → `AbortError: The user doesn't want to proceed with this tool use` → 整条 workflow 失败，journal 只有 `started` 没 result
- ✅ **验证过的正解（方案 B）**：subagent **不碰文件系统**，产出内容经 schema 字段返回（如 `spec_content`/`report_content`/`plan_content`），workflow 把内容传给下游 agent（当字符串）或 return 给主会话，**由主会话（有交互权限）统一落盘**。下游 agent 不读文件、读 workflow 传入的字符串——这同时保证独立会话质检（reviewer 只看内容，不看 analyst 产出过程）。
- ✅ 应急修法（已弃用，改方案 B）：从 transcript 的 `tool_use.Write.input.content` 抠被拒内容、主会话 `Write` 落盘——能救但不可持续，每次失败都得人工抠
- ✅ 未验证的备选：subagent 定义加 `permissionMode: acceptEdits`（文档说 workflow 子 agent 始终 acceptEdits 并继承允许列表，但项目 settings 若覆盖写权限仍可能拦，未实测）
- **为什么**：workflow 子 agent 在后台独立 context 跑，权限提示没有交互终端可确认，被拒即 AbortError。这不是脚本逻辑错——script 没问题、subagent 产出也对，纯粹是权限交互在非交互通道失效。方案 B 把"写文件"这个需要权限的动作移出 workflow 子 agent、归主会话，从根上避坑。且 workflow 脚本本身无文件系统访问（文档约束），本来就不能在脚本里 Write。诊断：看 transcript 末尾 `tool_result.is_error=true` + 错误信息含 "user doesn't want to proceed" = 权限拒，非 bug。
