# hook 失败静默与脚本契约

## 一、失败静默

hook 脚本绝不因自身失败阻塞 Claude：

- 脚本头 `set -uo pipefail`，每条可能失败的命令后加 `|| true`。
- stderr 重定向到 `/dev/null` 或日志文件，不弹给用户。
- 配置、凭据、解析、超时、权限失败一律静默 `exit 0`。
- 外部请求加 `--max-time`，不用无限等待。
- 观测型与注入型失败静默放行，不返回非零退出码。
- 门禁型只在确定命中违规时拒绝，判定过程出错仍静默放行。阻塞是设计决策，不是错误路径。

## 二、解释器解析

- 解析链：`command -v python3 || command -v python || command -v py`。
- 逐个 `--version` 探测，跳过 WindowsApps 商店 stub。
- 禁硬编码单名，禁假设 `python3` 一定存在。
- 启动器只做解析与转发，不解析 YAML，不写业务逻辑。

## 三、stdin JSON

- 一次读完整 stdin，再解析。
- 兼容 snake_case alias：`tool_input.file_path`、`stop_hook_active`、`cwd`。
- Windows 路径反斜杠归一正斜杠。
- 缺字段、坏 JSON 按失败静默处理，不抛栈。

## 四、输出预算

- 单次注入不超过 20 行或 2000 字符，只放结论与下一步。
- 超限内容写 `.claude/logs/<来源>/`，注入只留路径与摘要。
- 同一事实一次会话只完整注入一次，重复触发补一行状态。
- 结论先行，下一步在后；不用内部代号。

## 五、日志

- hook 日志走 CLI（`nexusops-host` 内置）。
- 插件侧禁带 hook 日志库副本。
- 日志失败不影响主流程，静默处理。

## 六、测试

- 每条 hook 行为配一条经过包装器的用例：喂 payload 给 `.sh`，断言退出码与输出。
- 覆盖正常、缺字段、坏 JSON、超时、权限不足。
- 包装器预检分支与引擎检查一一对应。
- 测试放 `hooks/tests/`，随插件分发。
