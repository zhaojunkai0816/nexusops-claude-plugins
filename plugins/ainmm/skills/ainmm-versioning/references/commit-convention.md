# 提交规范（Conventional Commits——版本与 CHANGELOG 的信号层）

> 版本管理的信号层：提交的 type 是版本位的计算输入，也是 CHANGELOG 的分类依据。格式细节（语言、subject 长度、scope 是否必填、扩展 type）按团队项目规范为准（项目填实版落 `.claude/rules/versioning.md`），本文件给通用骨架与版本映射。

## 格式

`<type>(<scope>): <subject>`

- **type 必填**（下方矩阵），**scope 强烈建议**（受影响面：模块/包/层名；团队规范可收紧为必填）。
- subject 祈使句，一行说清「做了什么」；细节与 why 进 body。
- 破坏性变更必须显式：type 后 `!`（如 `feat!:`）或 body/footer 带 `BREAKING CHANGE: <说明 + 迁移方式>`——格式校验器验不了语义，显式标记是 major 升版的唯一依据。

## type 矩阵（版本位 + CHANGELOG 归类统一表）

| type | 版本位 | CHANGELOG 归类 |
| --- | --- | --- |
| `feat` | minor | ✨ 新功能 |
| `fix` | patch | 🐛 修复 |
| `perf` | patch | ⚡ 优化（有用户可感收益才列） |
| `refactor` / `test` / `docs` / `ci` / `build` / `chore` / `style` / `typo` | 不驱动版本 | 噪音，默认不出现（内部版可归「内部改进」） |
| 任意 type + `!` / `BREAKING CHANGE` | **major** | 💥 破坏性变更（置顶 + 迁移提示） |
| `feat-wip`（团队扩展示例） | 不驱动版本 | 不出现（WIP 不得顶高版本） |

- **一张表两个消费者**：发版脚本取「版本位」列算 next version；CHANGELOG 生成取「归类」列分组（翻译与过滤规则见 [changelog.md](changelog.md)）。
- 团队可扩展 type（`optimize` / `revert` 等）——扩展时必须同时定义「版本位」「归类」两列，不留悬空 type。

## release 提交（发版脚本的产物）

- 格式 `chore(release): vX.Y.Z`——仓库里**唯一允许携带版本字段变更**的提交。
- 发版脚本打该提交时 `--no-verify` 过 Gate0 freeze 门禁（见 [versioning.md](versioning.md) 四节）——版本变更只出现在发版提交。

## AI 纪律（硬约束）

- **AI 禁改版本字段**：package.json `version` / pom `<revision>` / manifest.json `version` 只由发版脚本改——AI 高频提交下，比「忘升」更常见的是「乱升」，把改版本从 AI 的合法操作里移除。
- **type 准确是版本正确性的上游**：把 fix 写成 feat 就多升一档——type 的真值由人合并 PR 时确认，拿不准在 PR 描述里说明；BREAKING/major 必过人。
- **AI 不单独发版**：发版走发版脚本 / release PR，由人触发。
- **commit message 禁 AI 署名 trailer**（正文结束即结束）——LLM 遵守是第一道防线，`ainmm:ainmm-norms` 的 `references/scripts/check-ai-signature.sh`（commit-msg hook）兜底拦截并剥自动注入项。
