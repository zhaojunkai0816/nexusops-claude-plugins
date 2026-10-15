# jacoco 插件

本地 Java 覆盖率：采集 + CLI 分析 + 补测闭环（与业务仓、平台 Job 解耦）。

| Skill | 用途 |
| --- | --- |
| `jacoco` | 安装说明；单元 / 运行时 / jar / Docker 采集；Maven HTML；ratchet |
| `jacoco-cli` | 内置 CLI / 可选 MCP 命令（[references/cli-commands.md](skills/jacoco-cli/references/cli-commands.md)） |
| `jacoco-autotest-loop` | 覆盖率驱动补测闭环：循环 / ROI / `.autotest-loop/` 工作区（scripts + references + assets 脚手架） |

> 原独立插件 `autotest-loop` 已并入本插件为 skill `jacoco-autotest-loop`（2026-10），不再单独安装。

## 安装

```text
/plugin install jacoco@nexusops-plugins
```

插件根 = 本 README 所在目录（插件安装目录下的 `plugins/jacoco`）。

## 内置 CLI（vendored jar）

```text
plugins/jacoco/
  bin/nexusops-jacoco
  lib/nexusops-jacoco.jar
```

```bash
./bin/nexusops-jacoco --version
./bin/nexusops-jacoco report <exec> --classfiles <dir> --format json
```

需 **JRE 8+**。更新 jar 见 `lib/README.md`。优先插件 `bin/`，避免全局 npm 包版本漂移。

## 目录结构

```text
plugins/jacoco/
├── bin/nexusops-jacoco              # CLI 入口（三 skill 共用）
├── lib/nexusops-jacoco.jar          # vendored fat jar（更新方法见 lib/README.md）
└── skills/
    ├── jacoco/                      # 采集方法论（四档 + ratchet）
    ├── jacoco-cli/                  # CLI 细节
    │   └── references/cli-commands.md
    └── jacoco-autotest-loop/        # 补测闭环
        ├── SKILL.md
        ├── references/              # methodology.md / project-dir.md
        ├── scripts/                 # init-autotest-loop.sh / cli-from-config.sh
        └── assets/                  # .autotest-loop/ 脚手架模板（README/config/process/rounds）
```
