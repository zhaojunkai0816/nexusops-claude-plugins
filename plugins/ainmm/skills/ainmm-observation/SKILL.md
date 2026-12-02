---
name: ainmm-observation
description: "AINMM 自进化观测：跑 nexusops-observability report 对全局观测台账（~/.nexusops/observation，插件级 hook 采集）出维护视角报告（消费总览/死 skill/漏触发/过度触发候选）与调优建议。当用户要「自进化观测/月度观测报告/skill 使用频率/死 skill/漏触发/过度触发/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。"
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

> Windows 提示：`nexusops-observability` 是 Node CLI，需 Node ≥ 24 在 PATH 上。

对全局观测台账跑确定性报告，解释结果并给反馈建议，驱动 skill 体系数据化演进。

## 流程

1. 跑报告脚本（一切数字出自脚本，不凭记忆、不手算）：

   ```bash
   nexusops-observability report --since <YYYY-MM-DD>
   ```

   - 月度复盘传上月首末日，看最近 30 天省略 `--since`。
   - 默认读全局台账 `~/.nexusops/observation/`。
   - 用 `--ledger <目录>` 指定其他台账。
   - 只看某项目加 `--project <项目根路径>`。
   - 落盘加 `--out .claude/reports/ainmm/observation/skill-usage-<YYYY-MM>.md`。
   - CLI 缺失：`command -v nexusops-observability` 为空时如实报告无法观测的原因。
   - 安装指引：`npm i -g @nexusops/plugins-observability`（团队私有源）。
   - 台账不存在或恒空：检查 ainmm 是否启用、`/config` 面板是否关闭了 `AINMM_OBS_ENABLED`，如实报告无法观测的原因。
   - §5 无数据但 skill 行有：mod 未生效（ainmm <1.6 或 Claude Code <v2.1.287 或升级后未重启），如实标注，不影响 §1-§4。

2. 核对 §0 数据覆盖：

   - 插件快照/意图分桶覆盖率低（0.14 前旧格式会话占比高）：如实声明「本窗 §2-§4 可信度受限」，不硬凑结论。
   - mod 采集覆盖率低（升级后新会话少）：声明「§5 token 维度样本薄、跨口径不可环比」。
   - 覆盖率随新数据积累自然回升。

3. 解释补写 §7 反馈建议：

   - 结合 §1-§6 给可执行建议，处置方向见「反馈回路」「description 调优准则」两节。
   - 每条建议标注依据的指标行。
   - 标「样本不足」的行不下结论。

4. 落盘：`--out` 已写则把 §7 补进文件，否则全份写入 `.claude/reports/ainmm/observation/skill-usage-<YYYY-MM>.md`（项目内报告根，整根 gitignore）。用户未要求落盘则只在对话输出。

## 红线

