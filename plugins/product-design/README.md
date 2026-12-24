# product-design 插件

产品设计方法论 skill 集 + 需求文档守卫 hook（无 agent）。

| Skill | 用途 | 可 / 调 |
| --- | --- | --- |
| `requirements-design` | 需求文档分流与路由 / 独立会话质检（+ requirements-lifecycle / cases-e2e 两个 reference） | 否（方法论，Claude 自动加载） |
| `spec-design` | 技术设计边界、ADR 产出规则（契约只装需求与验收） | 否（方法论，Claude 自动加载） |
| `pm-prd` | 写 epic 与 feature 划分（实操） | 是 |
| `pm-story-split` | 写 `contract.json` 的 story（纵向切片 + 粒度判据，对齐三层体系；+ story-granularity / identifiers 两个 reference） | 是 |
| `pm-brainstorm` | 需求脑暴 | 是 |
| `pm-prioritize` | 需求优先级排序 | 是 |

## 说明

- **需求文档守卫（hook）**：插件带 `PostToolUse` 守卫 `requirement-guard.sh`，只支持 `features/` 新契约：`features/features.json`、`features/<epic>/<feature>/story-*.md`、`contract.json`、`spec.md` 写入调用项目级契约工具 `scripts/features.py check`（项目无该脚本则静默跳过）。写入旧路径 `docs/requirements/**`、`docs/spec/**` 不再校验，注入迁移提示要求改写到 `features/<epic>/<feature>/`。通过静默，失败用 additionalContext 提示，不阻塞编辑。带 hook 的插件按项目级启用，不要用户级全局启用。
- **自包含**：判例库（cases-e2e.md）正反例全文内嵌，不读项目本地 rules、不外链项目样本。

## 安装

```text
/plugin install product-design@nexusops-plugins
```
