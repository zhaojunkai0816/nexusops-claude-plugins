# product-design 插件

产品设计方法论 skill 集 + 需求文档守卫 hook（无 agent）。由 agile-dev 产品角色 agent 加载。

| Skill | 用途 | 可 / 调 |
| --- | --- | --- |
| `requirements-design` | 需求优先级决策 / 产品视角需求规格产出（用户故事+Given-When-Then AC+业务规则与字段约束表+非目标）/ 独立会话质检 / 文档体系分流（+ writing-rules / spec-contract / requirements-lifecycle / identifiers / migration / cases-e2e 六个 reference） | 否（方法论，Claude 自动加载） |
| `pm-prd` | 写 epic `_index.md`（实操） | 是 |
| `pm-story-split` | 拆 `story-*.md`（纵向切片 + 粒度判据，对齐三层体系） | 是 |
| `pm-brainstorm` | 需求脑暴 | 是 |
| `pm-prioritize` | 需求优先级排序 | 是 |

## 说明

- **需求文档守卫（hook）**：插件带 `PostToolUse` 守卫 `requirement-guard.sh`，只处理 `docs/requirements/**` 与 `docs/spec/**` 的写入，调用 `nexusops-knowledge docs check --file <path>` 校验文头、状态台账与 spec 元数据；通过静默，失败用 additionalContext 提示，不阻塞编辑。带 hook 的插件按项目级启用，不要用户级全局启用。
- **与 agile-dev 的衔接**：`/agile-dev:design` 调度 product-manager / product-reviewer，文档格式约定（epic `_index.md` / `feature-<name>/story-*.md` / Given-When-Then AC）与本插件一致；落盘位置由项目根 `AGENTS.md`「目录结构」段「文档落点」约定（项目初始化的敏捷需求流形态产物；存量 `.claude/rules/docs-convention.md` 兼容读取）决定，本 skill 只管文档形态。
- **自包含**：判例库（cases-e2e.md）正反例全文内嵌，不读项目本地 rules、不外链项目样本。

## 安装

```text
/plugin install product-design@nexusops-plugins
```
