---
description: "guardian 守卫看板：失败循环提醒记录、文件预算占用、hook 观测日志规模与异常留痕汇总。"
argument-hint: "无参数（说「重置」可清状态）"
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

1. 先给一句结论（有没有异常、最需要关注什么），再引用脚本输出；失败签名与异常留痕原文照抄（已脱敏）。
2. 同一失败反复出现 → 提示根因未除，建议按「已验证 / 已排除 / 下一步」小结后再继续。
3. 文件预算接近上限 → 提示：回一条消息即可重新授权清零；或在 `project.local.yaml` 把上限调大。
4. 有待续接的交接 → 列出文件路径，提示用户：可新开会话（guardian 会自动指路），或手动 `bash "${CLAUDE_PLUGIN_ROOT}/scripts/handoff.sh" spawn <交接文件>` 拉起后继会话。
5. 有异常留痕 → 用其中的来源字段指出是哪个插件，再去看该插件的 hook 启动器与日志流水。

用户可见文本不出现内部代号（W/B 档、规则 ID、脚本名、环境变量）；需要指代时换成结果语言。

日志目录：`<项目根>/.claude/logs/hook/`（sessions/<会话>/<插件>-<钩子>.jsonl 运行流水 / errors.jsonl 异常留痕 / state/ 会话状态，均 gitignore）。
