# agile-dev 交付链 mod（指挥台 → 操作台）待办

> 来源：2026-10-21 设计会话。基底是 mod-opportunities §2④（旗舰件），前两件（①CRG ②观测采集）经验已攒齐。
> 用户裁定（2026-10-21）：**交互能力放开**——面板 Button 可直接驱动操作（CRG「立即检查」已是实例）、`$.ui.ask` 可弹对话框，mod 设计空间是「进程内操作台」不是「观察+确认」；P3 操作台真做，不做「暂缓」处理。
> 原则：三档各自独立发版、独立可用；纯 observe 层零拦截零协议改动先行；交互操作必须显式点击才执行 + fail-open。
> 状态图例：[ ] 待办 · [~] 进行中 · [x] 完成 · [-] 搁置（含原因）

## P1 指挥台（纯 observe，零拦截）—— agile-dev 1.4.0 → 1.5.0

- [ ] **P1.0 前置验证**（`claude --plugin-dir plugins/agile-dev` 热重载真机，别让设计建立在未验证假设上）：
  - `skill.prompt` 对 skill 文件（agile-dev:design/director 的 SKILL.md）的展开是否触发、`e.skill` 取值形态（带不带命名空间）。
  - `$.agent.list()` 状态时效与字段；`turn.complete` 的 agentId 与 spawn 结果 agentId 是否同源（②已验，复核即可）。
- [ ] **P1.1 信号三层**（`hooks/register.ts` + `hooks/hooks.json` 加 `modules` + tsconfig，三件套同 ①②）：
  - 锚点层（确定事实）：`skill.prompt`（skill=agile-dev:design|director）→ 链启动；specId 从展开文本正则提取首参（**只提 id 不落正文**，隐私同 ② dom 分桶模式）。
  - 时间线层（确定事实）：`agent.spawn` subagentType 序列（每次 spawn 一行：角色/起止/token/live 状态）+ `turn.complete` per-agent token 聚合（agentId→类型→阶段，主循环 token 也计）+ `$.agent.list()` 实时状态 + `tool.call`(Write/Edit) 到 `.claude/specs/<specId>/**` 的产物感知。
  - 投影层（解释推断）：带游标状态机把时间线映射到管道（director 技术链：需规校验→方案→编码→合规审⇄返工→质量审⇄返工→部署→测试；design：脑暴→汇总→评审→落盘）；返工轮=游标过 4a/4b 后再 spawn developer + 同 reviewer 重复 spawn（director 技术链规则里是确定语义）；**映射不确定（director 乱序/@单角色散调）回退时间线视图，不硬编管道**。
  - reviewer verdict：`turn.complete` e.answer 正则提取 PASS/CONDITIONAL_PASS/FAIL/block（只取一个 token 丢弃正文）。
- [ ] **P1.2 链生命周期**：新命令展开替换旧链 / session.end / 空闲超时（agent list 全空 + N 分钟无 spawn）→ 结束；状态行清、面板保留终态。
- [ ] **P1.3 呈现**（复用 CRG 1.3.0 仪表盘范式）：
  - 状态行常亮（链活跃时）：`dev#story-x · 质量审 第2轮返工 · ⏱18m · 120k tok`；完成态 `✓ … · 7 阶段 · 210k tok · 返工2轮`。
  - `/chain` 侧栏面板：总览条 → 管道行（●✓○▲ 三重编码）→ 角色时间线（并行并列）→ 门控小节（两段评审轮次 + verdict + 3 轮上限倒计）→ 产物路径清单；`$.store` 开过面板跨会话恢复、`r` 键刷新。
  - toast：FAIL/block/3 轮停下问用户/敏感路径等拍板时弹（长链十几分钟，拉回注意力比面板更实用）。
- [ ] **P1.4 测试与发版**：harness fixture 驱动全链 spawn/turn 序列（architect→dev×2 并行→spec FAIL→dev 返工→spec PASS→code-reviewer block→dev→PASS→devops→tester），断言管道映射/返工计数/阶段 token/verdict/收尾清理；`claude plugin test` + `validate` + manifest-check + 版本同步（1.4.0→1.5.0）。
- [ ] **P1.5 文档**：agile-dev README mod 节 + 版本基线（CLI v2.1.287+ / 面板 VS Code v2.1.299+ / 旧版忽略 modules）；mod-development-notes 执行记录；mod-opportunities §2④ 更新。

## P2 增强（observe + fs 读，按 P1 实跑反馈定优先级）

- [ ] verdict 从 `check_reports/*.md` 文件读（ground truth，替代 answer 正则；`$.session.cwd()` 拼绝对路径 + clock 轮询）。
- [ ] 产物清单 `$.fs.list`（`.claude/specs/<specId>/` 下 plan/tasks/check_reports/test-coverage）。
- [ ] director 专属视图（无固定管道，时间线为主 + 角色分组）。
- [ ] design 链标识：story id 从 Write 路径（`docs/requirements/...story-<id>.md`）捕获补显。

## P3 操作台（交互，真做——放开的裁定）

- [x] **P3.0 练手前置**：CRG 面板交互件——✅ 落地 2026-10-21（code-review-graph 1.4.0）：每仓 [同步/建图/重建]（显式点击直接跑，幂等增量/全量按状态选）+ [诊]（`$.ui.ask` 弹窗选 status/全量重建/取消，无人应答 fail-open 不动）+ 未接仓发现与 [接入]（register+build+写 yaml repos）+ 底部输出区 + 同仓运行中护栏 + toast；测试 24/24。经验：按钮→ask→process.run→toast/输出区 范式成立；agile-dev P3 直接套用（安全操作直跑、链语义操作走 `$.prompt.submit` 注入的红线不变）。
- [ ] **P3.1 面板操作按钮**（不改变链语义的安全操作）：
  - 中止链：`$.turn.abort`（需 `$.ui.ask` 二次确认；abort 语义清晰不产生主会话认知分叉）。
  - 立即刷新 / 跳产物目录查看。
- [ ] **P3.2 门控决策按钮化**（改变链语义的操作，走注入而非旁路）：
  - 3 轮上限仍 FAIL / 敏感路径交付时：面板按钮 → `$.ui.ask`（[返工][停下问用户][继续]）→ 用户选择经 `$.prompt.submit` 以 mod 名义注入主会话（主会话感知、命令规则不被旁路）。
  - 红线：**禁**按钮直接改世界状态绕过主会话（如直接 `$.agent.spawn` 重跑 developer）——会让命令文本与现实现实分叉；mod 发起的动作必须让编排者（主会话）知道。
- [ ] **P3.3 危险面纪律**：mod 以用户权限运行无沙箱，按钮动作 = 任意代码执行入口——动作保持显式点击才执行、onPress 不顺手干别的、危险操作二次确认 + fail-open。

## 关联与不做

- ②（ainmm 观测 mod）已全局入账 agent-spawn/turn——**④ 不重复写台账**，只做会话内呈现态；rounds-to-pass 等链路指标以后在 obs-report.py 报告侧从既有台账算。
- ③（风险命令拦截）仍独立排期，与 P3 共享交互/fail-open 经验；④ P3 不等 ③ 全落地（CRG 练手件即可满足前置）。
