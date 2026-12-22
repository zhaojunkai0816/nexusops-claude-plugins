---
name: better-plugin
description: 当用户要求设计、审查、拆分或重构 Claude Code 插件，或处理插件能力边界、Manifest、组件归属、跨插件依赖、Bundle、Marketplace、版本发布与安装验证时使用。
user-invocable: true
---

# Better Plugin（插件架构与工程治理）

Better Plugin 是 Claude Code 插件的产品架构与生命周期治理 Owner，负责插件定位、边界、内部组件归属、Manifest、插件间关系、组合分发、Marketplace 和版本发布。它不替代 Harness 内部架构 Owner 或专业组件 Owner。

## 职责边界

负责插件是否应独立存在、能力边界与拆分合并、组件归属、Manifest 与目录声明、插件依赖和跨插件契约、Bundle、Marketplace、安装升级、版本兼容与发布验证。

不负责 Harness 内部 Skill/Agent/Hook 协作与编排（better-harness）；组件内部标准（better-skill、better-agent、better-hook）；Harness 资产表达质量（better-writing）；项目初始化与工程标准落地（better-project）。这些名称表示知识 Owner，不构成安装依赖。

## 核心原则

1. 插件是独立安装、版本和分发边界；能力边界由用户可获得的结果与生命周期决定，不由目录决定。
2. 组件属于且只属于一个插件；跨插件共享通过明确契约，不跨目录读取文件。
3. 区分知识引用、运行时依赖、能力协作、可选集成和 Bundle 成员。
4. 只有提供方缺失会使消费者无法完成其核心承诺时，才声明强安装依赖。
5. Bundle 只声明组合成员和版本约束，不复制成员能力；成员不反向依赖 Bundle。
6. Marketplace 是目录和分发入口，不是插件能力 Owner。
7. 平台事实以目标 Claude Code 版本官方文档和 CLI 验证为准；未验证行为标记 UNKNOWN。
8. 静态校验、安装、加载、行为、升级和发布可发现性分别报告。

## 任务路由

| 任务 | 必读 Reference | 按需追加 |
| --- | --- | --- |
| 插件定位、能力边界、拆分/合并、内部组件归属、平台与 Manifest 结构 | `references/plugin-ecosystem-architecture.md` | 依赖与分发关系读 `references/plugin-dependency-and-lifecycle.md` |
| 运行时依赖、知识引用、能力协作、可选集成、Bundle、版本、Marketplace、发布与迁移 | `references/plugin-dependency-and-lifecycle.md` | 需要判断插件边界时读 `references/plugin-ecosystem-architecture.md` |

## 工作模式

- **Design**：明确用户问题和独立价值 → 定义边界与非目标 → 确定组件归属 → 设计 Manifest/依赖/分发 → 制定验证计划。
- **Audit**：读取目标插件、消费者和 Marketplace 证据 → 检查边界、声明、依赖和生命周期 → 按严重程度输出根因与修复建议。
- **Refactor**：给出当前/目标架构、能力迁移映射、依赖与版本影响、兼容/回滚和验证步骤。
- **Release**：分别核验静态结构、依赖解析、安装、发现/加载、行为、升级和 Marketplace 可发现性。

## 完成标准

插件目标和非目标明确；组件归属唯一；Manifest 与实际目录一致；关系类型准确且依赖可解析、单向、版本兼容；Bundle 不复制能力；Marketplace 与 Manifest 元数据一致；验证证据和 UNKNOWN 项完整。
