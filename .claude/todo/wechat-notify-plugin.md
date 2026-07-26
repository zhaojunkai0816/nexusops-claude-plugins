# 企微通知插件（nexusops-plugins marketplace 的第一个插件）

## 背景

用户要把"Claude 需要确认时发企微通知"做成**可复用插件**，放到独立仓库 `git@codeup.aliyun.com:nexusops/ai/nexusops-plugins.git`。已 clone 到 `/Users/zhaojunkai/Code/nexusops-plugins/`（与 nexusops 工作区同级，sibling 仓库），当前在 dev 分支，只有云效默认 README。

## 目标 + 成功标准（前置断言）

**目标**：把 `nexusops-plugins` 仓库做成一个 **marketplace**（可放多个插件），第一个插件 `wechat-notify` 实现 Notification 事件触发时发企微消息。安装一次，跨项目复用。

**成功标准（可验证）**：
1. 仓库结构符合 plugin-structure skill 标准（`.claude-plugin/marketplace.json` + `plugins/wechat-notify/` 下 `.claude-plugin/plugin.json` + `hooks/`）。
2. 在 `~/.claude/settings.json` 注册该 marketplace + 启用插件后，`/hooks` 能看到 wechat-notify 的 Notification hook。
3. 触发 Notification 时，企微群收到消息（含事件 + cwd）。
4. webhook key **不进任何 git 仓库**（放 `~/.claude/hooks/wechat-webhook-key.txt`，全局目录不进 git）。
5. key 缺失时脚本静默退出，不报错、不阻塞 Claude。
6. 插件 push 到远程 dev 分支。

## 已确认的事实

- **企微 webhook 实测可用**：`curl` 返回 `{"errcode":0,"errmsg":"ok"}`。
- **marketplace.json 格式**：参考 yuque/ui-ux-pro-max 实例，`name`+`owner`+`plugins[]`（每个 `name`/`source`/`description`/`version`）。
- **安装机制**：`~/.claude/settings.json` 的 `extraKnownMarketplaces` 注册 marketplace（`source: file` + 本地路径），`enabledPlugins` 启用插件（`<plugin-name>@<marketplace-name>`）。参考 cscec-plugins 已有的 file source 注册方式。
- **`${CLAUDE_PLUGIN_ROOT}`**：hook command 用此变量做可移植路径，不写死绝对路径。
- **key 隔离**：`~/.claude/` 不在任何 git 仓库下，key 放这里天然不进 git，跨项目可复用。
- **Notification payload**：通用字段 `hook_event_name`/`cwd` 确定有；message 字段待实测（脚本同时 dump 落盘，下次触发采集真实结构后优化）。

## 仓库结构（最终）

```
nexusops-plugins/                          # 仓库根 = marketplace
├── .claude-plugin/
│   └── marketplace.json                   # marketplace 清单
├── plugins/
│   └── wechat-notify/                      # 第一个插件
│       ├── .claude-plugin/
│       │   └── plugin.json                 # 插件 manifest
│       ├── hooks/
│       │   ├── hooks.json                  # Notification hook 配置
│       │   └── scripts/
│       │       └── wechat-notify.sh        # 发企微消息脚本
│       └── README.md                       # 插件说明
├── README.md                               # 仓库说明（覆盖云效默认模板）
└── .gitignore                              # 忽略 OS/编辑器噪音
```

> marketplace 的 `source` 字段用相对路径 `./plugins/wechat-notify` 指向插件子目录（yuque 模式）。

## 改动清单

### 1. 仓库根 `.claude-plugin/marketplace.json`

```json
{
  "name": "nexusops-plugins",
  "owner": { "name": "zhaojunkai" },
  "plugins": [
    {
      "name": "wechat-notify",
      "source": "./plugins/wechat-notify",
      "description": "Claude Code 需要确认时发企业微信群通知（Notification hook → 企微 webhook）",
      "version": "0.1.0"
    }
  ]
}
```

### 2. 插件 `plugins/wechat-notify/.claude-plugin/plugin.json`

```json
{
  "name": "wechat-notify",
  "version": "0.1.0",
  "description": "Claude Code 需要确认时发企业微信群通知（Notification hook → 企微 webhook）",
  "author": { "name": "zhaojunkai" }
}
```

### 3. 插件 `plugins/wechat-notify/hooks/hooks.json`

