# 自进化观测（Skill 使用观测方法论）

> 借鉴淘天天猫 AI 助手团队《AI Coding 工程化》方法论（AI Coding 部分，非重构部分）。
> 本文件是 ainmm **PA5 自进化**的工程实现——把「系统越用越好」从模糊感知变成**数据驱动**：采集 skill 使用数据 → 算 5 个指标 → 出观测报告 → 反馈调优 skill 体系。
> 执行入口：`ainmm:ainmm-observation` skill。数据采集基建：`/ainmm:init` 默认脚手架（`.claude/observation/`）。

## 1. 观测闭环（飞轮）

```
设计/范式（长期决策、知识资产）
      │  抽出范式、编码进 Skill
      ▼
Skill 矩阵（SKILL.md + 锚定路径）
      │  agent 按 description 触发
      ▼
agent 执行
      │  Hook 采集（4 类日志）
      ▼
.claude/observation/logs/（skill-usage / prompts / commit-snapshot / edits）
      │  月度跑一次分析
      ▼
观测报告（5 指标 + 反馈建议）
      │  调优
      ▼
回到设计/范式/Skill description（闭环）
```

飞轮转起来的前提是**每一环都在**：范式没写成文档 → Skill 没素材；Skill 没采集数据 → 报告没依据；报告没反馈 → 调优无从下手。**没有数据就没有反馈回路，整个飞轮转不起来。**

## 2. 五个 skill 使用指标

| 指标 | 定义 | 数据来源 | 无 hook 日志时（近似 + 局限） |
| --- | --- | --- | --- |
| **使用频率** | 各 skill 被启动/调用的次数 | `.claude/observation/logs/skill-usage.log` | git 提交里改动 skill 锚定文件的次数（低估，标注） |
| **意图触发** | 用户表达了 skill 覆盖的场景但 agent 没触发该 skill | `.claude/observation/logs/prompts.log`（sha256 摘要）+ skill description 关键词 | 无法精确计算，标注"建议确认 init 观测脚手架已装" |
| **落地率** | skill 启动后 6h 内是否产生 commit | `skill-usage.log` + `git log` | 用 memory/git 痕迹推断（不可靠，标注） |
| **绕过率** | commit 改了 skill 锚定路径但当天无该 skill 启动记录 | `skill-usage.log` + `git log`（锚定路径比对） | 纯 git 比对锚定路径可近似，误判率高，标注 |
| **GAP** | agent 的 Edit/Write 是否落到 commit（模型输出 ≠ 实际落地） | `edits.log` + `git log` | 无法精确计算，标注"建议确认 init 观测脚手架已装" |

**口径原则**：
- 报告开头**如实声明数据来源 + 时间窗 + 局限**（哪些指标是近似、哪些算不准），不拿近似冒充精确。
- 无 hook 日志时，三个算不准的指标（意图触发/落地率/GAP）标注「无法计算，确认 `/ainmm:init` 观测脚手架是否已装」。
- 绕过率的原因假设要给出（description 不够主动 / 小改不值得走 skill），不下结论归因个人。

## 3. Hook 基建（数据采集）

### Claude Code 事件 → 4 类日志

| 事件 | 记入日志 | 内容（脱敏） |
| --- | --- | --- |
| `SessionStart` / `UserPromptSubmit` | `prompts.log` | prompt 的 **sha256 摘要** + 长度，**不记明文** |
| `PreToolUse`（`Skill` matcher） | `skill-usage.log` | 时间戳 + skill 名（不记参数） |
| `PreToolUse` / `PostToolUse`（`Edit`/`Write` matcher） | `edits.log` | 目标文件路径（不记内容） |
| `Stop` | `commit-snapshot.log` | 会话结束 + reason |
| `PreCompact` | `commit-snapshot.log` | 上下文压缩 + context_size |

落盘 `.claude/observation/logs/`。参考实现：`ainmm-observation/references/scripts/obs-capture.sh`（由 `ainmm:init` **默认复制**到项目 `.claude/observation/scripts/`，并把 hook 注册进项目 `.claude/settings.json`）。

### 数据隐私红线（采集即责任）

