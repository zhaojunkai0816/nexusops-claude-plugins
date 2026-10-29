---
name: ainmm-observation
description: AINMM 自进化观测。当用户要「看 skill 用得怎么样/自进化观测/月度观测报告/skill 使用频率/哪些 skill 没被触发/死 skill/漏触发/过度触发/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。跑 obs-report.py 对全局观测台账（~/.claude/observation/events.log，插件级 hook 跨项目采集）出维护视角报告（消费总览/死 skill/漏触发/过度触发候选）+ 调优建议，驱动 skill 体系数据化演进。不要用于：成熟度评估打分（用 ainmm:ainmm-guide）、上下文初始化（用 /ainmm:initialize）、需求开发、代码审查。
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

对全局观测台账跑**确定性报告脚本**，**解释**结果并给反馈建议，驱动 skill 体系数据化演进。这是 ainmm **PA5 自进化**的执行入口（方法论详见 [references/observation.md](references/observation.md)）。

## 架构（插件级采集 + 全局台账 + 确定性报告）

观测对象是**插件库的 skill 体系**（nexusops-plugins），不是某个项目。三件套：

- **采集（两层，同写一台账）**：
  - **settings hook 快照**（`hooks/hooks.json` → `scripts/obs-capture.py`，stdin 模式）：skill 触发（Skill 工具）/ references 直读（Read 读到 skill 目录）/ agent 调度（Agent/Task 工具）+ 编辑文件 + prompt 领域意图分桶（本地关键词匹配 obs-domains.json，只落 domain 名不落明文）+ 会话插件快照（死 skill 真分母）。
  - **mod 进程内补采**（`hooks/register.ts`，Claude Code v2.1.287+，旧版静默忽略）：skill **真实展开**（skill.prompt，含 src/plugin 来源）、agent **真实启动**（agent.spawn，deny 不记）与 offer（死 agent 分母）、**每 turn token 用量**（turn.complete，in/out/cache 读写 + 模型 + 时长，子代理经 agentId 归型）与**瞬时上下文水位**（turn.step 逐请求在内存记末次响应 ctx，turn.complete 落行附 ctx= 字段——turn 的 in/cache 字段是逐响应求和，算不出瞬时水位）。经 `obs-capture.py --append` 写同一台账（单写入口：轮转/权限/开关复用）。
  - 双记去重：**mod 事件优先、快照兜底**——同会话有 mod 行时快照行不计为另一次消费（obs-report.py 钉死口径）。
- **计算**：`scripts/obs-report.py` 把指标口径钉死（join/去重/分桶/样本底线），两次运行同窗口同台账数字必然一致。
- **解释**：本 skill 读脚本输出，补写 §6 反馈建议——模型不即兴算数。

台账比会话转录活得久（转录默认 30 天清理，项目转录目录会消失）——快照与意图在**采集时**落全，历史追溯只依赖台账自身。

## 流程

1. **跑报告脚本**（一切数字出自脚本，不凭记忆、不手算）：

   ```bash
   python3 ${CLAUDE_PLUGIN_ROOT}/scripts/obs-report.py --since <YYYY-MM-DD>
   ```

   月度复盘传上月首末日；看最近 30 天省略 `--since`；落盘加 `--out ~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`。`${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/ainmm/scripts/obs-report.py`。台账不存在/恒空 → 检查：ainmm 是否启用、版本 ≥0.14、`~/.claude/.env` 是否设 `AINMM_OBS_ENABLED=false`，如实报告无法观测的原因。§5 无数据但 skill 行有 → mod 未生效（ainmm <1.6 或 Claude Code <v2.1.287 或升级后未重启），如实标注不影响 §1-§4。装了独立观测 CLI `nexusops-obs`（PATH 可见且 `~/.claude/observation/observation.db` 已建）时，本脚本自动转发出 SQLite 台账报告（可视化面板 `nexusops-obs dashboard`；一次性迁移 `nexusops-obs import`，数字同口径），未装自动回退文本台账，本步骤用法不变。

2. **核对 §0 数据覆盖**：插件快照/意图分桶覆盖率低（0.14 前旧格式会话占比高）时，如实声明「本窗 §2-§4 可信度受限」，不硬凑结论；mod 采集覆盖率低（升级后新会话少）时同理声明「§5 token 维度样本薄、跨口径不可环比」；覆盖率随新数据积累自然回升。

3. **解释补写 §7 反馈建议**：结合 §1-§6 给可执行建议——调哪个 skill 的 description（按两段式边界：漏触发补触发词、过度触发收紧边界段）/ 哪个死 skill 合并下线（先排除「近期才装/场景少见」）/ 反模式分级怎么调 / 成本大头落在哪些 agent·模型·会话（§5，评估编排开销与模型选型）、哪些会话上下文水位超 45%~55% 警戒线（§5，「该开会话/该压缩」候选信号）。每条建议标注依据的指标行；**敢于摊开数据**，不健康指标最有价值；标「样本不足」的行不下结论。

4. **落盘**：`--out` 已写则把 §7 补进文件，否则全份写入 `~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`（跟台账同处，不进任何 git）。用户未要求落盘则只在对话输出。

## 红线

- **数据隐私**：只出聚合指标 + 文件路径；prompt 只有领域分桶与摘要，**不输出任何 prompt 明文/代码内容**；台账/报告都在 `~/.claude/` 下不进任何 git。
- **不归因个人**：只讲机制/指标；漏触发/过度触发是候选信号不是定罪，处置前与用户确认，不自动改。
- **不手算指标**：数字只出自 obs-report.py（可复现），模型只做 §6 解释。
- **先读方法论再执行**：[references/observation.md](references/observation.md)。

## 与 ainmm 其他能力的衔接

- §6 反馈建议 → 用户确认 → 在 **nexusops-plugins 仓库**改 skill description（两段式边界写法）/ 调反模式分级（P0/P1/P2）/ 合并下线死 skill → `plugin.json` + `marketplace.json` 版本同步 → push 后重启 Claude Code 生效。
- 观测闭环（hook 采集 + 全局台账 + 确定性报告 + 反馈调优）是 **D5 自进化 12-16 分 / ML4 量化级** 的证据——有没有台账、有没有报告，评估分支据此打分。
- 评审质量旁路指标（评审轮次 rounds-to-pass / 误报率 / 判例分级）出自各项目 `.claude/specs/<specId>/check_reports/` 的「判例记录」（agile-dev dev 命令返工闭环落盘），**不进全局台账、obs-report.py 不统计**——要分析按判例记录单独汇总，别在台账/报告里找。