```json
{
  "Notification": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/wechat-notify.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

> 用 `${CLAUDE_PLUGIN_ROOT}` 可移植路径，不写死绝对路径。

### 4. 插件 `plugins/wechat-notify/hooks/scripts/wechat-notify.sh`

逻辑：
1. 读 stdin（Notification payload JSON）。
2. 提取 `hook_event_name`、`cwd`（通用确定字段）。
3. **dump 完整 payload 到 `~/.claude/hooks/last-notification-payload.json`**（诊断用，确认 message 字段结构后优化消息格式）。
4. 读 key：先 `$WECHAT_WEBHOOK_KEY`，fallback `~/.claude/hooks/wechat-webhook-key.txt`，都无则静默 exit 0。
5. 组装消息文本：`Claude 需要你确认\n事件: <hook_event_name>\n目录: <cwd 短路径>`。
6. 用 `jq -Rs` 构造企微 text 消息 JSON body（防转义错）。
7. `curl --max-time 5` POST 企微 webhook，`|| true` 静默失败。
8. `set -uo pipefail`，stderr 重定向，绝不阻塞 Claude。

### 5. 全局 key 文件 `~/.claude/hooks/wechat-webhook-key.txt`（不进 git）

纯文本一行：`<你的企微机器人 key>`，`chmod 600`。`~/.claude/` 不在任何 git 仓库。

### 6. 仓库 README.md（覆盖云效默认模板）

说明 marketplace 定位、插件列表、安装方式、key 配置。

### 7. 仓库 `.gitignore`

忽略 `.DS_Store`、`*.tmp` 等 OS/编辑器噪音。

### 8. 启用配置：`~/.claude/settings.json`

在 `extraKnownMarketplaces` 加：
```json
"nexusops-plugins": {
  "source": {
    "source": "file",
    "path": "/Users/zhaojunkai/Code/nexusops-plugins/.claude-plugin/marketplace.json"
  }
}
```
在 `enabledPlugins` 加：`"wechat-notify@nexusops-plugins": true`

> 这是用户全局配置，不进任何项目 git。

## 验证（Gate）

无代码编译 Gate。验证靠：

1. **JSON 合法性**：`jq .` 校验 marketplace.json / plugin.json / hooks.json。
2. **脚本独立测试**：写 key 文件 → `echo '{"hook_event_name":"Notification","cwd":"/test"}' | bash wechat-notify.sh` → 企微收到消息；删 key → 静默 exit 0。
3. **curl 超时兜底**：模拟失败 → 5s 内退出不卡住。
4. **payload dump**：脚本跑一次后看 `~/.claude/hooks/last-notification-payload.json`，确认 Notification 真实字段，据此优化消息格式（标记 ⚠ 待端到端）。
5. **重启 Claude**：`/hooks` 看 wechat-notify 的 Notification hook 注册成功。

## 置信度自评

- **marketplace.json / plugin.json 格式**：高 >90%（有 yuque/ui-ux-pro-max 实例参照）。
- **file source 注册方式**：高（cscec-plugins 已有先例，settings.json 已有 file source 字段）。
- **Notification hook 触发**：高（hook 文档明确）。
- **payload message 字段**：中——通用字段确定，message 待 dump 确认。初版用确定字段，⚠ 待优化。
- **`${CLAUDE_PLUGIN_ROOT}` 在 hook command 生效**：高（plugin-structure skill 明确此变量在 hook 命令中可用）。

## 不做的事（明确边界）

- **key 不进任何 git**（放 ~/.claude/，插件代码只读不存 key）。
- **不把插件做成 npm 包式**（chrome-devtools-mcp 那种 package.json/rollup 是 MCP server 型，太重；我们是纯 hook 型，最简结构）。
- **不依赖未确认的 payload 字段**（初版用 hook_event_name + cwd，dump 后优化）。
- **不改 nexusops 工作区的 .claude/settings.json**（之前加的 CRG hook 保留，企微通知走全局 ~/.claude/ 启用，不污染项目配置）。
- **不动现有的 CRG hook**（已在 nexusops 工作区 .claude/，与本次独立）。

## 提交规划

- 仓库内文件建完 → `git add` + `git commit`（中文 conventional-commits，无 AI 署名 trailer）→ `git push origin dev`。
- `~/.claude/settings.json` 改动不进 git（用户全局配置，本机 only）。
