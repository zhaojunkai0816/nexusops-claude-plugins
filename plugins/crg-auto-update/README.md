# crg-auto-update

code-review-graph 图谱自动更新：编辑文件后按配置路由到对应子仓库做增量更新，会话开始时自动拉起 daemon。

## 工作原理

```
编辑文件 → PostToolUse hook → 读 .claude/code-review-graph.yaml 配置
        → 按 mode 路由（single 直接 update / multi 前缀匹配子仓库）→ CRG incremental update

会话开始 → SessionStart hook → 检查 daemon 状态 → 未运行则自动 daemon start
                              → 已运行但配置的子仓库未监听 → stderr 打印提示（跑 /crg-setup / /crg-update / /crg-doctor）
```

## Slash Commands

插件提供三个 slash command，在 Claude Code 对话里输入即可：

### `/crg-setup` —— 首次接入一键建图

读项目 `.claude/code-review-graph.yaml`，对每个子仓库执行 `register` + `build` + `daemon add`，重启 daemon 拉起 watcher，验证图谱非空与 watcher alive。新项目第一次用 CRG 跑这个，避免漏步导致图谱空覆盖。假设全部仓库都没建图，全量 build。

### `/crg-update` —— 配置变更后同步（幂等）

改完 `.claude/code-review-graph.yaml`（加/删/改 repos 列表、改路径、改 mode）后跑这个。比对当前配置与已接入状态，把每个仓库归到三态：已就绪（跳过）/ 部分就绪（只补缺的步骤）/ 全新（完整三步）。只补差，已就绪的仓库不重 build，避免对 Java 多模块无谓的全量重建。配置里删除的仓库不自动清理（可能别的项目用），只列出提示用户确认。

### `/crg-doctor` —— 一键诊断

逐项检查 daemon 运行 / 配置就绪 / 子仓库已注册 / 图谱非空 / watcher alive 五项，输出 ✅/❌ 表 + 修复建议。图谱异常时跑这个定位问题。

> 三个命令都是只读 + 按提示执行，不会动其他项目的已注册仓库。

## 配置

在项目根建 `.claude/code-review-graph.yaml`（不进 git）：

### 多仓库模式（工作区含多个 sibling 仓库）

```yaml
enabled: true
mode: multi
workspace_root: /Users/zhaojunkai/Code/nexusops
repos:
  - nexusops-base
  - nexusops-devops-common
  - nexusops-devops-gateway
  - nexusops-devops-platform
  - nexusops-devops-test
  - nexusops-devops-react
  - nexusops-devops-pytest
  - nexusops-pytest
```

编辑文件按路径前缀匹配 `workspace_root/repos[i]`，命中则对该子仓库跑 `code-review-graph update --skip-flows`。

### 单仓库模式

```yaml
enabled: true
mode: single
repo_root: /path/to/your/repo
```

编辑文件在 `repo_root` 下时，直接对该仓库 update。

## 字段说明

| 字段 | 适用模式 | 说明 |
| --- | --- | --- |
| `enabled` | 两者 | `true` 启用，缺省/`false` 静默退出 |
| `mode` | — | `single` 或 `multi` |
| `workspace_root` | multi | repos 子目录的父路径 |
| `repos` | multi | 子目录名列表（YAML 多行列表） |
| `repo_root` | single | 唯一仓库根路径 |

> 配置用纯 YAML（非 frontmatter），Python `pyyaml` 解析。比 bash sed/awk 解析 YAML 稳，避免多行列表缩进坑。配置文件不进 git（项目 `.gitignore` 排除 `.claude/code-review-graph.yaml`）。

## 前置依赖

- 已安装 `code-review-graph`（在 PATH，`which code-review-graph` 可查）。
- 多仓库模式：各子仓库已 `code-review-graph register` + `build` + `daemon add`（见项目 memory `crg-multi-repo-setup`）。
- 单仓库模式：`repo_root` 已 register + build。

## 安装

见仓库根 [README.md](../../README.md)，启用 `crg-auto-update@nexusops-plugins`。

## 设计要点

- **配置与代码分离**：仓库列表在 `.claude/code-review-graph.yaml`（项目根、纯 YAML、不进 git），脚本只读配置不存配置。
- **失败静默**：配置缺失/disabled/命令失败都不报错、不阻塞 Claude（hook 失败不应影响编辑操作）。
- **daemon 自启通用**：SessionStart hook 不依赖仓库配置（daemon watch config 持久在 `~/.code-review-graph/`），只负责拉起 daemon。
- **路由复用**：多仓库前缀匹配逻辑源自 nexusops 工作区已验证的脚本。
- **Bash 不触发**：PostToolUse 只挂 Edit|Write（Bash 无 file_path 无法路由，靠 daemon 2s 轮询兜底）。
