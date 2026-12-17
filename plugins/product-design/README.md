# product-design 插件

产品设计方法论 skill 集 + 需求文档守卫 hook（无 agent）。由 agile-dev 交付链角色按需加载。

| Skill | 用途 | 可 / 调 |
| --- | --- | --- |
| `requirements-design` | 需求文档分流与路由 / 独立会话质检（+ requirements-lifecycle / cases-e2e 两个 reference） | 否（方法论，Claude 自动加载） |
| `spec-design` | 技术设计边界、ADR 产出规则（契约只装需求与验收） | 否（方法论，Claude 自动加载） |
| `pm-prd` | 写 epic 与 feature 划分（实操） | 是 |
| `pm-story-split` | 写 `contract.json` 的 story（纵向切片 + 粒度判据，对齐三层体系；+ story-granularity / identifiers 两个 reference） | 是 |
| `pm-brainstorm` | 需求脑暴 | 是 |
| `pm-prioritize` | 需求优先级排序 | 是 |

## 说明

- **需求文档守卫（hook）**：插件带 `PostToolUse` 守卫 `requirement-guard.sh`，按路径分流校验：`docs/requirements/**` 与 `docs/spec/**` 写入调用 `nexusops-knowledge docs check --file <path>` 校验文头、状态台账与 spec 元数据；`features/features.json`、`features/<epic>/<feature>/story-*.md` 与 `contract.json` 写入调用项目级契约工具 `scripts/features.py check`（项目无该脚本则静默跳过）。通过静默，失败用 additionalContext 提示，不阻塞编辑。带 hook 的插件按项目级启用，不要用户级全局启用。
- **与 agile-dev 的衔接**：`/agile-dev:design` 调度 product-manager / product-reviewer，文档格式约定（epic `_index.md` / `feature-<name>/story-*.md` / Given-When-Then AC）与本插件一致；落盘位置由项目根 `AGENTS.md`「目录结构」段「文档落点」约定（项目初始化的敏捷需求流形态产物；存量 `.claude/rules/docs-convention.md` 兼容读取）决定，本 skill 只管文档形态。
- **自包含**：判例库（cases-e2e.md）正反例全文内嵌，不读项目本地 rules、不外链项目样本。

## 安装

```text
/plugin install product-design@nexusops-plugins
```
