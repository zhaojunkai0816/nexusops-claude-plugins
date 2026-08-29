# 自进化观测（Skill 使用观测方法论）

> 借鉴淘天天猫 AI 助手团队《AI Coding 工程化》方法论（AI Coding 部分）。原文：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g
> 本文件是 ainmm **PA5 自进化**的工程实现——把「系统越用越好」从模糊感知变成**数据驱动**：插件级 hook 跨项目采集 → 全局台账 → 插件库维护视角报告 → 反馈调优 nexusops-plugins 的 skill 体系。
> 执行入口：`ainmm:ainmm-observation` skill。

## 0. 架构决策：为什么是插件级 + 全局台账

观测对象是**插件库的 skill 体系**，不是某个项目——这决定了采集架构：

| | 淘天原方案 | ainmm 实现（≥0.11） |
| --- | --- | --- |
| 语境 | 团队共用一套 skill，对单一 framework 仓 | 公共插件市场，skill 装到任意项目 |
| 采集单元 | 项目（`.agent/hooks/` per-repo） | **插件**（plugin 级 hook，装到哪采到哪） |
| 存储 | 项目本地日志 | **全局台账** `~/.claude/observation/events.log`，跨项目聚合 |
| 绕过判定基准 | 范式定义的目录锚定路径 | **文件类型**（编辑 `*.java` 无 java skill 触发 = 绕过），不依赖项目结构 |

维护者一个人在 N 个项目的会话，聚合起来就是对插件库的观测语料；将来推给团队，数据密度只会更高。

## 1. 观测闭环（飞轮）

```
设计/范式（长期决策、知识资产，落 nexusops-plugins 各插件 references）
      │  抽出范式、编码进 Skill
      ▼
Skill 矩阵（nexusops-plugins 各插件 SKILL.md + description）
      │  agent 按 description 触发（装了插件的项目里）
      ▼
agent 执行
      │  插件级 hook 采集（6 类事件 → 全局台账）
      ▼
~/.claude/observation/events.log（跨项目聚合）
      │  周期性跑一次 ainmm:ainmm-observation
      ▼
观测报告（5 指标 + 反馈建议，落 ~/.claude/observation/reports/）
      │  用户确认后调优
      ▼
回到 nexusops-plugins 的 description / 反模式分级 / skill 取舍（闭环）
```

飞轮转起来的前提是**每一环都在**：没有台账就没有报告依据；报告没反馈就无从调优。**没有数据就没有反馈回路，整个飞轮转不起来。**

## 2. 五个指标（插件库维护视角）

| 指标 | 定义 | 数据来源 | 口径与局限 |
| --- | --- | --- | --- |
| **使用频率** | 各 skill 触发次数（按 sid 近似会话数） | 台账 `skill` 行 | 直接统计；同秒重复条目（重试/重复加载）去重后再计数，标注口径 |
| **死 skill** | 时间窗内零触发的 skill | 台账 + nexusops-plugins 插件清单 | 合并/下线候选；区分「装了但零触发」与「未安装场景」 |
| **绕过率** | 会话编辑了某类型文件但无对应栈 skill 触发 | 台账 `edit-post` 行（按扩展名 .java/.tsx/.py 分桶）× 该 sid 的 `skill` 行 | 按文件类型判定，不依赖项目锚定路径；跨仓工作天然覆盖（cwd 在台账里） |
| **过度触发** | skill 触发了但该会话无相关类型编辑 | 台账 `skill` 行 × `edit-post` 分桶 | description 边界太宽的信号（反模式八关心的问题） |
| **意图触发缺口** | 用户表达了 skill 覆盖场景但 agent 没触发 | **受限**：prompt 只记 sha256 摘要 | 隐私红线（不记明文）与该指标需求矛盾——只能列「该类型工作会话零触发」清单，**看不到原因**（漏触发 vs 故意绕开 vs 小改不值得），原因需结合用户回忆判断，如实写进局限声明 |

