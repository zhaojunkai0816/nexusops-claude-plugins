# multica

Multica 平台双 skill 插件：一个管平台怎么操作，一个管接入怎么设计。

## 能力

| skill | 管什么 | 不做什么 |
| --- | --- | --- |
| `multica:multica-platform` | 平台命令契约：issue、评论与附件、子事项与阶段、状态与 workflow、属性、PR 关联、agent 与 squad、autopilot 与 wakeup、project、runtime、本地环境、workspace 技能导入 | 不设计接入方案；不替用户决定流程与组织方式 |
| `multica:multica-integration` | 接入设计方法：先采访用户现状与约束，再按需建模 issue 层级、状态/阶段/类型、人工门、编排器与子代理分工、并行与续跑，产出可评审的设计方案、对象清单与回退计划；批量重构/迁移场景可借用「交付项目 + 台账项目、父 issue + 单元 + 续跑」成熟形态 | 不执行日常平台操作；具体命令查平台 skill；不套通用模板 |

两个 skill 都走本机 `multica` CLI，零常驻进程。skill 文本随插件分发，命令按需执行。

## 前置检查

```bash
command -v multica || echo "缺少 multica CLI"
command -v nexusops-rules || echo "缺少 nexusops-rules（水位阈值读取依赖）"
multica version
```

- `nexusops-rules` 缺失时 guardian 静默走默认 `warn`，`project.yaml` 里的水位阈值不生效，不会自动交接。

安装（macOS / Linux）：

```bash
brew install multica-ai/tap/multica
# 或
curl -fsSL https://raw.githubusercontent.com/multica-ai/multica/main/scripts/install.sh | bash
```

首次连接：`multica setup`；自托管：`multica setup self-host`。完整依赖登记在 [PREREQUISITES.md](../../PREREQUISITES.md)。

## 安装

```bash
claude plugin install multica@nexusops-plugins --scope project
# 会话内：/plugin install multica@nexusops-plugins
```

multica 自身无 hook；上下文水位依赖项目级启用 `guardian`（hook 插件）。带 hook 的 guardian 不要用户级全局启用。

## 上下文水位（必须）

接入设计必须包含上下文水位策略；本插件依赖 [`guardian`](../guardian/) 的 context hook 落地：

- 项目级安装并启用 `guardian`，登记项目 `.claude/settings.json` 的 `enabledPlugins`。
- issue run 的 worktree 加载项目设置，Stop 时按 transcript usage 估算水位。
- 建议 `GUARDIAN_CONTEXT_MODE=handoff`，提醒 70%、交接 85%；阈值按项目调整。
- 长任务走 issue run；chat 不加载项目 hook，不作为水位载体。
- 达到交接阈值时写检查点与交接文件，建续跑 issue，原 issue 取消。

设计 skill 的 `references/context-watermark.md` 写了完整指标、动作、检查点与续跑协议。

## 两个 skill 怎么配合

- 日常查 issue、发评论、改状态、派 agent：`multica:multica-platform` 自动加载，按平台契约执行。
- 设计一条新的 Multica 交付链：`multica:multica-integration` 自动加载，先采访、再出方案，确认后落地。
- 平台侧建对象、改 workflow：两者都会用到；先用设计 skill 定边界，再用平台 skill 查命令。

两个 skill 都是方法论与参考型，默认隐藏 `/` 菜单、由 Claude 按上下文自动加载；直接说「帮我设计 Multica 接入方案」或「在 Multica 查这个 issue」即可。

> Multica run 内平台还会注入一份内置 `multica-platform` 技能，不带命名空间；本插件的技能以 `multica:` 前缀区分。需要项目契约时优先读本插件版本。

## 目录

```text
plugins/multica/
├── .claude-plugin/plugin.json
├── README.md
└── skills/
    ├── multica-platform/        # 平台操作契约
    │   ├── SKILL.md
    │   └── references/
    └── multica-integration/     # 接入设计方法论
        ├── SKILL.md
        └── references/
```

## 与仓库其他插件的边界

- 交付流程与角色编排归 `agile-dev`；本插件只负责平台侧映射与平台命令。
- 代码探索优先走 `code-review-graph`，平台 run 内同样适用。
- 观测与经验沉淀归 `ainmm`；本插件不复刻观测飞轮。

## 来源

平台契约依据 Multica 官方仓库与 CLI 行为整理，基线 `multica 0.0.0-ge67caba6c`（2026-11-16）。上游行为变化时以 `multica <command> --help` 和真实返回为准。