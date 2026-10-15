# lucide-icons

Lucide 图标搜索/下载/定制 CLI skill——UI 写码要图标时搜名、下 SVG/React 组件、定制 color/size/stroke-width。**UI 禁 emoji 当图标**，图标一律走本 skill 或项目既有图标库。

## 安装

marketplace 启用即可（见根 README）。skill 首次使用前需装依赖（Node ≥18）：

```bash
cd "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts" && npm install
# 可选：npm install lucide-static（离线图标源，免 GitHub 限流）
```

> 依赖装在 marketplace 缓存目录内，插件更新后需重跑一次 npm install。

## 用法

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts/lucide.js" search heart
node "${CLAUDE_PLUGIN_ROOT}/skills/lucide-icons/scripts/lucide.js" download heart --format svg,react -o ./src/icons/
```

完整命令与输出示例见 [skills/lucide-icons/SKILL.md](skills/lucide-icons/SKILL.md) 与 [skills/lucide-icons/README.md](skills/lucide-icons/README.md)。

## 推荐提示词

```
帮我搜一下和「上传」相关的图标，下载一个合适的到 src/icons/，要 React 组件
```

```
给这个按钮加个星星图标，20px，描边 1.5
```

## 来源与同步

- 复制自 CodeBuddy cb_teams marketplace 的 modern-webapp 插件（lucide-icons skill），已清理 CodeBuddy 路径/措辞（`~/.codebuddy` → `${CLAUDE_PLUGIN_ROOT}`、User-Agent、package.json 描述），并适配 SKILL.md frontmatter（allowed-tools 换 Claude Code 语法、补触发描述）。
- 上游无公开 git 仓库，**不参与 `scripts/upstream.py` 同步**（无 upstream.json）；如需更新，人工比对 cb_teams 新版后复制 + 重放上述清理。
- 图标本体来自 [lucide-icons/lucide](https://github.com/lucide-icons/lucide)（脚本运行时按 lucide-static → GitHub Raw → GitHub API 顺序取数）；脚本代码 MIT（见 skills/lucide-icons/scripts/package.json 与 README License 节）。

## 与其他插件分工

| 职责 | 归属 |
| --- | --- |
| 图标搜索/下载/定制（Lucide） | 本插件 |
| antd 项目的 @ant-design/icons 与组件知识 | antd 插件 |
| React 编码方法论与 lint 红线 | react 插件 |
| 设计系统/配色/字体知识查询 | ui-ux-pro-max 插件 |
