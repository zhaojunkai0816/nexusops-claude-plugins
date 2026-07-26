---
name: plugin-marketplace-git-source-install
description: Claude Code 插件 marketplace 用 git source 安装的机制——clone 默认分支、缓存不自动刷新、push 后需重启才拉新 commit
metadata:
  type: project
---

nexusops-plugins marketplace 用 git source 安装（`source: git` + `url`），踩了三个坑：

1. **git source 默认 clone 默认分支**：不支持指定 ref/branch 字段。若默认分支是 master 但插件只在 dev，clone master 拿到空仓库。**解决：插件内容必须合到默认分支**（nexusops-plugins 的 master 与 dev 保持同步）。
2. **marketplace 缓存不自动刷新**：Claude 启动时 clone 一次 marketplace 到 `~/.claude/plugins/marketplaces/<name>/`，之后不会自动拉新 commit。push 新插件后，不重启 Claude 永远识别不到。**解决：push 后必须重启 Claude Code**。
3. **重启时机坑**：若 push 在重启之后，重启拉的是旧 commit；需再重启一次才拉到新的。

**诊断插件没装上的方法**：
- 看 `~/.claude/plugins/marketplaces/<marketplace>/` 的 git log（确认拉的哪个 commit）。
- 看 `~/.claude/plugins/installed_plugins.json`（已安装插件记录 + gitCommitSha）。
- 看 `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`（实际安装副本，hook 跑的路径；不存在 = 没装到位）。

**强制刷新**：删 `~/.claude/plugins/marketplaces/<marketplace>/` + 清 `installed_plugins.json` 里该插件的记录 → 重启 Claude 重新 clone + 安装。

**Why:** 2026-07-26 做完 crg-auto-update 插件 push `2a8eea9`，但 push 在用户重启 Claude 之后，重启拉的旧 commit `026b781`（只有 wechat-notify），crg-auto-update 没识别。排查发现 git source 缓存机制 + push/restart 时序问题。

**How to apply:**
- 插件改动 push 后，**告诉用户重启 Claude** 才生效（不能热切换）。
- 默认分支（master）必须含最新插件内容——dev 开发完合 master 再 push。
- 排查"插件没生效"按上面三步诊断（marketplace 缓存 commit → installed_plugins.json → cache 实际副本）。
- 不要手改 `~/.claude/plugins/cache/`——那是 Claude 管理的，靠重启重建。

关联 [[wechat-notify-key-separation]]、[[frontmatter-yaml-list-parsing]]。
