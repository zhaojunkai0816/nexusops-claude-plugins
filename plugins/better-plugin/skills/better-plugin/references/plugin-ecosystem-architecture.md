# 插件生态架构：定位、边界与平台结构

本文件维护插件产品层面的架构决策：一个能力是否应成为 Plugin、插件如何拆分/合并、能力与组件归属、Claude Code Manifest/目录结构及平台边界。插件间依赖、Bundle、Marketplace 与生命周期见 `plugin-dependency-and-lifecycle.md`。Harness 内部组件如何加载、编排和交接归 Better Harness；组件内部标准归专业 Owner。

## 1. Plugin 的产品边界

Plugin 是 Claude Code 中可独立安装、启用、更新和分发的能力单元，通常由目录、可选 Manifest 和一组组件构成。它不是单个 Skill 的别名、普通目录、Marketplace、Bundle，也不是 Harness 协作系统本身。

核心原则：**插件是安装、版本和分发边界；插件能力边界由用户获得的独立结果与维护生命周期决定。**“一个目录”不等于“一个插件”。

判断是否做成插件：
1. 是否存在明确、可复用的用户能力和成功结果？
2. 是否需要跨项目/团队共享，还是只服务单一项目？
3. 是否需要独立安装、版本化、分发或升级？
4. 是否有清晰的能力 Owner 和维护边界？
5. 是否能够独立验证、维护并说明依赖？

倾向留在项目内：项目专用流程、脚手架、本地配置；一个 Skill 即可完整承载且无独立分发价值；只是给已有能力换目录或名称；被多个插件引用的知识标准但不需要运行时能力。

倾向成为插件：多个组件共同交付独立能力；需要跨项目共享和独立生命周期；有明确配置、依赖、安装、验证和兼容性承诺。

## 2. 能力边界与拆分/合并

每个插件设计都说明：核心目标、目标用户、核心能力、非目标、专业 Owner、外部依赖、交付边界和独立性。

倾向拆分：服务不同用户/场景；发布节奏独立；权限、安全或运行要求不同；专业 Owner 不同且需要独立演进；某项能力需被多个组合独立复用；常驻上下文或安装体积持续超过大多数用户需要。

倾向合并：拆开后无法独立使用；必须通过复杂协议才能完成基本任务；必须同步版本；分开安装/配置/升级增加明显负担；维护 Owner 相同且边界没有真实独立性。

决策纪律：
- 不因文件数量、目录层级或命名空间统一而拆分。
- 不因同属一个团队或经常一起安装而合并。
- 拆分前明确跨插件契约、依赖方向、缺失处理和迁移路径。
- 合并前确认没有不同知识 Owner、权限边界或独立生命周期。
- 说明对用户、配置、版本和依赖方的影响。

## 3. 插件内部职责分配

插件层决定组件归属和产品边界，不替代组件专业设计：

| 决策 | Owner |
| --- | --- |
| 插件定位、边界、组件属于哪个插件 | Better Plugin |
| 插件内组件如何协作、加载、编排、交接和整体验收 | Better Harness |
| Skill、Agent、Hook 内部设计 | 对应专业 Owner |
| Harness 资产表达质量 | Better Writing |
| 项目级 Harness 治理与成熟度评估 | Better Project |

组件只属于一个插件。跨插件复用通过公开契约或依赖能力，不通过相对路径读取另一个插件的文件。共享知识由唯一 Owner 维护，消费者引用而不复制整套规范。只保留真实使用的目录，不创建空占位组件。

## 4. Claude Code 插件目录与 Manifest

平台目录、字段和组件类型可能变化，必须按目标 Claude Code 版本官方文档与 `claude plugin validate` 核验。典型结构：

```text
plugin/
├── .claude-plugin/
│   └── plugin.json
├── skills/
├── agents/
├── commands/
├── hooks/
├── scripts/
├── settings.json
└── README.md
```

Manifest 放在 `.claude-plugin/plugin.json`；组件目录通常位于插件根目录，不要把组件资源误放进 `.claude-plugin/`。Manifest 可省略；默认目录与自定义路径以目标版本文档为准。

常见组件包括 Skills、Agents、Commands、Hooks、MCP/LSP Servers、Output Styles、Workflows、Monitors 和可执行资源；具体支持范围以宿主版本为准。Manifest 负责插件元数据和必要的路径/配置声明，不要把 Marketplace 分发字段与组件专业标准混为一谈。

路径与资源纪律：
- 自定义路径按平台字段规则声明，确认是追加默认目录还是替换默认目录。
- `${CLAUDE_PLUGIN_ROOT}` 指向当前插件版本目录，适合捆绑脚本/资源，不存放跨更新持久状态。
- `${CLAUDE_PLUGIN_DATA}` 用于插件持久数据；`${CLAUDE_PROJECT_DIR}` 指向当前项目根目录。
- 变量只在平台支持的字段和上下文解析；不要假定 Bash 命令天然拥有这些变量。
- 插件私有资源与消费者放在同一插件；跨插件不使用相对路径。
- 凭据和本机路径不得写入仓库或示例；使用宿主安全配置或项目私有载体。

