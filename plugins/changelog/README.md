# changelog

CHANGELOG / 发布说明生成 skill 插件（实操类，可 `/changelog:changelog-generator` 调用）。借鉴 CodeBuddy `changelog-generator` 蒸馏改造：补 conventional-commits 分类映射表（对齐团队中文 conventional commit 习惯）、翻译三问、噪音过滤例外规则、验证清单。

## 组件

- `skills/changelog-generator/SKILL.md`：范围取定 → 前缀分类映射 → 技术提交翻译成用户语言 → 噪音过滤 → Keep a Changelog 格式 / `CHANGELOG_STYLE.md` 自定义语气 → 变体（商店文案/周报/内部版）

## 边界

- commit 规范检查 → ainmm（commit-msg 门禁）/ 项目 Gate
- 版本号决策（semver bump）→ 不在本 skill
