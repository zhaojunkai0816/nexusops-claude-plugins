---
name: frontmatter-yaml-list-parsing
description: bash 脚本解析 YAML frontmatter 多行列表字段（如 repos）的坑——须匹配缩进 ^[[:space:]]+- ，不能用 ^- 否则漏缩进行
metadata:
  type: project
---

插件配置用 `.claude/<plugin>.local.md` 的 YAML frontmatter（plugin-settings skill 模式），bash 脚本用 sed/awk 解析。**多行 YAML 列表字段**（如 crg-auto-update 的 `repos:`）解析有坑：

- ❌ 用 `awk '/^repos:/{f=1;next} f&&/^- /'` 匹配列表项——**漏缩进行**。YAML 列表项是 `  - item`（行首空格 + 减号），`^-` 只匹配行首就是减号，漏掉缩进的列表项。
- ✅ 用 `awk '/^repos:[[:space:]]*$/{f=1;next} f&&/^[[:space:]]+- /{gsub(/^[[:space:]]+- /,"");gsub(/[[:space:]]*$/,"");print;next} f&&/^[^[:space:]]/{f=0}'`——
  - `repos:` 行进入列表模式
  - `^[[:space:]]+- ` 匹配缩进的列表项（行首任意空格 + 减号 + 空格）
  - `^[^[:space:]]` 遇到非缩进行（新顶级字段）退出列表模式
- **内联数组 `["a","b"]` 用 sed 解析更脆**——别用，改多行 YAML 列表格式。

**Why:** 2026-07-26 做 crg-auto-update 插件，初版 awk 用 `^- ` 匹配列表项，repos 一个都没解析出来；二版 `[^[:space:]-]` 边界误判，只解析出第一个。改用 `^[[:space:]]+- ` + 清晰边界才对。

**How to apply:**
- frontmatter 列表字段一律用**多行 YAML 格式**（`repos:` 下 `- item`），不用内联数组。
- 解析用 awk 三段式（进入列表 → 提取缩进项 → 遇非缩进退出），见 `plugins/crg-auto-update/hooks/scripts/crg-post-update.sh`。
- 标量字段用 `sed -n '/^---$/,/^---$/{ /^---$/d; p; }'` 取 frontmatter + `grep '^field:' | sed 's/field: *//'` 提取，够稳。
- 解析完测一遍：写个测试 frontmatter，脚本跑一遍确认列表全解析出来。

关联 [[plugin-marketplace-git-source-install]]（crg-auto-update 插件）、[[wechat-notify-key-separation]]。
