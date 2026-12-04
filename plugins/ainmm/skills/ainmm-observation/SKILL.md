---
name: ainmm-observation
description: "AINMM 自进化观测：对全局观测台账出维护视角报告与调优建议。当用户要「自进化观测、月度观测报告、skill 使用频率、死 skill、漏触发、过度触发、调 skill description、数据驱动优化 skill、AI Coding 工程化复盘」时使用。"
user-invocable: true
argument-hint: "<观测范围，如：上月报告 / 只看当前项目；可省略>"
---

# ainmm-observation

前置：`nexusops-observability` 需 Node ≥24 在 PATH。CLI 缺失或台账为空时如实报告无法观测，不编数字。

## 运行

### 出报告

1. 跑报告：

```bash
nexusops-observability report --since YYYY-MM-DD [--until ...] [--min-sample 20] [--budget 30] [--project <项目根>] [--out FILE]
```

- 月度复盘传上月首末日。
- 近 30 天省略 `--since`。
- 默认台账 `~/.nexusops/observation/`。
- `--ledger` 指定其他台账。
- 只看某项目加 `--project <项目根>`。
- 落盘：`--out .claude/reports/ainmm/observation/skill-usage-<YYYY-MM>.md`。
- CLI 缺失：`command -v nexusops-observability` 为空时如实报原因。
- 安装：`npm i -g @nexusops/plugins-observability`。
- 台账空：检查 ainmm 是否启用、`AINMM_OBS_ENABLED` 是否关闭，并如实报原因。
- §5 无数据但 skill 行有：mod 未生效（版本不足或升级后未重启），如实标注，不影响 §1-§4。

### 核对覆盖

2. 核对 §0 数据覆盖：

- 快照 / 意图覆盖率低：声明「本窗 §2-§4 可信度受限」，不硬凑结论。
- mod 覆盖率低：声明「§5 样本薄、跨口径不可环比」。
- §4C 无数据：旧版 CLI 无 `friction` 子命令或 self-improving 未上报，如实标注，不影响 §1-§4。
- 覆盖率随新数据积累自然回升。

### 补写反馈

3. 补写 §7 反馈建议：

- 每条写「指标行 → 现象 → 处置」三格。
- 处置限四类：调 description、合并下线、分级调整、指路 `/ainmm:ainmm-eval`。
- 样本不足行不给结论。
- 完成判据：每条可回指一行指标。
- `--out` 时 §7 与报告同文件。

### 落盘

4. 输出：`--out` 已写则把 §7 补进文件；否则整份写 `.claude/reports/ainmm/observation/`。用户未要求落盘只在对话输出。

## 指标判读

口径由 CLI 钉死，模型只解释。样本底线：任何率值分母 <20 会话标「样本不足」，不下结论。

| 指标 | 定义 | 来源 | 判读 |
| --- | --- | --- | --- |
| 消费总览 §1 | 三类形态次数、会话数、agent 分母 | skill-prompt / skill-read / agent 行 | 频率是背景，价值在交叉 |
| 死 skill §2 | 窗口内装且零触发零直读 | session-start plugins= | 先排除近期才装、场景少见；合并下线需确认 |
| 漏触发 §3 | 领域意图命中且零触发零直读 | prompt dom= × skill 行 | 意图 + 相关编辑 + 零触发才是重嫌疑 |
| 过度触发 §4 | 触发会话既无领域意图也无相关编辑 | skill 行 × dom= × edit-post | 双无即边界太宽，指向 description 边界段 |
| Token 成本 §5 | 每 turn token 按归属、模型、会话 | mod turn 行 | 仅 mod 会话在分母 |
| 上下文水位 §5 | 会话峰值 max(ctx=) | mod turn 行 | 45-55% 经验警戒线，超线是压缩候选 |
| Harness 成本 §5C | r 常驻暴露，s 项目 skills 体积 | session-start harness= | 高暴露 + 零使用 + update 陈旧 → 抽检 |
| 产出归因 §5D | head 快照区间 commit | session-start/stop/task head= | 回答 token 烧出哪些 commit |
| 工具失败 §5E | err 聚合 + distill 候选 | err= + distill 文件 | 错误重复基线，候选不自动落盘 |
| outcome §4B | 收尾自报 success/failure | skill 事件 | disputed 判据见反馈回路 |
| 纠正密度 §4C | friction 条数 / 会话，按资产层与类型分布 | friction 行 | 先看层分布；跨项目重复的层/skill 是插件改进候选；会话 <20 只作线索 |

口径细则：

- 三类消费：skill（mod skill-prompt 优先，快照兜底）、skill-read（Read 直读）、agent（mod agent-spawn 优先，快照兜底）。
- 同秒同 skill 重试去重。
- 双记口径见报告 §6。
- 意图分桶：domain → {skill 前缀、关键词、相关扩展名}。
  - ASCII 词边界，中文子串。
  - 宁可漏报不可误报。
