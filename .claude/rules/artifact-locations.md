# 产出物落点规范（报告 / 日志 / 交接 / 工作空间）

> 插件运行产生的文件按用途收口，防止每个插件各建一个目录。**报告全部进 `.claude/reports/<插件>/`，项目级日志全部进 `.claude/logs/`，跨会话交接文件全部进 `.claude/handoff/`**；工作空间与工具原生目录保持原位。裁定背景与备选见 [`docs/decisions/adr-20261118-artifact-output-locations.md`](../../docs/decisions/adr-20261118-artifact-output-locations.md)。

## 一、报告根 `.claude/reports/`

- 一切**给人看的结论性产物**（安全审计/渗透报告、成熟度评估、eval 跑批归档、评审结论落盘）→ `.claude/reports/<插件>/<产物>/`。
  - security：`security/pentest-<YYYYMMDD>-<slug>/`、`security/audit-<YYYYMMDD>/`
  - ainmm：`ainmm/assess/ainmm-report.md`、`ainmm/assess/evolve-plan-<a>-to-<b>.md`、`ainmm/eval/<插件名>/<时间戳>.json`
- **整根 gitignore**：第一个写报告的插件落 `.claude/reports/.gitignore`（`*` + `!.gitignore`）；消费项目根 `.gitignore` 同步排除 `.claude/reports/`。
- 报告默认**不入库**；团队要共享时手动拷进 `docs/`，不靠 reports 目录入库。
- 子目录名 = 插件名（kebab-case），插件内再按产物类型/日期分。

## 二、项目日志 `.claude/logs/`

- 项目级运行日志/观测流水 → `.claude/logs/<来源>/`（现有 `hook/`：`sessions/<YYYYMMDDHHMMSS>/<生产者>.jsonl` 会话聚合流水、`guardian-last-session-summary.json` / `guardian-lease-state.json` / `guardian-file-changes.jsonl` / `guardian-hook-errors.jsonl`；会话产物全收 `sessions/<时间戳>/` 一个目录，目录名 = 会话首写时间到秒）。
- hook 状态文件命名 `<插件>-<hook 或域>-<语义后缀>`（`-summary` / `-state`；流水用 `.jsonl`）；键用常用英文名词（`description` / `time` / `issues` / `updated_at`），禁动词键与生造缩写；**提醒类 hook 不落控制状态文件**——提醒跟问题状态走（每会话直注、修好即静默），确需持久状态才落文件。
- 新增写日志的 hook 一律走 CLI（`nexusops-host` 的 lint / commit / signal 内置日志写入，`GUARDIAN_LOG_DIR` 可重定向日志根）；插件侧禁携带 hook-log 库副本（`repo-hook-log-guardian-only` 机检，库仅 guardian 持有，用于状态锁 / 原子写）。
- 日志整根 gitignore（`.claude/logs/`）。

## 三、交接文件 `.claude/handoff/`

- 跨会话交接文件（`handoff-<slug>.md`）统一落项目 `.claude/handoff/`——交接是会话过程状态，自包含（frontmatter 反向引用归属），不随任务工作空间散落；guardian 预算豁免整目录。
- 整根 gitignore；模板、校验/拉起脚本、水位硬门与观测看板都在 guardian 插件，其他插件只作消费方引用。

## 四、不纳入统一的目录

- **交付工作空间（敏捷交付链）**：消费项目内 `.claude/delivery/<交付 id>/`（agile-dev 入口创建，tracked；`.claude/delivery/**/attachments/` gitignore）——交付过程状态不是报告，不落项目根；状态文件在卡根，设计草稿在 `design/`，证据在 `attachments/`。
- **旧任务工作空间（敏捷交付链只读兼容）**：`.claude/specs/<specId>/` 在敏捷交付链中只读旧任务，不新建、不写入；其他插件的流程产物落调用方指定位置，不写死 specs 或 delivery。`refactor` / `autotest-loop` 仍是各自流程目录。
  - 交付卡单向引用 `docs/`，`docs/` 不反向引用交付卡（agile-dev PostToolUse hook 机检）；规约见 [`plugins/agile-dev/skills/agile-delivery-flow/references/delivery-workspace.md`](../../plugins/agile-dev/skills/agile-delivery-flow/references/delivery-workspace.md)。
- **工具原生载体**：`.code-review-graph/`、`.metrics/`、`.playwright-cli/`、`.impeccable/`，以及机器级 `~/.nexusops/logs`、`~/.code-review-graph/logs`、`~/.autotest-loop/`——各工具自管，插件不代改路径。
- **观测台账**：全局 `~/.nexusops/observation/`——ainmm 观测采集与明细库（按 cwd 区分项目，`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖），不进任何 git；观测报告落 `.claude/reports/ainmm/observation/`（报告根，见一节）。

## 五、新插件接线

- 写报告：路径用 `.claude/reports/<插件>/…`，command / skill / README 写同一条；**禁**新造 `.claude/<插件>/` 报告目录。
- 写项目日志：路径用 `.claude/logs/<来源>/`，经 CLI 写入（`nexusops-host` 内置日志；插件侧不带库副本）。
- 写交接文件：路径用 `.claude/handoff/`，模板见 `guardian:handoff-template`。
- 写敏捷交付过程产物：路径用 `.claude/delivery/<交付 id>/`（状态文件卡根、设计草稿 `design/`、证据 `attachments/`）；`.claude/specs/` 只读旧兼容，不在其中新建。通用 methodology skill 的落点写「调用方指定」，不写死。
- 工具原生数据：保持工具默认路径，不搬进 `.claude/`。

## Checklist（新增/改动产出物时）

- [ ] 报告路径 `.claude/reports/<插件>/…`，无自造报告根。
- [ ] 首次写报告时落 `.claude/reports/.gitignore`（`*` + `!.gitignore`）。
- [ ] 项目日志 `.claude/logs/<来源>/`，经 CLI 写入（插件侧无 hook-log 副本）。
- [ ] 交接文件落 `.claude/handoff/`，不自造交接目录。
- [ ] 敏捷交付链过程产物落 `.claude/delivery/<id>/`（状态文件卡根、设计草稿 `design/`、证据 `attachments/`），不在 `.claude/specs/` 新建。
- [ ] 通用 methodology skill 落点写「调用方指定」或不写，不硬编码 specs / delivery。
- [ ] 工具原生目录保持原路径；确需例外时在 ADR 记理由。