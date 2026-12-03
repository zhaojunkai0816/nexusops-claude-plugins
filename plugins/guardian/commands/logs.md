---
description: '查看 hook 运行流水的人读时间线：按会话合并 guardian / lint 决策并翻译动作。'
argument-hint: '<会话 id 或一句话，如：看最近一次 / 看文件预算相关>'
allowed-tools: Bash, Read
---

# hook 流水时间线

只读查看 `.claude/logs/hook/` 的会话流水，不改任何文件。执行：

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/log.mjs" --last 200
```

按用户描述调整参数：

- 指定会话：`--session <id>`；先跑 `--list` 找 id。
- 只看某类：`--hook file-budget`（或 loop-sentinel / context-meter / handoff-guard）。
- 机器可读：`--json`。

出参：标题行 + 每条一行「时间 / hook / 动作 / 中文摘要」。退出码 0 正常；1 会话不存在或读取失败。

向用户呈现时：先一句结论（这段时间有没有异常、最需要看什么），再贴时间线；不复述脚本用法。
