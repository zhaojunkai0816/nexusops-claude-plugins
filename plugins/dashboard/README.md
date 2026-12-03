# dashboard

`/dashboard` 启动并打开 NexusOps 项目驾驶舱网页：总览、覆盖率（轮次/明细/趋势/实时热区）、Hooks 门禁流水与观测台账。

## 用法

```text
/dashboard
```

执行后：

- 驾驶舱未运行 → 后台启动 `nexusops-dashboard serve`，监听 `127.0.0.1:7319`，用系统浏览器打开。
- 已在运行 → 直接复用并打开页面（多会话、重复执行不打架）。
- 服务随 Claude Code 会话结束而退出，不留守后台进程。

页面是只读台账 UI：覆盖率数据来自 `nexusops-autotest-loop-cli` 写入的覆盖率台账（`.autotest-loop/coverage.db` 或 `project.yaml` 配置路径）；Hooks 读取当前项目的 `.claude/logs/hook/`，观测读取本机 `~/.nexusops/observation/`。没有覆盖率台账时仍可打开，覆盖率模块显示空态。

## 前置

`nexusops-dashboard` 命令需在 `PATH` 上：

```bash
# CLI 仓开发态
cd nexusops-plugins-cli/packages/dashboard && npm link

# 或安装团队私有包
npm i -g @nexusops/dashboard
```

## 配置

在 `/config` 的插件配置里可覆盖：

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `DASHBOARD_BIN` | `nexusops-dashboard` | 驾驶舱可执行文件；命令不在 PATH 时写绝对路径 |
| `DASHBOARD_PORT` | `7319` | 监听端口；端口被占用时换一个 |

## 版本基线

mod 进程内 hook 需要 Claude Code **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）。旧版本忽略 `modules` 键、静默降级，`/dashboard` 不可用。ZCode 无进程内 mod 能力，该入口不可用。
