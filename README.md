# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace。

## 插件列表

| 插件 | 说明 |
| --- | --- |
| [wechat-notify](plugins/wechat-notify/) | Claude Code 需要确认时发企业微信群通知（Notification hook → 企微 webhook） |
| [crg-auto-update](plugins/crg-auto-update/) | code-review-graph 图谱自动更新（PostToolUse 路由子仓库 + SessionStart 自启 daemon） |
| [nexusops-review](plugins/nexusops-review/) | 规则审查（skill 型：加载项目 .claude/rules/ 逐条核对，对话输出 + 落档；一套服务 nexusops devops 与 test-ledger） |

## 安装

在 `~/.claude/settings.json` 注册本 marketplace + 启用插件：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "/Users/zhaojunkai/Code/nexusops-plugins/.claude-plugin/marketplace.json"
      }
    }
  },
  "enabledPlugins": {
    "wechat-notify@nexusops-plugins": true
  }
}
```

> `path` 改成本机 clone 仓库的实际路径。改完重启 Claude Code 生效。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单
└── plugins/<plugin-name>/             # 每个插件一个子目录
    ├── .claude-plugin/plugin.json
    └── hooks/ 或 skills/...
```

新增插件：在 `plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项。
