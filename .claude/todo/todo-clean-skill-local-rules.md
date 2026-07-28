# 待办：原子插件 skill 清项目本地 rules 引用

> 按红线条原则（见 `known-bad-patterns.md`）：所有 skill 不许读项目本地 `.claude/rules/`，规则进自己 reference 或引用其他插件 skill，项目专属靠 agent 运行时 Grep 看代码现状。
> 以下是 20 个 skill 文件里仍引用项目本地 `.claude/rules/` 的处数，后续逐个清。

## 清单（处数多的优先）

| 处数 | 文件 |
| --- | --- |
| 6 | pytest/skills/pytest-ao-scaffold/SKILL.md |
| 5 | pytest/skills/pytest-onboard-new-api/SKILL.md |
| 5 | pytest/skills/pytest-api-test-case-design/SKILL.md |
| 5 | devops/skills/devops-method/SKILL.md |
| 4 | react-coding/skills/react-coding-method/SKILL.md |
| 4 | ~~java-coding/skills/java-coding-method/SKILL.md~~ → 已改名 java-coding-style 并去项目化（见 [[todo-java-coding-skill-refine]]，完成）|
| 3 | pytest/skills/pytest-ao-architecture-reviewer/SKILL.md |
| 3 | pytest/skills/pytest-allure-report/SKILL.md |
| 3 | pytest/skills/api-test-method/SKILL.md |
| 3 | playwright/skills/ui-test-method/SKILL.md |
| 3 | junit/skills/junit/SKILL.md |
| 3 | code-review/skills/code-review-method/SKILL.md |
| 2 | product-design/skills/product-design-method/SKILL.md |
| 2 | jacoco/skills/jacoco/SKILL.md |
| 1 | pytest/skills/pytest-bdd-flow-test/SKILL.md |
| 1 | ainmm/skills/project-rules/references/memory-convention.md |
| 1 | ainmm/skills/project-rules/SKILL.md |
| 1 | product-design/skills/pm-story-split/SKILL.md |
| 1 | product-design/skills/pm-prioritize/SKILL.md |
| 1 | product-design/skills/pm-prd/SKILL.md |

## 改法（对照 known-bad-patterns.md §一）

每个 skill 的"何时读规则文件"段 / description 里的"读项目本地 .claude/rules/xxx"：

1. **通用规则** → 指向 skill 自己的 reference（同插件 `references/*.md`），或引用其他插件 skill（`plugin:skill-name`）。
2. **项目专属规则**（如某项目特殊错误响应包装类、部署命令）→ 删掉"读项目本地 .claude/rules/xxx"，改写"agent 运行时 Grep 看项目代码现状"。
3. **description 末尾**的"规则细节读项目本地 .claude/rules/xxx.md" → 删掉，只留方法论描述 + 触发词。

## 已完成（参照样板）

feature-e2e-dev 的 6 个 agent + workflow + command + e2e-loop skill 已清完，可作为改法样板：
- agent 约束块：`agents/*.md` 的"必须遵守的约束"段（引用 `plugin:skill-name`）
- workflow prompt：`workflows/feature-e2e-dev.mjs` 每个 agent 的第 1 步（"加载规则 skill：调 Skill 工具加载 plugin:skill"）
