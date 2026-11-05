---
name: update
description: 配置变更后同步 CRG —— 比对当前配置与已接入状态,只补新增/未就绪仓库,已就绪的跳过
argument-hint: (无需参数,自动读 .claude/code-review-graph.yaml 比对现状)
allowed-tools: Bash(code-review-graph *) Bash(bash *) Bash(test *)
disable-model-invocation: true
---

# CRG 配置变更同步

你正在帮用户在改完 `.claude/code-review-graph.yaml` 后同步 code-review-graph 状态。本 skill**幂等**,只补差,已就绪的仓库不重做(不像 `/code-review-graph:setup` 全量建图)。

## 何时用这个 vs /code-review-graph:setup

- `/code-review-graph:setup` —— **首次**接入,假设全部仓库都没建图,全量 build。
- `/code-review-graph:update` —— **配置变更**后(加/删/改 repos 列表、改路径、改 mode),比对现状只补差,已就绪的跳过。

## 前置事实(同 /code-review-graph:setup)

1. CLI 二进制 `code-review-graph` 在 PATH。
2. CLI `repos` 列注册表;`build`/`update`/`status` 用 `--repo <path>`。
3. **本插件用 git post-commit hook 触发图谱更新,不用 daemon**。
4. `register` 纯增量加法,不动其他项目。
5. 配置文件是纯 YAML,声明性——改完即生效,无需"重载"动作,但**新仓库要建图才进图谱**。

## 执行流程

### ① 读配置 + 比对现状

读 `.claude/code-review-graph.yaml`,解析 mode / workspace_root / repos(或 single 的 repo_root)。

并行查现状:

```bash
code-review-graph repos                # 已注册仓库列表
```

对配置里每个子仓库,逐个查图谱是否非空、git hook 是否已装:

```bash
code-review-graph status --repo <path>
test -x <repo>/.git/hooks/post-commit && echo "hook OK" || echo "hook MISSING"
```

### ② 三态分类

把配置里的每个仓库归到三态之一:

- **态 A:已就绪** —— 已注册 + 图谱非空(文件数>0)+ git hook 已装。**跳过,什么都不做**。
- **态 B:部分就绪** —— 已注册但图谱空,或 git hook 缺失。**只补缺的步骤**(build 或装 hook)。
- **态 C:全新** —— 没注册。**做完整三步**(register + build + 装 hook)。

### ③ 按态执行

**态 A(已就绪)**:跳过,小结里标"✅ 已就绪,跳过"。

**态 B(部分就绪)**:

- 图谱空 → `code-review-graph build --repo <path>`(首次建图,增量 update 建不了空图)。
- git hook 缺失 → 跑安装器补齐(见 ④)。

**态 C(全新)**:

```bash
code-review-graph register <path>
code-review-graph build --repo <path>
```

态 C 仓库还需装 git hook(见 ④)。

### ④ 装 git hook(若有新仓库或 hook 缺失)

只要有态 C 新增,或任何态 B 的 hook 缺失,跑安装器一次性补齐:

```bash
bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/install-git-hooks.sh --yes
```

安装器幂等,对已装的覆盖为最新版,只碰配置内仓库。`--yes` 跳过交互确认(供 /code-review-graph:update 非交互调用;手动跑去掉 `--yes` 会列清单等确认)。全 A 且 hook 全装 → 跳过(避免无谓操作)。

### ⑤ 处理已删除仓库(配置里没了但还注册)

比对 `repos` 列表与配置:若有仓库在注册表里,但**不在当前配置 repos 列表**:

- **不自动删**——这个仓库可能被别的项目配置用着(多项目共用注册表)。
- 在小结里**列出**这些"配置已移除但仍在注册表"的仓库,提示用户:确认无其他项目用,再手动 `code-review-graph unregister <path>`。

### ⑥ 验证 + 交付小结

验证只对**本次实际操作过的仓库**(态 B + C)验证,态 A 不重验。

小结表:每个仓库一行,标态(A/B/C)+ 本次做了什么 + 当前图谱节点数 + git hook 状态。末尾:

- 若有删除候选,列出让用户确认。
- 若全 A,明确说"配置与现状一致,无需操作"。

## 关键:幂等

- 态 A 仓库**绝对不重 build**——`build` 是全量,Java 多模块 1-3 分钟,幂等的关键就是不碰已就绪的。
- 态 B 只补缺的步骤,不重复已做的。
- 装安装器幂等,只在有新增/hook 缺失时跑,全装不跑。

## 失败处理

- `register` 报已存在 → 该仓库其实是态 B/C 的边界,继续 build。
- `build` 报错 → Java 项目查 base 是否 `mvn install` 到 .m2;或路径无源码。
- 安装器报"非 git 仓库" → 该子目录不是独立 git repo,跳过(不装 hook)。
- 全 A 但用户说图谱不准 → 那是图谱过期不是配置变更,建议 `code-review-graph update --repo <path>` 增量刷新,或 `build --repo <path>` 全量重建,不在本 skill 范围。

## 不要做

- 不要对态 A 仓库做任何操作(幂等核心)。
- 不要自动 unregister 配置里删除的仓库(可能别的项目用,只提示)。
- 不要改 `~/.code-review-graph/` 全局配置文件。
- 不要 kill MCP serve(MCP 工具传 `repo_root=<子仓库绝对路径>` 即可路由,无需重启;详见插件 README §FAQ Q1——MCP 返回 0 节点多半是没传 `repo_root`,不是 serve 进程问题)。