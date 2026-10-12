# code-review 插件

代码审查方法论 skill（纯方法论，无 agent）。审查者 + 被审者双视角。

| Skill | 用途 |
| --- | --- |
| `code-review-method` | 审查时机 / 精确 diff / 对抗性独立会话 / 多维度审查 / 深挖确认（防误报）/ 风险打分 / 证据四要素 / 分级结论 / 审查后写回（领域陷阱沉淀）|

## 说明

- **方法论类 skill**：`user-invocable: false`（藏 `/` 菜单），Claude 审查相关场景自动加载；由 agile-dev 的 code-reviewer agent 引用加载。
- **自包含**：规则进 skill 自己的 `references/`，不读项目本地 rules、不硬编码项目名。
- **分工边界**：本插件管「审查方法论」；spec 合规（漏做/多做/走样）归 agile-dev:spec-reviewer，写安全代码归 security 插件。

## 安装

```text
/plugin install code-review@nexusops-plugins
```