- 水位：claude 系含 [1m] 记 1M，否则 200K。
  - 未知模型只列绝对值。
  - 无 ctx 旧行不进分母。
- 5C r = 窗口内最大字节 × 出现会话数。
- 5C 判读走代理信号：成本 × 使用 × 陈旧 × 违反复发。
- 5D 有编辑无 head 变化 = 未提交或仅探索线索。
- 次级指标（落地率、GAP）逐仓 git 查询，需要时才算。

## 报告分段

| 段 | 内容 |
| --- | --- |
| §0 | 数据来源与覆盖、多主机、局限声明 |
| §1 | 消费总览，含 agent offer/启动分母 |
| §2 | 死 skill（真分母） |
| §3 | 漏触发候选 |
| §4 | 过度触发候选 |
| §5 | Token 成本与上下文水位，仅 mod |
| §5C | harness 常驻成本榜 |
| §5D | 会话产出归因 |
| §5E | 工具失败与模式候选 |
| §4B | outcome 信号 |
| §4C | 纠正密度（摩擦事件，按资产层/类型/关联 skill） |
| §6 | 口径备忘 |
| §7 | 反馈建议，模型补写 |

- `--budget` 默认 30。
- 超限压一行保留线索。
- 全量传 `0`。

## 反馈回路

| 信号 | 处置 |
| --- | --- |
| 漏触发 §3 | 补触发词；写法见 `plugin-dev:skill-design` |
| 过度触发 §4 | 收紧边界段；should-not-trigger 查询集测 |
| 死 skill §2 | 先排除近期才装、场景少见；合并下线需用户确认 |
| §5E 反复失败命令 | 修环境或把前置检查写进项目 `/project-workspace` 命令 |
| §5E 工具异常 | 核对使用姿势或环境 |
| §5E 固化线索 | 走 `ainmm:ainmm-self-improving` 升维判据 |
| §4B disputed | 跨 ≥2 会话全败且 ≥2 次，交 update 处置 |
| §4C 高频资产层 | 按层定向补触发词、流程、知识或前置检查 |
| §4C 跨项目重复 | 同一层/skill 在 ≥2 个项目出现 → 插件改进候选，按载体晋升门决定去向 |
| 反模式分级 | P0 进 rules 红线、P1 完整清单、P2 review 建议 |

- §4C 按层映射：description 补触发词，skill-body 改流程，reference/rule 补知识，scripts 修前置检查。
- observe 只列清单，不自动改。
- 调优后同步版本、push、重启生效。
- 下个窗口验证：§3 该领域零触发会话数应下降。

## 跨项目摩擦回流

判跨项目重复时，按项目各跑一次 `nexusops-observability report --project <项目根>`，比对 §4C 的层/skill：

1. 同一 (layer, skill) 在 ≥2 个项目出现 → 插件改进候选。
2. 候选按 `ainmm:ainmm-self-improving` 的 D1-D5 门判：D2 不过留项目载体，D2 过才提议进插件库。
3. 提议只给证据（项目数 / 条数 / 一行 memo 样例）、目标载体、建议改法。不改插件库、不自动提 PR。
4. 维护者在插件仓走 `plugin-dev` 流程发版。回流后下个窗口看该层密度是否下降。

## 红线与局限

- 只出聚合指标与文件路径，不输出 prompt 明文或代码内容。
- 台账、明细库在全局 `~/.nexusops/observation/`（700/600），不进 git、不上传。
- 明细库仅本地按需人工查询。
- 报告与建议不引用明文。
- 不归因个人。
- 漏触发与过度触发是候选信号，不是定罪。
- 不手算指标：数字只出自 `nexusops-observability report`，模型只解释。
- 已知局限写进 §0：
  - 子代理内部 hook 随会话触发，mod 补采按 agentId 归型（老版无 mod 时仅靠快照兜底）。
  - 意图分桶是关键词近似。
  - mod 事件仅 Claude Code ≥v2.1.287。
  - err 判定是尽力解析。
- 台账运维：
  - 超 10MB 原子并入 `events-YYYYMM.log`。
  - 明细库 `detail-YYYYMM.jsonl`。
  - 人读查看：驾驶舱「观测台账」页（`/dashboard` 启动）。终端不设人读时间线。
  - 字段全称：`timestamp` / `event` / `session_id` / `working_directory`。
  - 明细额外 `tool_name` / `tool_input` / `error` / `response`。
  - 开关 `AINMM_OBS_ENABLED` / `AINMM_OBS_FULL` / `AINMM_OBS_TRACK_READS`。
  - 解释器按 python3 → python → py 解析。
