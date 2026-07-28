# code-review-graph

code-review-graph 图谱自动更新：提交代码后由 git post-commit hook 触发，对该仓库做增量更新。语义干净——提交哪个仓库就更新哪个仓库的图谱，不依赖 daemon 轮询、不依赖编辑器 PostToolUse hook。

## 工作原理

```
git commit <某子仓库> → post-commit hook
  → code-review-graph update --skip-flows（cwd=仓库根，自动检测当前仓库）
  → 该仓库图谱增量更新（签名+FTS，~0.2s）

未提交的改动不进图谱——查图谱前若想反映未提交改动，手动跑：
  code-review-graph update --repo <仓库路径>
```

**为什么不用 daemon / PostToolUse hook**：daemon 轮询会漏检源码改动、误报 git 操作引起的 mtime 变化（日志刷 `Removed:` 但文件没删）；编辑器 PostToolUse hook 依赖宿主注入链路，不可控。git post-commit 时点明确、实现简单、与编辑器解耦。

## Slash Commands

插件提供三个 slash command，在 Claude Code 对话里输入即可：

### `/code-review-graph:setup` —— 首次接入一键建图

读项目 `.claude/code-review-graph.yaml`，对每个子仓库执行 `register` + `build`，再装 git post-commit hook（调 `install-git-hooks.sh`），验证图谱非空与 hook 已装。新项目第一次用 CRG 跑这个，避免漏步导致图谱空覆盖。假设全部仓库都没建图，全量 build。

### `/code-review-graph:update` —— 配置变更后同步（幂等）

改完 `.claude/code-review-graph.yaml`（加/删/改 repos 列表、改路径、改 mode）后跑这个。比对当前配置与已接入状态，把每个仓库归到三态：已就绪（跳过）/ 部分就绪（只补缺的步骤）/ 全新（完整三步）。只补差，已就绪的仓库不重 build，避免对 Java 多模块无谓的全量重建。配置里删除的仓库不自动清理（可能别的项目用），只列出提示用户确认。

### `/code-review-graph:doctor` —— 一键诊断

逐项检查 配置就绪 / 子仓库已注册 / 图谱非空 / git hook 已装 四项，输出 ✅/❌ 表 + 修复建议。图谱异常时跑这个定位问题。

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

git hook 装到各子仓库的 `.git/hooks/post-commit`（跑 `install-git-hooks.sh`），提交哪个仓库就对该仓库 `code-review-graph update --skip-flows`（cwd 自动检测，不需 `--repo`）。

### 单仓库模式

```yaml
enabled: true
mode: single
repo_root: /path/to/your/repo
```

git hook 装到 `repo_root/.git/hooks/post-commit`，提交即更新该仓库图谱。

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
- 多仓库模式：各子仓库已 `code-review-graph register` + `build`。本插件用 git hook 触发更新，不依赖 daemon。
- 单仓库模式：`repo_root` 已 register + build。

## 安装

1. 启用插件：见仓库根 [README.md](../../README.md)，启用 `code-review-graph@nexusops-plugins`。
2. 装 git hook 到各子仓库（在项目根跑）：

```bash
bash <plugin路径>/hooks/scripts/install-git-hooks.sh
```

安装器读 `.claude/code-review-graph.yaml`，列出将装的仓库清单等 y/n 确认后，把 `crg-git-post-commit.sh` 拷到每个配置仓库的 `.git/hooks/post-commit` 并赋可执行权限。幂等——重复跑覆盖为最新版本，只碰配置内仓库，不动其他项目。`/code-review-graph:setup` 与 `/code-review-graph:update` 调用时传 `--yes` 跳过确认（非交互场景）。

## 设计要点

- **git hook 触发，不用 daemon**：提交即更新本仓库图谱，时点明确；不依赖 daemon 轮询（漏检/误报），也不依赖 PostToolUse hook（宿主注入不可控）。
- **配置与代码分离**：仓库列表在 `.claude/code-review-graph.yaml`（项目根、纯 YAML、不进 git），安装器只读配置不存配置。
- **失败静默**：CLI 不在 PATH / update 报错都不阻塞 git commit（hook 失败不应影响提交）。
- **自动检测仓库**：git hook 执行时 cwd = 仓库根，`update --skip-flows` 不带 `--repo` 自动认到当前仓库，脚本无需感知仓库身份。
- **未提交改动不进图谱**：git hook 只在 commit 触发。查图谱前想反映未提交改动，手动 `code-review-graph update --repo <path>`。
