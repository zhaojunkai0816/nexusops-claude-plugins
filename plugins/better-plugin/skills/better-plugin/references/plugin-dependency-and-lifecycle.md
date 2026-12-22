# 插件依赖、组合分发与生命周期

本文件维护插件之间的关系、依赖解析、Bundle、Marketplace、版本、安装升级、发布和退役。插件产品边界与 Manifest/组件结构见 `plugin-ecosystem-architecture.md`。Harness 内部 Skill/Agent 协作不属于插件间依赖，归 Better Harness。

## 1. 插件关系分类

先分类，再决定是否声明安装依赖：

| 关系 | 含义 | 是否安装依赖 |
| --- | --- | --- |
| 运行时依赖 | A 的核心能力必须使用 B 提供的能力才能完成 | 是 |
| 能力协作 | A 在任务中调用或委派 B | 取决于调用机制和必需性 |
| 知识引用 | A 使用 B 维护的标准、方法或文档 | 否 |
| 可选集成 | B 存在时增强 A；没有 B 仍能完成核心任务 | 通常否 |
| Bundle 成员 | B 是组合插件声明的成员 | Bundle 对 B 声明依赖 |

只有“B 缺失时 A 无法完成自己承诺的核心任务”才是强安装依赖。同团队、经常一起使用、文档提及或知识引用都不构成运行时依赖。依赖单向；Bundle 可以依赖成员，成员不得反向依赖 Bundle。

每种关系记录提供者、消费者、能力/契约、安装要求、缺失处理、Owner、兼容性和降级方式。

## 2. 运行时依赖与版本解析

Claude Code 插件 Manifest 支持 `dependencies`。条目可使用插件名、`name@marketplace` 或带版本/Marketplace 的对象；具体 schema 和版本解析以目标版本官方文档为准。

示意：

```json
{
  "name": "consumer",
  "version": "1.0.0",
  "dependencies": [
    "provider",
    { "name": "shared-tools", "version": "^2.1.0", "marketplace": "shared-marketplace" }
  ]
}
```

声明前必须确认：核心能力确实依赖提供方；存在稳定调用契约；宿主能解析并安装；版本范围和发布标签匹配；提供方缺失、禁用或不兼容时的行为可理解。

跨 Marketplace 依赖受 Marketplace 的 `allowCrossMarketplaceDependenciesOn` 等设置控制；不得假设跨市场依赖自动可用。版本约束通常依赖发布标签解析；标签、来源类型和约束语义需按目标版本核验。无约束依赖可能跟随 Marketplace 最新版本，增加升级风险；优先声明经过测试的范围。

依赖副作用需检查：缺失/禁用、版本冲突、依赖方卸载、依赖更新、约束移除后的版本漂移和回滚。失败提示至少说明依赖名、要求版本、当前状态和修复动作。

## 3. 能力协作、知识引用与可选集成

能力协作必须明确调用机制、稳定入口、输入输出、错误/超时、权限、副作用、用户确认、失败检测和降级。若平台要求被调用能力所属插件已安装，则应归类为运行时依赖；否则可按可选集成设计。

知识引用记录 Owner、引用方、被引用内容、引用方式、同步/复审机制和 Owner 迁移方案。引用方指向权威来源，不复制整套规范，也不写入 `dependencies`。

可选集成必须说明：核心能力在无提供方时如何成立；增强了什么；如何探测可用性和版本；缺失时如何降级和提示用户。不要凭名称假定平台存在 `optionalDependencies` 字段；若目标版本支持类似字段，先核验安装、解析和失败语义。

## 4. Bundle 组合插件

Bundle 是一个只负责声明组合成员和版本约束的 Plugin，不是新的专业能力格式。官方支持以插件 Manifest 的 `dependencies` 组成安装 Bundle。示意：

```json
{
  "name": "nexusops-development",
  "version": "1.0.0",
  "description": "NexusOps 开发工具组合",
  "dependencies": [
    { "name": "better-project", "version": "^4.0.0" },
    { "name": "better-harness", "version": "^0.5.0" },
    { "name": "better-plugin", "version": "^0.2.0" }
  ]
}
```

Bundle 治理：
- 说明目标用户、场景和成员组合；不要把 Marketplace 全部插件塞进一个 Bundle。
- 只纳入该场景必需或明确推荐的成员。
- 不创建 Skill、Agent、Reference 副本，不承担专业知识 Owner。
- 跨 Marketplace 成员满足目标 Marketplace 的允许列表与来源约束。
- 成员变化随 Bundle 版本发布，明确成员和版本变化。
- 不允许依赖循环；成员插件可独立安装、升级和卸载。
- Bundle 与成员之间是安装组合关系，不代表成员间存在运行时依赖。

## 5. 官方 plugin-dev 工具链与组合安装

