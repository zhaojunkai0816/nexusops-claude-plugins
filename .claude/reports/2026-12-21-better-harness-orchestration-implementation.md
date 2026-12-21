# Better Harness 首批编排入口与 Agent 实施报告

- 日期：2026-12-21
- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 实施基线：`c6f9fdb84474c3ee909f16d3cec128e1d8cab047b4e5edf78fba14e57cf76d81`
- 实施范围：插件级 Command 入口、独立架构复核 Agent、架构决策文档与 README
- 性质：远程仓库静态实施；未进行 Claude Code 宿主运行时验证

## 1. 本轮结论

当前 Better Harness 已有较完整的专业 Skill、References、审计方法、报告规范、运行时验证模型和确定性脚本，但缺少真实 Command 入口。实施基线的仓库目录树中有 1 个 Agent、6 个 Skill、6 个 Script、30 份 Skill Reference 和 1 份测试文件；没有 `commands/` 和 `hooks/` 目录。

现有架构文档定义了 Command 的工作流职责，却没有对应的可调用实现。用户需要的完整编排链因此停留在设计层。本轮优先补齐真实入口，并保持 Hook 为零。

## 2. 已实施资产

| 路径 | 动作 | 职责 |
| --- | --- | --- |
| `plugins/better-harness/commands/harness-audit.md` | 新增 | 只读审计入口，定义基线、盘点、分析、专家路由、验证、报告和停止条件 |
| `plugins/better-harness/commands/harness-optimize.md` | 新增 | 审计后设计和分批实施入口，定义写入授权、SHA 保护、知识迁移和回归门禁 |
| `plugins/better-harness/agents/plugin-architecture-reviewer.md` | 新增 | 大范围或高风险插件架构的独立只读复核角色 |
| `plugins/better-harness/docs/command-agent-architecture.md` | 新增 | Command / Agent 划分依据、控制流、门禁、官方样本和待验证事项 |
| `plugins/better-harness/README.md` | 更新 | 增加用户任务入口、Agent 说明、验证边界与架构文档导航 |
| `.claude/reports/2026-12-21-better-harness-orchestration-implementation.md` | 新增 | 本轮实施证据与后续工作记录 |

## 3. Command 设计依据

### /harness-audit

只读完整审计。覆盖插件级与项目级两种对象，但先区分审计范围并加载对应 Skill。按需加载 better-skill、better-agent、better-hook、better-writing。只有大范围或高风险问题才委派架构复核 Agent。报告只写 Markdown 到目标项目 `.claude/reports/`，不覆盖已有文件。

### /harness-optimize

负责完整优化闭环：审计基线、目标架构、分批计划、授权后实施、批次验证和最终交付。写入前必须确认目标分支、HEAD、工作区和文件 SHA；不允许强制覆盖。合并/删除必须先完成知识迁移和消费者检查。

二者按副作用和完成条件拆分。单项专业任务仍由 Skill 直接承接，不强迫用户进入重型 Command。

## 4. Agent 设计依据

新增 `plugin-architecture-reviewer`，仅在独立上下文能提供第二视角时委派。工具声明限定为 Read、Grep、Glob；不授予 Edit、Write 或 Bash。它预加载插件级 better-harness 方法，只交付架构复核意见，不修改文件，也不负责最终验收。

保留既有 `writing-reviewer`，避免架构审查与表达审查职责混合。不新增通用 Orchestrator Agent，也不为每个 Skill 配置 Agent。

**限制：**工具列表是静态权限声明，不能据此证明宿主运行时只读边界。必须在目标 Claude Code 版本实测。

## 5. 官方实践对照

本轮重新读取官方仓库 `anthropics/claude-plugins-official` 的当前树快照 `c9308d8f85c0dd11919e9c9620743e5246980241`，并检查：

- `plugins/code-review/commands/code-review.md`：阶段顺序、早停、并行独立审查、候选问题二次验证、误报过滤、外部副作用授权。
- `plugins/plugin-dev/agents/skill-reviewer.md`：具体触发场景、职责、分步骤检查、正向发现和分层输出。
- `plugins/plugin-dev/skills/plugin-structure/SKILL.md`：插件根目录组件组织、默认目录发现和按需创建可选组件。

采纳的是工程实践：Command 直接组织完整工作流；关键结论增加独立复核；报告同时包含问题与有效设计；组件目录只在真实需要时创建。没有把官方仓库样本中的所有字段或描述当作平台强制契约。

## 6. 本轮验证