## 5. Manifest 与目录一致性

- Manifest 的 `name`、Marketplace 条目名和安装标识应保持一致。
- Manifest 声明的路径必须存在，且与真实组件类型相符。
- 覆盖默认目录时确认被忽略的默认目录是否仍需加载。
- 空占位文件不算实现；未声明且不符合默认扫描规则的文件不能假设已加载。
- 元数据的展示优先级与 Manifest/Marketplace 字段组合行为按目标版本核验，避免双重真相源。
- 组件内部设计（Skill 触发、Agent 权限、Hook 事件、Command 编排）转交对应 Owner。

## 6. 官方平台专业知识与开发能力

Anthropic 官方 `plugin-dev` 是 Claude Code 插件平台专业知识与组件开发能力的上游 Owner。当前官方 Marketplace 标识为 `claude-plugins-official`，插件名为 `plugin-dev`；安装与能力映射由 Better Plugin 的 `plugin-development-workflow.md` 统一维护。

职责边界：

- 官方 plugin-dev：平台组件结构、Manifest、Skill、Agent、Hook、Command、MCP、设置、官方创建辅助 Agent 和 Validator。
- Better Plugin：团队插件产品边界、端到端工作流、依赖、Bundle、Marketplace、版本和生命周期。
- Better Harness：Harness 内部组件架构、加载、协作、编排和整体验收。
- Better Harness 内专业 Skill：团队 Skill、Agent、Hook 与 Harness 资产表达标准。

治理原则：

1. 涉及 Claude Code 插件结构、组件实现、设置或平台验证时，必须按任务加载对应官方 Skill；不得把官方能力降级为可选参考。
2. 不复制或 vendoring 官方 Skills、Agents、Scripts、Examples 的完整实现；通过官方插件依赖使用上游能力。
3. Better Plugin 直接依赖官方 plugin-dev，不经 Better Harness 中转；Better Harness 不声明对 plugin-dev 的安装依赖。
4. 官方创建 Command 的通用流程由 Better Plugin 自己的创建 Command 重写并集成；同一任务不得启动两个并行编排入口。
5. 官方事实有冲突时，以目标 Claude Code 版本的官方文档、官方 Skill 和 CLI 验证为准；Better 标准只能叠加团队要求，不能覆盖平台约束。
6. 官方上游升级后审查 Skill、Agent、Command、示例和脚本变化，并运行端到端回归。

官方来源：
- Marketplace: https://github.com/anthropics/claude-plugins-official
- Plugin: https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev
- Platform docs: https://code.claude.com/docs/en/plugins/overview

## 7. 平台验证边界

静态检查、安装、加载和行为验证必须分开：

| 层级 | 证据 | 不代表 |
| --- | --- | --- |
| Manifest | JSON 解析、schema、`claude plugin validate` | 已安装 |
| 目录/路径 | 文件清单、路径检查 | 已发现 |
| 注册/安装 | Marketplace 与安装状态 | 已加载 |
| 加载 | `claude plugin details`、新会话或重载证据 | 行为正确 |
| 行为 | 代表性任务、eval 或验收用例 | 升级兼容 |

只完成静态校验只能报告静态通过。平台行为必须记录宿主版本、核验日期和证据；未知字段或实验特性先核验再采用。

## 8. 架构决策记录

插件拆分/合并、核心依赖、公开能力契约、版本兼容或 Marketplace 结构变化时，记录轻量 ADR：背景事实、决策、备选方案、影响、验证与未验证项。普通文案或补丁级元数据修改不必单独建 ADR。

## 9. 反模式与自检

反模式：一个插件包揽无关能力；只做转发的空壳插件；复制专业规范；把目录当能力边界；把 Bundle 当专业能力插件；把知识引用写成安装依赖；在规范中硬编码过期平台行为。

- [ ] 一句话说明用户问题、成功结果与非目标。
- [ ] 每个组件归属唯一且有理由。
- [ ] 拆分/合并由用户、权限或生命周期驱动。
- [ ] 插件内协作交给 Better Harness，组件标准交给专业 Owner。
- [ ] Manifest、目录和真实组件一致。
- [ ] 平台事实按目标版本核验或标记 UNKNOWN。

## 官方平台资料

- Plugin overview: https://code.claude.com/docs/en/plugins/overview
- Create plugins: https://code.claude.com/docs/en/plugins/create
- Components: https://code.claude.com/docs/en/plugins/components
- Manifest reference: https://code.claude.com/docs/en/plugins/manifest-reference
