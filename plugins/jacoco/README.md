# jacoco 插件

本地 Java 覆盖率采集与 CLI 分析（与业务仓、平台 Job 解耦）。

| Skill | 用途 |
| --- | --- |
| `jacoco` | 安装说明；单元 / 运行时 / jar / Docker 采集；Maven HTML；ratchet |
| `jacoco-cli` | 内置 CLI / 可选 MCP 命令 |

补测循环方法论 → **`autotest-loop`**。

## 安装

```text
/plugin install jacoco@nexusops-plugins
```

插件根记为 `$JACOCO_PLUGIN`。

## 内置 CLI（vendored jar）

```text
plugins/jacoco/
  bin/nexusops-jacoco
  lib/nexusops-jacoco.jar
```

```bash
$JACOCO_PLUGIN/bin/nexusops-jacoco --version
$JACOCO_PLUGIN/bin/nexusops-jacoco report <exec> --classfiles <dir> --format json
```

需 **JRE 8+**。更新 jar 见 `lib/README.md`。优先插件 `bin/`，避免全局 npm 包版本漂移。