| 验证项 | 结果 | 说明 |
| --- | --- | --- |
| dev 分支基线 | VERIFIED | 写入前读取到 HEAD 为实施基线 |
| 当前资产盘点 | VERIFIED | 读取递归 Git Tree，确认 Commands / Hooks 缺失 |
| 官方样本核验 | VERIFIED | 读取官方仓库树和三个实际文件 |
| 新文件 Git Blob 创建 | VERIFIED | 五个新增/更新文件已成功创建 Blob |
| Command / Agent 静态结构检查 | VERIFIED | GitHub Actions 已通过 frontmatter / 引用检查和 Agent 静态配置检查 |
| 插件安装与命令发现 | UNKNOWN | 未进行目标宿主安装 |
| Skill 工具调用 | UNKNOWN | 未在宿主验证命名空间与加载行为 |
| Task Agent 委派 | UNKNOWN | 未进行真实委派测试 |
| Agent 只读权限 | UNKNOWN | 静态 tools 声明不等于宿主权限证明 |
| 端到端审计/优化 | UNKNOWN | 尚未进行完整任务运行 |

## 7. 下一步必须完成

1. 在 Claude Code 宿主验证 `/better-harness:harness-audit` 与 `/better-harness:harness-optimize` 的发现、调用、参数和停止行为。
2. 验证 `plugin-architecture-reviewer` 的实际发现、Skill 预加载和只读工具边界。
3. 对现有 Scripts / Tests / CI 做完整映射，检查是否还有未覆盖资产或重复职责。
4. 再开展专业 Skill 体系的全量交叉审查与知识治理；不因新增入口而重写已经健康的专业材料。

## 8. 结论

首批实现补齐了缺失的用户编排入口，并增加一个边界明确的独立架构复核 Agent；第二批将 Command 纳入盘点、校验和测试。GitHub Actions 的脚本回归测试已通过，但 Command、Agent 和端到端链路仍未在 Claude Code 宿主运行时验证。后续进入剩余 Skills / References / Scripts / CI 的全量交叉审计与必要重构。


## 9. 第二批脚本接线与回归修复

- 新增 Command 资产发现：`inspect_harness.py` 输出 Command 清单与数量；项目级 `inventory.py` 也纳入 `commands/**/*.md`。
- `validate.py` 开始检查 Command frontmatter 的必需 `description` 字段，并验证 Command 中的本地资源引用。
- 新增 Command 发现、项目清单和 Command frontmatter / 相对链接单元测试。
- 首次 CI 发现一个真实回归：Markdown 相对链接 `../skills/.../references/guide.md` 被裸路径扫描器误截取为 `references/guide.md`，产生误报。
- 修复方式：调整裸资源路径匹配的前置边界，避免从更长相对路径截取尾部资源路径；保留对普通脚本路径的检查。
- 修复提交：`d08da00`。
- GitHub Actions Run `50766896277`：Python 编译、插件结构校验、Command 资产盘点、Agent 静态检查和脚本测试均通过；13 项单元测试成功。
- 架构基线同步提交：`16f9727`，明确两个 Command 和新增架构复核 Agent 取代旧文档中的单入口/不新增 Agent 规划。该提交的 CI 已成功（Run `50767018082`）。

## 10. 当前提交链

- `afd0b5e` — 增加两个 Command、架构复核 Agent、架构说明和 README。
- `ed7ca6f` — 将 Command 纳入盘点、校验与单元测试；首次测试发现相对链接误报。
- `d08da00` — 修复相对链接误报；CI 全部通过。
- `16f9727` — 同步修订整体架构基线，避免旧设计表述与当前实现冲突；CI 成功。
- `eb67409` — 将用户调用示例统一为插件命名空间形式，并补充脚本调用命令。
- `3a50f2a` — 将历史审计报告统一迁移到仓库根目录 `.claude/reports/`，更新 README 导航。


## 11. 报告归档与入口命名修订

- Claude Code 插件 Command 的用户调用示例统一使用插件命名空间：`/better-harness:harness-audit`、`/better-harness:harness-optimize`。README、Command 互相引用和架构文档已同步。
- `harness-audit` 明确给出插件级 `inspect_harness.py` 与项目级 `inventory.py` 的调用方式，避免只说“使用脚本”却没有可执行入口。
- 将历史报告 `current-state-audit.md`、`content-audit.md`、`architecture-readiness.md` 从插件 `docs/` 迁移至仓库根目录 `.claude/reports/`；保留原始报告内容与各自历史快照，不覆盖或重写结论。
- README 增加审计报告索引，并注明前三份报告属于历史基线，应结合各自提交快照阅读。
- 命名空间修订提交：`eb67409`；报告归档提交：`3a50f2a`。