- **只记聚合字段**（skill 名 / 工具名 / 文件路径 / prompt 摘要），**不记 prompt 明文 / 代码内容 / 敏感字段**。
- 日志文件权限收紧（默认 600），路径不提交 git（`.claude/observation/logs/` 加 `.gitignore`）。
- 报告输出同样只出聚合指标 + 文件路径，不引用任何 prompt 原文。
- 采集 telemetry 的项目，第一天就想清楚数据治理——这是硬约束，不是可选项。

## 4. 观测报告（模板 6 段 + 反馈建议）

```markdown
# Skill 使用观测报告
> 数据来源：<hostname> / <时间窗> / <局限声明（哪些指标近似/算不准）>

## §0 数据来源
## §1 使用频率
（哪些 skill 真在用 —— 表格：skill / 次数 / 趋势）
## §2 意图触发缺口
（哪些 skill description 可能没被触发 —— 结合 prompts 摘要 + 描述关键词）
## §3 落地率
（skill 启动后 6h 内 commit 比例 —— 高/中/低，标注局限）
## §4 绕过率
（commit 改了 skill 锚定路径但未启动 —— 列具体文件 + 原因假设）
## §5 GAP
（agent Edit/Write vs 实际 commit —— 模型输出 ≠ 实际落地，分三类：重写/手补/放弃）
## §6 反馈建议
（调哪个 description / 反模式分级怎么调 / 补哪个 hook / 新增或合并 skill）+ 调优台账
```

**原则：敢于摊开数据。** 落地率低、绕过率高、GAP 大——这些「不健康」指标比「用了多少次 skill」更有价值，因为它们暴露问题。月度复盘的 90% 价值在问题里。好的、不好的、灰色的都摊开讲，不粉饰。

## 5. 反馈回路

报告建议 → **用户确认** → 落盘调优：

- 调 skill **description**（按 §6 两段式边界写法）——描述不主动是绕过率的主因。
- 调**反模式分级**（P0/P1/P2 上下挪）——过严降使用率，过松漏拦截。
- **补 hook**（采集缺口：意图触发/GAP 算不准时补 `UserPromptSubmit`/`edits` 采集）。
- 新增/合并/下线 **skill**（使用频率≈0 或与现有重叠的）。

**维护 owner**：skill / hook / 报告需要 owner。无人维护飞轮必停——月度 1-2 人天是真实成本，不是可选项。

## 6. description 调优准则（两段式边界声明）

skill description 是「70% 的工作」——难的不是内容，是让 agent 在正确场景**想到**用它。**description 不是关键词堆叠，是边界声明**：

```
什么时候该触发（用户会自然说的场景词）
+
什么时候不该触发（边界外场景，防过度触发）
```

写「什么场景该触发」+「什么场景不该触发」两段，**明确边界比堆关键词有效**。边界太宽 → 过度触发，开发者烦、长期降低主动使用率；边界太窄 → 漏触发，skill 形同虚设。当前策略倾向「宁可漏触发也不过度触发」。

## 7. 反模式分级（P0 / P1 / P2）

陷阱/反模式清单按严重度分级，**「严」和「好用」冲突，需要持续微调**：

| 级别 | 含义 | 落点 |
| --- | --- | --- |
| **P0** | 必须拦截（不知道就会写错、且后果重） | `.claude/rules/known-bad-patterns.md` 红线精选（自动加载，~100 行） |
| **P1** | 提醒不强拦（该注意但不致命） | `.claude/pitfalls/<stack>-pitfalls.md` 完整清单（按需读） |
| **P2** | 仅 review 时建议（风格/倾向） | review 检查项 |

范式过严（全条目强校验）会让开发者觉得「用 skill 比手写还累」，落地率下降；分级后（P0 拦、P1 提醒、P2 建议）使用率回升。**范式是给人用的，不是给人受罪的。**

## 自检（观测报告交付前）

- [ ] 报告开头声明了数据来源 + 时间窗 + 局限（哪些指标是近似/算不准）。
- [ ] 5 个指标都有数据支撑，无 hook 的标注了「建议确认 init 观测脚手架」。
- [ ] 未输出任何 prompt 明文 / 代码内容；日志路径权限说明到位。
- [ ] 不归因个人（只讲机制/指标），绕过率给了原因假设。
- [ ] 反馈建议可执行（具体到调哪个 description / 哪条分级），且标了「需用户确认」。
