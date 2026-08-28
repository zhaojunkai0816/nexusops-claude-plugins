# jacoco 插件

本地 Java 覆盖率（**不依赖** TestLedger 平台）。

| Skill | 用途 |
| --- | --- |
| `jacoco` | maven 接入、HTML/CSV、ratchet 门禁 |
| `jacoco-cli` | 插件内置 CLI / MCP 命令 |

**怎么用 CLI 循环补自动化** → 插件 **`autotest-loop`**（方法论）。

## 内置 CLI（vendored jar）

```text
plugins/jacoco/
  bin/nexusops-jacoco          # 入口（java -jar lib/…）
  lib/nexusops-jacoco.jar      # fat jar（随插件分发）
```

```bash
# 开发机示例（marketplace 安装后路径以本机插件根为准）
JACOCO_PLUGIN=~/Code/nexusops-plugins/plugins/jacoco
$JACOCO_PLUGIN/bin/nexusops-jacoco --version
$JACOCO_PLUGIN/bin/nexusops-jacoco report <exec> --classfiles <dir> --format json
```

需 **JRE 8+**。更新 jar 见 `lib/README.md`。

可选仍用全局 `npm i -g nexusops-jacoco-cli`；**优先用插件 `bin/`**，保证版本与 skill 一致。
