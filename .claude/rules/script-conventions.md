---
paths:
  - "scripts/**"
  - ".githooks/**"
  - "plugins/**/hooks/**"
  - "plugins/**/scripts/**"
  - "**/*.sh"
  - "**/*.py"
  - "**/*.mjs"
---

# 脚本规范（语言选型与跨平台）

> 适用：插件 hook 脚本、仓库 `scripts/`、`.githooks/`、生成到消费项目的运维脚本。本文件管语言选型与通用跨平台约束；hook 特有的装配 / 触发兼容见 [`plugin-authoring.md`](plugin-authoring.md) 形态与选型节。

## 一、语言选型（shell / Python / Node）

- **shell（bash）**：入口编排、环境探测、命令分发、短管道、零依赖启动——如 `scripts/setup.sh` 本身要在 Python 可用性未知时运行。
- **Python**：解析 JSON / YAML / TOML、规则引擎、结构化输出、复杂分支、需要单测的逻辑——现有 `precommit-check.py` / `manifest-check.py` / `repo-lint.py` / `scaffold.py`。
- **Node / TypeScript**：已属 JS 生态或 mod 形态。
- 判据：纯转发、几十行以内的编排归 shell；出现数据解析、状态机、报告结构归 Python；不要为风格统一重写薄包装。
- **禁**shell 内嵌大段 Python heredoc 或复杂 jq 表达式——直接落 `scripts/*.py`。
- **禁**Python 只做 `subprocess.run` 转发——多一层依赖，日志与退出码反而更绕。
- **禁**shell 解析 YAML（红线，见 `plugin-config.md`）。

## 二、跨平台（Linux / macOS / Windows Git Bash）

- Windows 统一走 Git Bash；shebang `#!/usr/bin/env bash`；仓库 `.gitattributes` 强制 `.sh` / `.py` / `.githooks/*` 用 LF。
- **禁 GNU / Linux 专属**：`readlink -f`、`realpath`、`stat -c`、`date -d`、`grep -P`、`xargs -r`、`/dev/tcp`。`sed -i` 在 macOS 需 `-i ''`，优先临时文件或 `python3`。
- **禁 bash 4+ 特性**（macOS 自带 bash 3.2）：关联数组 `declare -A`、`${var,,}` / `${var^^}`、`mapfile` / `readarray`、`globstar`。
- **解释器解析链**：`python3 → python → py`，逐个 `--version` 探测（跳过 WindowsApps 商店 stub）；**禁**硬编码单名。
- **路径**：脚本自定位用 `ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"`；临时目录用 `mktemp -d`；stdin JSON 的 Windows 反斜杠归一正斜杠后再用。
- **平台缺能力优雅跳过**：`pgrep` / `kill -STOP` 在 Windows 没有——无该能力时跳过并说明，不报错中断。
- Python / Node 脚本用各自路径库（`pathlib` / `node:path`），不拼 `/`，不假设 POSIX。

## 三、脚本入口与契约

- 确定性、反复调用的操作（起服务 / 构建 / 检查 / 测试 / 预检 / 部署）必须有脚本入口；文档只写入口 + 参数 + 退出码。
- 落 `scripts/` 或项目既有 `deploy/`；已有自定义脚本只引用、不覆盖。
- 非交互、幂等、`set -euo pipefail`（hook 脚本按失败静默规则另算）、`-h/--help`、退出码 `0/1/2`。
- 真实执行并自证（构建校验产物、起服务探活），不静默成功。

### AI 可调工具的输出契约

插件的 CLI / 脚本最终由模型调用，接口按三处设计（Describe / Argument / Result）：

- **参数**：单工具 3–5 个，扁平基础类型 + enum 锁取值；租户、凭据、分页默认值等宿主已知信息由代码注入，不进参数让模型猜。
- **返回**：只给决策字段（行号、总数、路径、状态）；大结果落文件，返回路径与摘要，不原样回灌后端全量字段。
- **报错**：结构化错误码 + 回显关键入参 + 一行 `hint`（下一步怎么改）；禁裸堆栈和光秃秃的 `500 Error`。
- 同一契约适用于 hook 的 deny reason / `additionalContext` 与 agent 工具：先说人话结论，再给下一步。

## 四、验证

- `bash scripts/verify.sh` 跑 `bash -n` + 跨平台扫描（CRLF / GNU-only / bash 4+ 模式），覆盖仓库 `scripts/`、`.githooks/` 与自研插件的 shell 脚本。
- 新增脚本至少在本机（macOS / Linux）跑通；Windows 侧按 [`plugin-authoring.md`](plugin-authoring.md) 的 Git Bash / PowerShell 降级规则处理，不在脚本里写两套平台逻辑。
- 收录插件（有 `upstream.json`）的脚本原样保留，不纳入本仓跨平台改造。

## 红线

- **禁**为兼容性在脚本里写两套平台分支——优先可移植写法；确需分叉才用 `uname` 检测，并只分叉必要的一行。
- **禁**脚本硬编码绝对路径——用 `${CLAUDE_PLUGIN_ROOT}` 或脚本自定位。
- **禁**提交 CRLF 的 `.sh` / `.py` / `.githooks/*`。
- **禁**把解析/规则逻辑塞进 shell——按第一节选型落 `scripts/*.py`。
