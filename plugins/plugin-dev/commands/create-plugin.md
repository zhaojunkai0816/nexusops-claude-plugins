---
description: 从需求到交付引导创建一个完整 Claude Code 插件：形态规划、组件实现、校验、实测
argument-hint: <插件要解决什么，如：给团队做一个 Docker 部署入口插件>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill, Agent
disable-model-invocation: true
---

# 插件创建引导

引导用户从零创建一个高质量 Claude Code 插件：需求理解 → 形态与组件规划 → 关键澄清 → 骨架落位 → 组件实现 → 校验 → 实测 → 收尾。全程 TodoWrite 跟进度。

开工先做两件事：用 TodoWrite 按下面八个阶段建任务清单（进入置 in_progress、完成置 completed）；向用户预告需要拍板的决策点（阶段 2 组件表、阶段 3 澄清问题、阶段 6 修复与否）。

初始需求：$ARGUMENTS

方法论细节不在本命令展开，按阶段指示加载 `plugin-dev` 插件对应 skill。

## 阶段 1 · 需求理解

- 从 $ARGUMENTS 提取：插件解决什么问题、给谁用、什么时候用。
- 描述已清楚：复述一句理解即可开工；不清楚就 AskUserQuestion 问（单次 ≤4 题）：解决什么问题 / 谁在什么场景用 / 有没有参考的既有插件。

## 阶段 2 · 形态与组件规划

加载 `plugin-dev:plugin-structure`（读「形态选型」「目录骨架」节），把需求拆成组件。**每个能力先过形态判据再定组件类型**：

| 能力特征 | 形态 |
| --- | --- |
| 用户敲 `/` 手动触发 | command |
| 模型按语义自动加载的方法论/规范 | skill |
| 编排中可并行的自主执行角色 | agent |
| 事件驱动的自动检查/注入 | hook |
| 连外部工具/服务 | skill 直调标准 CLI，不建 MCP 组件 |
| 插件级配置模板 | 不建；配置归项目本地配置载体，凭据禁入库 |

产出组件表并向用户确认（AskUserQuestion）：

```text
| 组件 | 形态 | 管什么 |
| --- | --- | --- |
| deploy | command | 手动部署入口 |
| deploy-method | skill | 部署方法论 |
| deploy-verifier | agent | 部署后探活校验 |
```

MCP 行默认写「不建」：需要外部服务时 skill 直调 CLI；确属 MCP 不可替代的场景（复杂认证流/聚合工具面），写明由消费项目在项目 `.mcp.json` 自行 opt-in，插件不携带。

## 阶段 3 · 关键澄清

对每个组件列出欠明确点，AskUserQuestion 分批问完（每批 ≤4 题），用户说「你看着办」也给具体推荐方案要一次显式确认：

- skill：触发场景有哪些？知识增量是什么（模型裸跑不知道的）？要不要 scripts/references？
- command：收什么参数（默认一段自由文本）？哪些点要弹窗拍板？
- agent：什么时机被调度？给哪些工具（审查类收写工具）？输出契约长什么样？
- hook：挂哪些事件？确定性检查用 command 型还是语义判断用 prompt 型？

## 阶段 4 · 骨架落位

1. 定名：kebab-case，动宾或名词短语。
2. 问用户落点（当前目录 / 指定路径）。
3. 建目录（只建用到的）：`<name>/.claude-plugin/` + 各组件目录。
4. 写 `plugin.json`（name 必填；分发则补 version/description/author/license/keywords）。
5. 写 README 骨架（是什么/管什么/分工边界/装机）。

## 阶段 5 · 组件实现

按组件类型动手，统一加载 `plugin-dev:plugin-structure` 的对应节；硬口径如下：

- **skill**：加载 `plugin-dev:skill-design`。
  - description 第三人称正向触发前置、不写工作流总结。
  - 正文祈使句写给模型、只写模型不知道的程序性知识。
  - 条件性内容才进 references/。
  - 写完跑三机检（prose-style / skill-dup / skill-vocab）零 ERROR。
- **command**：读 `plugin-dev:plugin-structure` 第四节。
  - 调用形态 = 命令 + 一段描述（禁 --flag 语法）。
  - argument-hint 写人话示例；多阶段命令带 TodoWrite。
  - 正文只写本命令。
- **agent**：读 `plugin-dev:plugin-structure` 第五节，设计与写法加载 `plugin-dev:agent-design`。
  - description 触发条件前置 2-4 场景。
  - system prompt 含职责/流程/输出格式。
  - 工具最小权限，审查质检类收写工具。
- **hook**：读 `plugin-dev:plugin-structure` 第六节。
  - 确定性检查 command 型优先；失败静默 exit 0。
  - `${CLAUDE_PLUGIN_ROOT}` 引路径。
  - 脚本跨平台口径（解释器解析链、无 GNU 专属）。

每个组件完成即更新 TodoWrite。

## 阶段 6 · 校验

1. 派 `plugin-dev:plugin-validator` agent 全量校验（结构/清单/组件/安全）。
2. 必改项当场修；建议项列给用户决定。
3. skill 组件补机检（三机检零 ERROR，references 与 SKILL.md 同口径人工收敛）。
4. agent 组件跑 `agent-check.py`，零 ERROR；触发与任务试派按 `plugin-dev:agent-design` 第八节。
5. `claude plugin validate <插件目录>` 收尾确认。
6. 报告结论并问用户：现在修，还是先进实测。

## 阶段 7 · 实测

给用户实测清单并陪同走查：

- 本地装载插件后新会话，组件可发现。
- skill：用 description 里的触发说法试派发；command：`/插件名:命令名` 带参与缺参各跑一次。
- agent：按场景试调度；hook：`claude --debug` 看事件触发与输出。
- 排障入口：组件不加载查 `plugin-dev:plugin-structure` 第七节；hook 不触发查第六节调试段。

## 阶段 8 · 收尾

- README 完整性：总览 / 装机 / 用法 / 与相邻插件的分工边界；hook 插件写明开关方式。
- 要进 marketplace 的：清单 `plugins[]` 加项，description 与 plugin.json 逐字一致。
- TodoWrite 全部 completed；总结产出清单。
- 收尾必给下一步精确命令（可直接粘贴 + 一行理由），如本地实测命令或发版命令。