次级指标（需要时才算，涉及逐仓 git 查询，成本高）：

- **落地率**：skill 启动后 6h 内对应 cwd 仓库是否产生 commit——台账 `skill` 时间戳 × 该 cwd 仓 `git log`。
- **GAP**：`edit-post` 的文件 vs 该仓实际 commit 的文件（模型输出 ≠ 实际落地，分重写/手补/放弃三类）。

**口径原则**：
- 报告开头**如实声明数据来源 + 时间窗 + 局限**（哪些指标近似、哪些算不准），不拿近似冒充精确。
- 意图触发的局限必须写明（哈希看不到原因）；绕过率给原因假设，不下结论归因个人。

## 3. Hook 基建（插件级采集）

### 6 类事件 → 全局台账

注册在 `plugins/ainmm/hooks/hooks.json`（plugin 级，装了 ainmm 的项目自动生效，无需任何项目侧配置）：

| 事件 | 台账 event | 内容（脱敏） |
| --- | --- | --- |
| `SessionStart` | `session-start` | 会话开始 + source（startup/resume/clear） |
| `UserPromptSubmit` | `prompt` | prompt 的 **sha256 摘要 + 长度**，**不记明文** |
| `PreToolUse`（`Skill`） | `skill` | skill 全名（`插件:skill`），不记参数 |
| `PostToolUse`（`Edit\|Write\|NotebookEdit`） | `edit-post` | 目标文件路径（**编辑成功**，绕过率/过度触发用这行算） |
| `Stop` | `stop` | 会话结束（会话边界） |
| `PreCompact` | `compact` | 上下文压缩 + trigger |

> 0.11.1 起撤销 `PreToolUse`（Edit\|Write\|NotebookEdit）挂载：PreToolUse 是同步阻塞的——每次文件编辑都先付一次 python 冷启动（实测 ~160ms），重度重构会话累计 10-30s，而「想编辑 vs 编辑成功」的区分分析价值很低（PostToolUse 事件本身就意味着编辑发生了）。历史台账里的 `edit-pre` 行仍保留、报告按 event 过滤不受影响。

台账：`~/.claude/observation/events.log`，单文件多事件，行格式 `时间戳 | event | sid(8位) | cwd | 载荷`——cwd 列是跨项目聚合与绕过判定的关键。采集脚本：`plugins/ainmm/scripts/obs-capture.py`（纯 Python 单文件，stdin 直读 hook payload，杜绝旧版 bash heredoc 吞 stdin 的陷阱）。

**运维**：目录 700 / 文件 600；超 10MB 轮转切 `events.log.1`（保留一代）；`~/.claude/.env` 设 `AINMM_OBS_ENABLED=false` 可全局关闭（默认开）。依赖 python3。

> 历史注记：≤0.10 曾用 per-project 脚手架（init 往项目拷 obs-capture.sh + 注册项目 settings.json hooks，4 类日志散在各项目），无法跨项目聚合、且与「插件库是观测对象」错位，0.11 起废弃——init/update 负责清理旧脚手架。

### 数据隐私红线（采集即责任）

- **只记聚合字段**（skill 名 / 工具名 / 文件路径 / prompt 摘要 / cwd），**不记 prompt 明文 / 代码内容 / 敏感字段**。
- 台账与报告都在 `~/.claude/` 下（目录 700 / 文件 600），**不进任何 git**。
- 报告输出只出聚合指标 + 文件路径，不引用任何 prompt 原文。
- 采集 telemetry，第一天就想清楚数据治理——这是硬约束，不是可选项。

## 4. 观测报告（模板 6 段 + 反馈建议）

