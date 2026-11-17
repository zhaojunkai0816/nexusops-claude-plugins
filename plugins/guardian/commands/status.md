---
description: guardian 守卫看板——失败循环提醒记录、文件预算占用、hook 观测日志规模与异常留痕汇总
argument-hint: 无参数（可带 --reset 提示如何清状态）
allowed-tools: Bash, Read
---

# guardian 看板

人工查看守卫状态，只读不写。执行：

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/status.mjs"
```

- 出参：纯文本看板（失败签名 top、文件预算占用、活跃会话状态、异常留痕明细、日志路径与开关状态）。
- 退出码：0 正常；1 读取失败（如实展示报错，排查日志目录权限/磁盘）。

向用户呈现时：

1. 直接引用脚本输出，失败签名与异常留痕原文照抄（已脱敏）。
2. 若失败循环提醒频繁命中，提示：同签名失败集中说明根因未除，建议按「已验证/已排除/下一步」小结后再继续。
3. 若文件预算接近上限，提示：回一条消息即重授权清零，或在 `project.local.yaml` 调 `GUARDIAN_MAX_FILES`。
4. 若异常留痕非零，指出 `where` 字段定位是哪个 hook，建议查看该插件适配器。

日志目录：`<项目根>/.claude/logs/hook/`（hooks.jsonl 运行流水 / errors.jsonl 异常留痕 / state/ 会话状态，均 gitignore）。
