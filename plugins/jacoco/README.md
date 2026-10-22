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

## mod：覆盖率驾驶舱（只读面板）

插件带一个 mod（`hooks/register.ts`，Claude Code v2.1.287+ 自动加载，旧版本忽略 `modules` 静默降级、三 skill 照常），把补测闭环的数字从命令行搬进侧栏窗格——**纯只读报表，面板零写路径**（子进程仅 `python3` 解析 config 与 `nexusops-jacoco history|show|diff` 只读取数，`$.fs` 仅 read/list/stat/exists，禁 store/analyze/suggest），失败全静默不阻塞会话：

- **打开**：`/jacoco-loop`（对齐 `/crg` 习惯）。已开再敲 = 幂等重开 + 重刷。
- **四区两态**：总览（多 label 分组全列、行覆盖率/covered/missed/类数/失配徽标/较上轮）· 趋势（形态 A 归档聚合 + 当前库值；形态 B 多 label 同序列，每序列一条不混画，轮次明细带「归档/当前」来源标注）· 缺口明细（未覆盖行数降序 + 失配标识 + 类下 top 缺口行段下钻 + 展开全部/分页至全量）· 对比（同序列最近两轮自动配对，形态 B 实时只读 diff、形态 A 模块内计算）；未初始化仓整板只给初始化指引（不代跑），单区块取数失败该区块如实缺失并保留数据时间。
- **刷新三时机**（全自动，无按钮）：打开时 · 补测入库联动（观察 `nexusops-jacoco … store` 类命令去抖 3s）· 打开期间周期（默认 180s，面板关着零子进程）。刷新失败保持上一已知数据。
- **userConfig（/config 面板配置）**：
  - `JACOCO_LOOP_PANEL_ENABLED`（boolean，默认开）：关闭后 `/jacoco-loop` 与面板不启用，三 skill 不受影响。
  - `JACOCO_LOOP_PANEL_INTERVAL_SECONDS`（number，默认 180，30–3600）：面板打开期间的自动刷新周期（秒）。
- **版本基线**：CLI v2.1.287+ / Desktop v2.1.286+ / VS Code v2.1.299+。
- mod 测试：`claude plugin test plugins/jacoco`。

## 目录结构

```text
plugins/jacoco/
├── bin/nexusops-jacoco              # CLI 入口（三 skill 共用）
├── lib/nexusops-jacoco.jar          # vendored fat jar（更新方法见 lib/README.md）
├── hooks/                           # mod：覆盖率驾驶舱（register.ts + hooks.json）
├── tests/                           # mod 测试（claude plugin test）
├── tsconfig.json                    # mod 类型检查基座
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