Anthropic 官方 `plugin-dev` 提供 Claude Code 插件平台组件的开发指导与验证工具。它与 Better 系列的知识 Owner 不同：官方工具负责平台实现细节，Better Plugin 负责团队插件产品架构，Better Harness 负责内部协作编排。

- 不把官方 `plugin-dev` 设为 Better Plugin 或 Better Harness 的强制依赖；两者的架构治理必须可独立使用。
- 创建/修改 Claude Code 插件时可将其作为可选开发工具链推荐。
- 若提供完整工具链 Bundle，可在 Bundle 中声明官方插件依赖；这只意味着 Bundle 安装组合，不意味着 Better 插件成员之间存在运行时依赖。
- 跨 Marketplace 依赖必须确认 Marketplace ID、目标市场允许列表、官方插件名、版本标签和版本约束均真实可解析；未核实前不写死依赖项。
- 不复制官方源码或完整文档；保留上游链接和适用版本信息。

上游来源：https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev

## 6. Marketplace 与来源

Marketplace 是插件目录和分发入口，不拥有成员插件专业知识。一个 Marketplace 可收录多个独立插件和 Bundle。

常见来源包括：Marketplace 仓库内相对路径、GitHub 仓库、Git URL、Git 子目录、npm、HTTPS archive 和命令生成目录。选择来源时固定可追溯的 ref/SHA 或版本标签；相对路径从 Marketplace 根目录解析，避免 `..` 逃逸。来源类型和安装限制按目标版本官方文档核验。

Marketplace 条目至少维护名称和来源；可包含描述、版本、分类、标签、默认启用和其他元数据。Manifest 与 Marketplace 条目的名称/版本/描述应避免漂移，组件定义优先使用明确的唯一真相源。跨 Marketplace 依赖允许列表仅按官方文档规定的 Marketplace 层级生效。

## 7. 版本、发布与升级

采用 SemVer：
- Major：不兼容能力、接口、配置、依赖或行为变化。
- Minor：向后兼容的新能力。
- Patch：向后兼容的缺陷修复。

发布前核对 Manifest 与 Marketplace 条目、依赖范围、来源、版本标签、迁移和回滚方案。发布说明至少包含新增、变更、删除、依赖变化、兼容性、迁移和已知问题。被依赖插件的发布标签必须与实际内容匹配，不得强制移动已发布标签掩盖变化。

建议发布阶段：准备版本与迁移 → 静态检查 → 依赖解析 → 安装 → 加载与行为 → 升级兼容 → Marketplace 可发现性 → 发布后检查。安装、加载和行为分别记录证据。更新后可能需要重启会话或宿主重载；按目标版本核验。

安装范围、启用状态、自动更新、缓存、卸载数据保留和升级行为均属宿主事实，不凭经验编造。发布验证记录目标 Claude Code 版本和实际 CLI 输出。

## 8. 兼容、弃用与退役

记录支持的宿主版本、依赖范围和必要特性。删除/重命名组件、修改输入输出、改变默认行为或配置格式都要评估兼容性和版本升级。弃用先提供替代能力、迁移步骤和时间窗口；移除前检查 Marketplace 条目、依赖方、文档引用和用户配置。平台行为变化记录版本、日期和影响范围。

## 9. 依赖图与失败治理

依赖图只画安装依赖，不把知识引用画成运行时边。检查循环、无必要传递依赖、重复能力、版本冲突、无效来源、已删除调用入口、Bundle 成员缺失和升级不兼容链。

| 故障 | 必须回答 |
| --- | --- |
| 提供方未安装/禁用 | 报错、阻塞还是降级？ |
| 版本不兼容 | 拒绝加载、提示升级还是降级？ |
| 能力改名/删除 | 兼容修复与迁移路径是什么？ |
| Marketplace 不可用 | 已安装副本是否仍可用？ |
| 安装/升级失败 | 如何重试、保留现场和回滚？ |
| 用户卸载提供方 | 消费者如何提示或停止？ |

核心依赖缺失应尽早给出明确错误和修复建议；可选集成缺失不得破坏核心任务。

## 10. 验证清单

- [ ] 依赖类型分类正确，知识引用没有写入安装依赖。
- [ ] 依赖声明能被目标宿主解析，版本范围和标签可用。
- [ ] 依赖图无环，跨 Marketplace 权限满足。
- [ ] 安装、禁用、卸载、冲突和升级路径有实际证据。
- [ ] 可选集成在提供方缺失时仍能完成核心任务。
- [ ] Bundle 成员可解析、可安装，成员可独立使用。
- [ ] Marketplace 条目、Manifest 和发布版本一致。
- [ ] 未验证的平台行为明确标记 UNKNOWN。

## 官方平台资料

- Plugin dependencies: https://code.claude.com/docs/en/plugins/dependencies
- Marketplace reference: https://code.claude.com/docs/en/plugins/marketplace
- Install plugins: https://code.claude.com/docs/en/plugins/install
- Publish plugins: https://code.claude.com/docs/en/plugins/publish
