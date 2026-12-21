# Better Harness 第二阶段实现记录：Skill 规范归属与确定性检查

## 1. 实施范围

- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 本阶段基线：`10627a54cbc217467e4c42411ed57ed6e98b88ac206b9845a24337bc92567a7d`
- 本阶段当前验证快照：`92ce9c8d70cf17fb063c669d4d886e0b807bc35a1f22008e6acd2d0fa72e87ad`
- 范围：Better Writing 规范路由、插件 Markdown 引用检查、项目 Harness 资产盘点、Hook 配置检查和 CI。
- 本阶段没有新增 Skill、Agent、Command 或 Hook；没有删除专业方法、案例或历史审计报告。

## 2. 写作规范单一归属

此前 `better-writing/references/writing-standard.md` 同时包含通用写作标准和大量资产专项写法，而这些专项内容已经在其他参考资料中有独立 Owner，形成重复维护风险。

已调整为：

| 规范文件 | 唯一职责 |
| --- | --- |
| `writing-standard.md` | 通用表达质量、规范类别、证据等级、官方样本使用边界、审查严重程度和案例记录标准 |
| `component-writing.md` | Skill、Command、Agent、Hook 和 Script 的组件表达方式 |
| `readme-and-report-writing.md` | Marketplace / Plugin / Project README、审计报告、迁移和交付总结 |
| `project-context-writing.md` | CLAUDE.md、AGENTS.md、项目 Rules 与项目上下文表达 |
| `chinese-technical-writing.md` | 中文技术表达 |
| `style-guide.md` | 跨组件简明表达校准 |
| `review-examples.md` | 写作判例和官方样本案例 |

迁移保留了原有规则的适用意图，将 Marketplace 与 Plugin README 细则归入 README 专项文件，将脚本使用说明归入组件专项文件，将项目上下文规则归入上下文专项文件。通用标准不再重复维护这些资产类型的详细写法。

同时更新 `better-writing/SKILL.md` 的规范路由，明确 Script 使用说明归入组件专项规范。历史文本中已退役的 `better-skill/references/writing-style.md` 不再被列为现行规范来源。

## 3. 插件级 Markdown 引用校验

`scripts/validate.py` 原先只检查 Skills、Agents、Commands 入口文件中的引用，References、docs 和 README 的链接没有纳入同一检查范围。

本次调整：

- 扫描插件目录下全部 Markdown 文件，包括 README、docs、Skills、Agents、Commands 和 References。
- 检查普通 Markdown 链接、引用式链接、明确写出的本地资源路径和代码中的资源路径。
- 对真实路径执行解析，阻止通过 `..` 或符号链接逃出允许目录。
- 插件根目录 README 可以引用仓库根目录的 `.claude/reports/`；其他插件资产仍必须留在插件根目录内。
- 支持本地文件和目录链接；外部 URL 与纯锚点不作为本地文件处理。
- 避免将“references / examples / scripts”等普通分类文字误判为资源路径。

测试覆盖了 References 和 docs 内损坏链接、引用式 Markdown 链接、仓库报告链接、插件目录逃逸和普通文字误报。\n\n插件盘点脚本 `inspect_harness.py` 也已补齐 docs、tests、集成配置候选和 scripts 目录下所有脚本文件的清单；排除 `.git`、`node_modules`、`.venv`、`__pycache__` 和 `.pyc`，避免把 CI 编译生成物计入资产。

## 4. 项目级资产盘点

`scripts/inventory.py` 过去主要扫描仓库根目录下的历史布局，容易漏掉 Claude Code 项目级 Harness 的标准 `.claude/` 目录。

现在同时识别：

- Skills：`.claude/skills/**/SKILL.md` 和根目录历史布局；
- Agents：`.claude/agents/**` 和根目录历史布局；
- Commands：`.claude/commands/**` 和根目录历史布局；
- Rules：`.claude/rules/**`；
- Hooks：`.claude/hooks/hooks.json`、历史 hooks 配置，以及真正包含 `hooks` 字段的 `.claude/settings.json` / `settings.local.json`；
- Scripts：`.claude/scripts/**` 和根目录脚本；
- 上下文：根目录及嵌套的 `CLAUDE.md` / `AGENTS.md`。

设置文件单独列出；只有包含 `hooks` 字段时才计入 Hook 配置。盘点排除 `.git`、`node_modules`、`.venv`、`__pycache__` 和 `.pyc`，避免把生成文件当作项目资产。

盘点仍然只是静态线索，不代表宿主已发现、加载或执行资产。

## 5. Hook 配置检查与 CI

- `validate_hooks_config.py` 修正超时字段检查：JSON 布尔值 `true` 不再被 Python 的 `bool` 子类关系误判为正整数。
- 单元测试增加布尔超时拒绝案例。
- GitHub Actions 明确设置 `contents: read`。
- CI 使用事件对应的不可变 commit SHA 下载归档，避免在工作流排队期间分支移动造成检查快照漂移。
- 增加 Hook 配置发现步骤：存在 `hooks.json` 时执行结构校验；没有 Hook 配置时不制造空配置或虚假测试。
- 继续执行 Python 编译、插件清单/引用检查、资产盘点、Agent 静态检查和单元测试。

## 6. 验证结果

**CI 成功**

- GitHub Actions Run：`50769668974`
- 结果：`success`
- Python 脚本编译：通过
- 插件 manifest / Marketplace / 组件 frontmatter：通过
- 插件全部 Markdown 本地引用：通过
- 插件资产盘点：通过
- Agent 静态配置检查：通过
- Hook 配置检查步骤：通过（当前插件没有实际 Hook 配置；Hook 校验器由单元测试覆盖）
- 单元测试：20 项全部通过

[查看 GitHub Actions 运行记录](https://github.com/zhaojunkai0816/nexusops-claude-plugins/actions/runs/50769668974)

## 7. 验证边界与后续

本轮 CI 证明的是当前覆盖范围内的静态检查和单元测试，不证明 Claude Code 宿主中的 Skill 触发、Command 发现、Agent 预加载、Hook 运行或权限边界。

后续继续处理：

1. 对六个专业 Skill 的触发描述、核心方法与 Reference 加载路由进行交叉检查，确认没有隐式依赖和失效资源路由。
2. 检查剩余 Script 的调用方、参数、输出、退出语义和测试覆盖。
3. 检查 CI 是否覆盖所有实际组件和配置，并避免盘点与检查范围不一致。
4. 完成插件整体知识归属与依赖关系的最终一致性核验。

本报告记录的是第二阶段已实施内容，不代表整个 Better Harness 插件优化已经完成。
