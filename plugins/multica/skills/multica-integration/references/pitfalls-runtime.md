# 运行时踩坑

本文件收集平台运行、状态、工作区与验证相关的踩坑。每条按「现象 → 根因 → 做法」写。

> 这里只保留设计与流程影响；worktree、baseline 提交、daemon 回收、runtime 在线等运行时命令与契约，查 `multica:multica-platform` 的 runtimes-environments。

## 1. 全量体检阻塞无关 run

### 现象

验证 run 启动时做全量配置体检，发现另一个 agent 的并发数漂移，于是评论负责人并把 issue 置为 blocked，本次验证没有开始。

### 根因

前置检查把「所有 agent 都必须合规」当成硬门；一个与本次 run 无关的漂移就能阻塞任意工作。

### 做法

- run 前置检查只把「本次 run 所用 agent」的漂移判失败，其他 agent 只给警告。
- 全量检出保留给人工巡检与发版前检查。
- 当前 agent 标识为空时，明确按本地场景处理，不要用全量门。

## 2. UI 改过 agent，仓库没同步

### 现象

某个 agent 的并发数是 20，其余是 4；仓库配置一直是 4。平台按 20 跑，仓库以为 4。

### 根因

平台 agent 是持久对象；在 UI 新建、改名、改配置，或创建时绕过声明式同步，就会与仓库漂移。

### 做法

- 仓库保存 agent 的 instructions、描述、并发、runtime 绑定与权限。
- 任何 agent 文件或平台 UI 变更后，立即跑声明式同步，再跑体检比对。
- 体检项覆盖 instructions、描述、并发、权限模式、runtime 绑定。
- 不要在 UI 与仓库各改一份。

## 3. 只改状态，run 没有启动

### 现象

把 issue 移到「执行中」，等 agent 接手，结果没有人动。

### 根因

该状态没有 handler，或项目 workflow 的交接没有配置；改状态本身不负责启动 run。

### 做法

- 需要 agent 接手时，进入带 handler 的状态，或用显式交接命令。
- 人工/终态状态用普通状态命令。
- 需要续跑时，在同父级下建兄弟 issue（同阶段、同业务键、`part+1`），不要建成当前 issue 的子事项，也不要新开无关 issue。
- 设计时把「谁接手」写进 workflow，不要靠评论点名。

## 4. 平台 baseline 提交带上未提交文件

### 现象

run worktree 启动时出现 `?? .claude/skills/...`、`?? .multica/`、`?? CLAUDE.md`；随后一条自动提交把这些文件带进提交链，单元提交也包含它们。

### 根因

启动 run 前主工作树有未提交的 harness 变更，平台基线提交把本地未提交内容带进 worktree。

### 做法

- 启动平台 run 前提交 harness 变更，主工作树不留未跟踪文件。
- 平台 baseline 提交不算单元交付。
- 审查者用 `git show --name-only` 做越界检查，发现 harness 文件按 baseline 排除并在报告里注明。
- 长期需要的项目技能必须进 git，不要依赖 daemon 搬运本地文件。

## 5. in_place 下并行，工作树互相污染

### 现象

多个单元同时执行，提交互相覆盖；审查时工作树不干净，验证结果不可复现。

### 根因

`in_place` 模式共享同一工作树，一次只能跑一个任务；设计却假设可以并行。

### 做法

- 并行必须用 `worktree` 模式，每个任务独立 worktree。
- 同阶段只放文件集不相交、互不依赖的单元。
- run 内用 `git rev-parse --git-dir` 与 `--git-common-dir` 确认是 linked worktree；不满足就 blocked。
- 审查与验证在干净快照上跑；`in_place` 下必须等前一个单元完成。

## 6. chat workdir 不加载项目 hook

### 现象

在 chat 里跑，项目 hook 没有生效；水位、门禁、日志都没有。

### 根因

chat 的 workdir 不一定有项目 `.claude/settings.json`；issue run 的 worktree 才会加载仓库设置。

### 做法

- 依赖项目 hook 的流程只用 issue run。
- chat 模式按提示手动管理上下文与交接。
- 判断 hook 是否生效，先看当前 workdir 有没有项目设置。

## 7. 第一次真实 run 才发现状态被覆盖

### 现象

workflow 刻意不配 `next_status_key` / `back_status_key`，想由编排器显式迁移；没有真实 run 前无法确认平台不会在 run 结束后自动覆盖状态。

### 根因

只靠 dry-run、Fake 客户端或单元测试验证命令拼装，没有验证平台真实行为。

### 做法

- 建第一个交付项目与第一个真实 issue，走一次完整 run。
- 观察 run 结束后 issue 是否停在编排器显式设置的状态；blocked 是否保持。
- 同时核对 project workflow 绑定、`uses_default=false`、resource 与执行模式。
- 若平台仍自动覆盖，改为「每个状态只保留一个确定后继」的拆分，或把动态步骤改为人工/无 handler。

## 8. 项目 workflow 绑定未验证

### 现象

项目创建后仍落在 Default 或 `in_place`，直到第一次 run 才暴露。

### 根因

`project workflow set` 或 resource 写入只是 dry-run 验证过，没有对真实项目执行。

### 做法

- 建项目后立即 `project workflow get` 与 `project resource list`。
- 确认 `uses_default=false`、workflow 名称正确、`local_directory` 的 `execution_mode` 正确。
- 字段不符时先切回 Default 或修正 resource，再重绑。
- 把这三条检查写进开跑前清单。

## 9. 平台自动行为与自定义状态冲突

### 现象

自定义状态下的 run 失败后 issue 永久卡住；内置 `in_progress` 却会自动回退 `todo`。

### 根因

自定义状态只继承生命周期分类，不继承失败恢复等内置行为。

### 做法

- 需要内置行为时用内置 key。
- 自定义状态必须配 reconciler：扫描长时间未更新且无活跃 run 的 issue，置 blocked 并评论。
- blocked 超时通知项目 lead。
- 人工改状态前先取消运行中的 run。

## 10. 临时分支与 worktree 越积越多

### 现象

主仓累积几十个 `agent/*`、`unit/*` 分支和多个 worktree；已完成 worktree 占数百 MB。

### 根因

daemon GC 只回收 artifact 与整 run 目录，不删除仓库里的临时分支；已注册的 worktree 也不会被当普通目录回收。

### 做法

- 单元验证完成后，先确认提交已进入集成分支或归档 tag，再删该单元的分支。
- 模块收尾只保留主工作树；删除其余已完成 worktree 并 prune。
- 删除任何 ref 前把 tip 归档为 tag。
- 当前 run 自己的 worktree 不能自删，留给主会话或 GC。
- 清理结果写进验证报告与收尾评论；未收口不进 review。