- 报告只出聚合指标 + 文件路径，不输出 prompt 明文/代码内容。
- 台账、明细库在全局 `~/.nexusops/observation/`（`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖，700 / 600）。
- 报告在 `.claude/reports/ainmm/`。
- 均不进任何 git、不上传。
- 明细库仅本地按需人工查询（失败归因/意图回查），报告与建议不引用其明文。
- 不归因个人：只讲机制/指标。
- 漏触发/过度触发是候选信号不是定罪，处置前与用户确认，不自动改。
- 不手算指标：数字只出自 nexusops-observability report（可复现），模型只做解释。

## 前置：口径铁律

- 观测单元是插件，hook 装到哪采到哪。
- 台账落全局 `~/.nexusops/observation/`，按 cwd 区分项目。
- 报告由 `nexusops-observability report` 确定性生成（口径钉死，模型只解释）。
- 指标设计铁律：任何观测指标上线前，先拿真实台账验「这个数字能回答什么问题、分母是什么」，分母不清的指标不可判读，宁可不上线。

## 1. 指标（v2 维护视角）

口径由 `nexusops-observability report` 钉死，本 skill 只负责解释数字。

### 口径底线

- 样本底线：任何率值分母 < 20 会话标「样本不足」，不下结论。单人维护者数据密度低，宁可少说不可说错。
- 三类消费形态：
  - skill：mod skill-prompt 真实展开优先，快照 Skill 工具调用兜底。
  - skill-read：Read 直读 skill 目录文件，references 消费 + 绕过 Skill 工具的信号。
  - agent：mod agent-spawn 真实启动优先，快照 Agent/Task 调度兜底。
  - 同一秒同 skill 重试去重，双记去重口径见报告 §6 口径备忘。

### 指标表

| 指标 | 定义 | 数据来源 | 判读口径 |
| --- | --- | --- | --- |
| 消费总览（§1） | 三类消费形态各自次数与参与会话数 + agent offer/启动分母表 | skill-prompt/skill、skill-read、agent-spawn/agent、agent-offer 行 | 频率是背景板，价值在与其他指标交叉判读 |
| 死 skill（§2） | 窗口内插件快照并集中各插件 skill 清单，零触发且零直读者 | session-start plugins= 快照 | 装了才算，先排除「近期才装/场景少见」，合并下线需用户确认 |
| 漏触发候选（§3） | prompt 命中领域意图（dom 分桶），该领域 skill 零触发零直读 | prompt 的 dom= × skill/skill-read 行 | 意图 + 相关类型编辑 + 零触发才是重嫌疑，只意图命中可能只是随口一问 |
| 过度触发候选（§4） | skill 触发的会话里，既无该领域意图命中也无该领域扩展名编辑（双无） | skill 行 × dom= × edit-post 扩展名 | 双无 = 边界太宽信号，指向 description 边界段缺失 |
| Token 成本（§5） | 每 turn token（in/out/cache 读写）按归属、模型、会话聚合 | mod turn 行 | 成本大头定位与编排开销评估，仅 mod 会话在分母 |
| 上下文水位（§5） | 会话峰值 = max(turn 行 ctx=)（1.17.0 起采集） | mod turn 行 ctx= 字段 | 45%~55% 经验警戒线（非硬阈值），超线是「该开会话/该压缩」候选信号 |
| Harness 常驻成本（§5C） | r: 常驻资产累计暴露，s: 项目 skills 潜在体积 | session-start harness= 键（1.47.0 起） | 高暴露 + 零使用证据 + update 陈旧 → `/ainmm:eval` 高嫌疑抽检候选 |
| 产出归因（§5D，1.48.0+） | 会话产出 = head 快照对区间的 commit | session-start/stop/task 行 head= | 回答「token 烧出了哪些 commit」，区间含同期其他会话 commit |
| 工具失败与模式候选（§5E，1.48.0+） | 工具 err= 聚合 + nexusops-observability distill 三类候选（判据见报告 §5E 口径） | err= 字段 + distill-<日期>.md | 错误重复基线（调优前后可对比），候选不自动落盘 |

### 指标细则

- 意图分桶表内置在 `nexusops-observability`：domain → {skill 前缀, 关键词, 相关扩展名}。
- ASCII 关键词词边界匹配（java 不误命中 javascript、story 不误命中 history），中文子串匹配。
- 分桶表扩充插件库时同步维护，宁可漏报不可误报。
- 水位窗口已知模型（claude 系）判占比：含 [1m] 记 1M，否则 200K。
- ctx= 即末次响应瞬时上下文。
- 窗口未知模型只列绝对值不判 %，无 ctx 的旧行（1.17.0 前或零响应）不进水位。
- 上下文水位阈值 45%~55% 是外部经验口径（近似窗口、系统提示差异未计入），随自观测数据校准。
- 5C 的 r: 累计暴露 = 窗口内最大字节 × 出现会话数。
- 5C 判读走代理信号（成本 × 使用 × 陈旧 × 违反复发，rules 无真 A/B），处置需用户确认。
- 旧会话无 harness= 键不出 §5C 分母。
- §5D 会话产出 = head 快照对的 `git log start..end` 区间 commit（现场查询）。
- §5D 有编辑无 head 变化 = 未提交/仅探索线索，任务级产出看 §5A commit 列。
- 次级指标（暂未脚本化，逐仓 git 查询，需要时才算）。
- 落地率 = skill 启动后 6h 内对应 cwd 仓是否产生 commit。
- GAP = 模型输出 vs 实际 commit 文件。

## 台账运维与已知局限（判读与排障用）

- 目录 700 / 文件 600。
- 超 10MB 原子并入当月 `events-<YYYYMM>.log` 永久归档，历史不丢。
- 明细库 `detail-<YYYYMM>.jsonl` 天然按月分文件。
- 开关走 userConfig 面板（`AINMM_OBS_ENABLED`）。
- mod 侧读 register options，settings hook 侧读注入的 `CLAUDE_PLUGIN_OPTION_*`。
- `AINMM_OBS_ENABLED=false` 关闭采集。
- `AINMM_OBS_FULL=false` 只关全记录明细库，退回纯聚合。
- `AINMM_OBS_TRACK_READS=false` 只关 Read 采集，只损 skill-read 指标。
- Read 采集异步拉起 python 做路径过滤，重度阅读会话有 CPU 开销，介意可关。
- 依赖 python3/python/py 解释器解析链（Windows 三者任一即可）。
- 历史行 nexusops-observability report 自动容错，不进新指标分母。
- 历史行 = 0.14 前旧格式、1.6 前无 mod 事件、1.48 前无 bash-post、tool-post、err、head。

### 已知局限

写进报告 §0：

- 子代理内部 Skill/Read 是否触发 plugin hook 未经验证，agile-dev 编排靠主会话 agent 事件兜底可见。
- 意图分桶是关键词近似，是候选信号不是结论。
- mod 事件（含 token）只有 Claude Code ≥v2.1.287 的会话有，§5 与快照口径不环比。
- err 判定是 tool_response 形状的尽力解析（判不出记 -，不进失败分母）。

## 2. 观测报告

报告由 `nexusops-observability report` 生成 §0–§6，模型只补建议段。

```bash
nexusops-observability report [--since YYYY-MM-DD] [--until ...] [--min-sample 20] [--budget 30] [--project <项目根>] [--out FILE]
```

分段语义：

- §0 数据来源与覆盖（快照/意图/mod 覆盖率、多主机、局限声明）。
- §1 消费总览（含 agent offer/启动分母表）。
- §2 死 skill（真分母）。
- §3 漏触发候选（明细超预算压行，按「意图+编辑+零触发」分重嫌疑）。
- §4 过度触发候选（双无判据，无法判定者如实列出）。
- §5 Token 成本（归属/模型/top 会话/上下文水位，仅 mod 会话）。
- §5C harness 常驻成本榜（r:常驻 / s:按需分账，1.47.0 起）。
- §5D 会话产出归因（head 区间 commit，1.48.0 起）。
- §5E 工具失败与模式候选（err 聚合 + distill 候选，1.48.0 起）。
- §4B outcome 信号（收尾自报 success/failure：per-skill 聚合 + disputed 候选 + failure 负例，1.70.0 起）。
- §6 口径备忘（含 mod 优先快照兜底去重）。
- §7 反馈建议（模型解释：调 description / 合并下线 / 分级调整 / 成本与水位超线定位 / 高暴露资产指路 `/ainmm:eval`）。

注入预算（压行降级）：每段清单行数上限 `--budget`（默认 30，0 = 全量）。超限条目压一行保留线索（名称逗号连排或条数提示），防止长清单（死 skill 可达数百行）撑爆消费方上下文，要看全量清单传 `--budget 0`。

原则：敢于摊开数据。漏触发多、死 skill 多、过度触发，这些「不健康」指标比「用了多少次」更有价值，月度复盘的 90% 价值在问题里。

## 3. 反馈回路

报告建议 → 用户确认 → 落盘调优（都在 nexusops-plugins 仓库）：

- 调 skill description：漏触发补触发词（§3），过度触发收紧边界段（§4），写法见「description 调优准则」节。
- 合并/下线死 skill（§2）：先排除「近期才装/场景少见」。
- 确认 §5E 模式候选：
  - 反复失败命令 → 修环境/前置检查进 PREREQUISITES。
  - 工具异常率 → 核对使用姿势或环境。
  - 固化线索 → 走 `ainmm:ainmm-self-improving` 的升维判据。
  - 候选不自动落盘，确认走既有判据。
- 确认 §4B 存疑候选：
  - disputed 判据（failure ≥2 且 success=0 且跨 ≥2 会话）命中的知识/skill → 走 `/ainmm:update` 降权/停用对账。
  - observe 只列清单不自动改。
  - failure 明细做沉淀/蒸馏的负例规避提示。
- 调反模式分级（P0/P1/P2 上下挪），分级定义见「反模式分级」节。
- 调优后 `plugin.json` + `marketplace.json` 版本同步、push、重启 Claude Code 生效。
- 下个观测窗验证：§3 该领域的零触发会话数应下降，这就是差分信号闭环。
- 维护 owner：skill / hook / 报告需要 owner，无人维护飞轮必停，周期性跑一次报告是真实成本，不是可选项。

## 4. description 调优准则（只写正向触发）

skill description 是「70% 的工作」：难的不是内容，是让 agent 在正确场景想到用它。

- description 只写能力 + 正向触发。
- 不写「不要用于」否定边界，不写「归 X / 查 X」归属路由，边界内容（不做什么、换哪个入口）放正文。
- 台账 §3/§4 指标是数据校验：§3 持续高企才考虑放宽触发词。
- 误触发用 should-not-trigger 查询集测，测出再改描述或加 `disable-model-invocation`。

## 5. 反模式分级（P0 / P1 / P2）

陷阱/反模式清单按严重度分级，「严」和「好用」冲突，需要持续微调：

- P0（必须拦截：不知道就会写错且后果重）→ `.claude/rules/known-bad-patterns.md` 红线精选（自动加载）。
- P1（提醒不强拦：该注意但不致命）→ 完整清单（按需读）。
- P2（仅 review 时建议：风格/倾向）→ review 检查项。

分级过严会让开发者觉得「用 skill 比手写还累」，落地率下降；分级后使用率回升。范式是给人用的，不是给人受罪的，分级粒度随观测报告微调。

## 自检（观测报告交付前）

- [ ] 一切数字出自 nexusops-observability report（未手算），窗口与样本底线如实标注。
- [ ] 标「样本不足」的行没有下结论。
- [ ] 报告未输出 prompt 明文/代码内容，只出聚合指标 + 文件路径。
- [ ] 不归因个人（只讲机制/指标），漏触发/过度触发表述为候选信号。

## 与 ainmm 其他能力的衔接

- 观测闭环（hook 采集 + 全局台账 + 确定性报告 + 反馈调优）是 D5 自进化 12-16 分 / ML4 量化级的证据，评估分支据此打分。
- 评审质量旁路指标（评审轮次 rounds-to-pass / 误报率 / 判例分级）出自各项目 check_reports 判例记录。
- 判例记录落 `.claude/specs/<specId>/check_reports/`，由 /agile-dev:director 返工闭环落盘。
- 旁路指标不进观测台账、nexusops-observability report 不统计，要分析按判例记录单独汇总，别在台账/报告里找。