```markdown
# Skill 使用观测报告（<YYYY-MM>）
> 数据来源：~/.claude/observation/events.log（全局台账）/ 时间窗 / 局限声明（意图触发只能看 gap 不能看原因等）

## §0 数据来源与局限
## §1 使用频率
（哪些 skill 真在用 —— 表格：skill / 触发次数 / 覆盖会话数 / 覆盖项目数）
## §2 死 skill 清单
（零触发 skill —— 合并/下线候选，区分「未安装场景」）
## §3 绕过率
（编辑了 .java/.tsx/.py 但无对应栈 skill 的会话 —— 列会话 + 项目 + 文件类型 + 原因假设）
## §4 过度触发
（skill 触发但无相关编辑的会话 —— description 边界太宽信号）
## §5 意图触发缺口（受限）
（该类型工作会话零触发清单 —— 原因需用户回忆补充：漏触发/故意绕开/小改不值得）
## §6 反馈建议
（调哪个 description / 哪个 skill 合并下线 / 反模式分级怎么调）+ 调优台账
```

**原则：敢于摊开数据。** 绕过率高、死 skill 多、过度触发——这些「不健康」指标比「用了多少次 skill」更有价值，因为它们暴露问题。月度复盘的 90% 价值在问题里。

## 5. 反馈回路

报告建议 → **用户确认** → 落盘调优（都在 nexusops-plugins 仓库）：

- 调 skill **description**（按 §6 两段式边界写法）——描述不主动是绕过的主因，边界太宽是过度触发的主因。
- **合并/下线死 skill**（使用频率≈0 或与现有重叠的）。
- 调**反模式分级**（P0/P1/P2 上下挪）——过严降使用率，过松漏拦截。
- 调优后 `plugin.json` + `marketplace.json` 版本同步、push、重启 Claude Code 生效。

**维护 owner**：skill / hook / 报告需要 owner。无人维护飞轮必停——周期性跑一次报告是真实成本，不是可选项。

## 6. description 调优准则（两段式边界声明）

skill description 是「70% 的工作」——难的不是内容，是让 agent 在正确场景**想到**用它。**description 不是关键词堆叠，是边界声明**：

```
什么时候该触发（用户会自然说的场景词）
+
什么时候不该触发（边界外场景，防过度触发）
```

写「什么场景该触发」+「什么场景不该触发」两段，**明确边界比堆关键词有效**。边界太宽 → 过度触发，开发者烦、长期降低主动使用率；边界太窄 → 漏触发，skill 形同虚设。当前策略倾向「宁可漏触发也不过度触发」。台账的 §4 过度触发指标就是这条准则的数据校验。

## 7. 反模式分级（P0 / P1 / P2）

陷阱/反模式清单按严重度分级，**「严」和「好用」冲突，需要持续微调**：

| 级别 | 含义 | 落点 |
| --- | --- | --- |
| **P0** | 必须拦截（不知道就会写错、且后果重） | `.claude/rules/known-bad-patterns.md` 红线精选（自动加载，~100 行） |
| **P1** | 提醒不强拦（该注意但不致命） | `.claude/pitfalls/<stack>-pitfalls.md` 完整清单（按需读） |
| **P2** | 仅 review 时建议（风格/倾向） | review 检查项 |

范式过严（全条目强校验）会让开发者觉得「用 skill 比手写还累」，落地率下降；分级后（P0 拦、P1 提醒、P2 建议）使用率回升。**范式是给人用的，不是给人受罪的。**分级粒度随观测报告微调。

## 自检（观测报告交付前）

- [ ] 报告开头声明了数据来源（全局台账）+ 时间窗 + 局限（意图触发只能看 gap 不能看原因）。
- [ ] 5 个指标都有台账数据支撑；台账缺失/被关闭时如实报告无法观测的原因。
- [ ] 未输出任何 prompt 明文 / 代码内容；只出聚合指标 + 文件路径。
- [ ] 不归因个人（只讲机制/指标），绕过率给了原因假设。
- [ ] 反馈建议可执行（具体到调哪个 description / 哪个 skill 合并下线），且标了「需用户确认」。
