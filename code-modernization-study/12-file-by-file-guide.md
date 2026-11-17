# 12 · 逐文件阅读指南

> 官方插件文件很多，但真正决定设计的是少数。这一篇给阅读顺序和每个文件的作用。

---

## 第一遍：理解产品（约 1–2 小时）

按顺序读：

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [README.md](../docs/references/claude-plugins-official/plugins/code-modernization/README.md) | 产品目标、六个人工点、证明体系、三种路线、安全、遥测 |
| 2 | [.claude-plugin/plugin.json](../docs/references/claude-plugins-official/plugins/code-modernization/.claude-plugin/plugin.json) | 插件清单、userConfig 选项 |
| 3 | [commands/modernize.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize.md) | 前门怎么问、怎么写 INTENT |
| 4 | [commands/modernize-verify.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-verify.md) | 证明流程的用户视角 |
| 5 | [hooks/README.md](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/README.md) | 面板/地图/X-ray/复核台/签署的用户视角 |

读完这一遍，你应该能回答：

- 它解决什么问题？
- 三种路线有什么区别？
- 六个人工点是什么？
- PROVEN / PARTLY / NOT 分别意味着什么？

---

## 第二遍：理解流程（约 2–3 小时）

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [commands/modernize-preflight.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-preflight.md) | 9 类检查、范围边界、源码保护 |
| 2 | [commands/modernize-assess.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-assess.md) | 单系统/组合评估、COCOMO 只作索引 |
| 3 | [commands/modernize-map.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-map.md) | topology schema、死代码判定、大项目分块 |
| 4 | [commands/modernize-extract-rules.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-extract-rules.md) | 分片、裁判、P0 双审、规则卡格式 |
| 5 | [commands/modernize-brief.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-brief.md) | 阶段格式、判据、审批块 |
| 6 | [commands/modernize-transform.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-transform.md) | 五步、canary、并排 diff |
| 7 | [commands/modernize-uplift.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-uplift.md) | delta、baseline、playbook、fan-out |
| 8 | [commands/modernize-reimagine.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-reimagine.md) | 两检查点、spec、architecture、scaffold |
| 9 | [commands/modernize-harden.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-harden.md) | 五类 finder、反驳、双补丁 |
| 10 | [commands/modernize-status.md](../docs/references/claude-plugins-official/plugins/code-modernization/commands/modernize-status.md) | 陈旧检测、凭据卫生、下一步 |

---

## 第三遍：理解判决（约 3–4 小时，最重要）

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [scripts/compare.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/compare.py) | 掩码、容差、自检、批准差异、退出码 |
| 2 | [scripts/proof_pack.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/proof_pack.py) | 九项检查、证据层级、判决代数、tooling、notProven |
| 3 | [scripts/baseline_diff.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/baseline_diff.py) | 基线形态、测量 vs 手打、XML 安全、差异分类 |
| 4 | [scripts/trace_rules.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/trace_rules.py) | 规则状态、跳过窗口、运行证据、module_view 回退 |
| 5 | [scripts/uplift_checks.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/uplift_checks.py) | 测试文件变化、静默 delta 覆盖 |

读完这一遍，你应该能：

- 手算一个模块的判决；
- 指出某份证据为什么只能到 PARTLY；
- 设计一个「比较器自检」。

---

## 第四遍：理解并行（约 2–3 小时）

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [workflows/extract-rules.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/extract-rules.js) | 两种模式、清洗、fence、schema、容量、批次屏障、P0 双审、去重、返回 |
| 2 | [workflows/harden-scan.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/harden-scan.js) | 五类 finder、反驳、双确认、覆盖缺口、重跑 |
| 3 | [workflows/uplift-deltas.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/uplift-deltas.js) | 四类 delta、裁判、uplift/rewrite 信号 |
| 4 | [workflows/uplift-migrate.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/uplift-migrate.js) | 路径校验、依赖图、批次、熔断、阻塞 |
| 5 | [workflows/portfolio-assess.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/portfolio-assess.js) | 统一公式、排序 |
| 6 | [workflows/reimagine-scaffold.js](../docs/references/claude-plugins-official/plugins/code-modernization/workflows/reimagine-scaffold.js) | 服务名、fence、返回 |

---

## 第五遍：理解面板（约 3–4 小时，可选）

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [hooks/hooks.json](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/hooks.json) | 事件装配 |
| 2 | [hooks/register.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/register.ts) | 宿主绑定、事件图、刷新、开面板、X-ray、测试观察 |
| 3 | [hooks/state.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/state.ts) | 状态结构 |
| 4 | [hooks/reader/progress.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/reader/progress.ts) | Snapshot 组装、阶段、attention、next |
| 5 | [hooks/reader/rules.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/reader/rules.ts) | 三种规则布局 |
| 6 | [hooks/reader/brief.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/reader/brief.ts) | 阶段/模块/pilot/审批块 |
| 7 | [hooks/reader/verification.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/reader/verification.ts) | 精确判决词、90 秒 slack |
| 8 | [hooks/map/treemap.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/map/treemap.ts) | squarified、snap |
| 9 | [hooks/map/estate.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/map/estate.ts) | 瓦片、颜色、闪烁、标签 |
| 10 | [hooks/fleet/fleet.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/fleet/fleet.ts) | 失败签名、阈值 |
| 11 | [hooks/xray/xray.ts](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/xray/xray.ts) | 注入口径、安全 |
| 12 | [hooks/views/pane.tsx](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/views/pane.tsx) | 布局规划、舍弃顺序 |
| 13 | [hooks/views/deck.tsx](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/views/deck.tsx) | 卡片换行、快捷键 |

---

## 第六遍：理解安全与测试（约 2 小时）

| 顺序 | 文件 | 看什么 |
|---|---|---|
| 1 | [agents/*.md](../docs/references/claude-plugins-official/plugins/code-modernization/agents/) | 不可信纪律、凭据纪律、写域 |
| 2 | [scripts/build_report.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/build_report.py) | Source 安全读取、CSP、数据岛 |
| 3 | [assets/topology-viewer.html](../docs/references/claude-plugins-official/plugins/code-modernization/assets/topology-viewer.html) | CSP、数据注入转义 |
| 4 | [tests/hostile.test.ts](../docs/references/claude-plugins-official/plugins/code-modernization/tests/hostile.test.ts) | 10 万字符攻击形状 |
| 5 | [scripts/tests/](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/tests/) | 判决脚本单测 |

---

## 文件作用速查

### Commands

| 文件 | 一句话 |
|---|---|
| `modernize.md` | 前门：问意图、写 INTENT、给第一步 |
| `modernize-preflight.md` | 环境/范围/构建/人类答案 |
| `modernize-assess.md` | 盘点、复杂度、债、安全、推荐模式 |
| `modernize-map.md` | 依赖/数据/入口/业务流地图 |
| `modernize-extract-rules.md` | 规则抽取入口 |
| `modernize-review.md` | 人工复核规则 |
| `modernize-brief.md` | 分阶段计划 + 审批 |
| `modernize-transform.md` | 跨栈重写一个模块 |
| `modernize-uplift.md` | 同栈升级 |
| `modernize-reimagine.md` | 新架构重建 |
| `modernize-verify.md` | 独立证明 |
| `modernize-harden.md` | 安全扫描与补丁 |
| `modernize-status.md` | 进度与陈旧检测 |

### Agents

| 文件 | 一句话 |
|---|---|
| `legacy-analyst.md` | 理解任何语言的老系统 |
| `business-rules-extractor.md` | 抽业务规则 |
| `architecture-critic.md` | 对抗式审架构/代码 |
| `security-auditor.md` | 安全扫描 |
| `test-engineer.md` | 刻画测试 |
| `version-delta-analyst.md` | 版本破坏性变更 |
| `uplift-migrator.md` | 迁移一个单元 |
| `scaffolder.md` | scaffold 一个服务 |

### Workflows

| 文件 | 一句话 |
|---|---|
| `extract-rules.js` | 分片 + 裁判 + P0 双审 + 去重 |
| `harden-scan.js` | 五类 finder + 反驳 + 双确认 |
| `uplift-deltas.js` | 四类 delta + 裁判 |
| `uplift-migrate.js` | 依赖批次 + 熔断 |
| `portfolio-assess.js` | 多系统评估 |
| `reimagine-scaffold.js` | 多服务 scaffold |

### Scripts

| 文件 | 一句话 |
|---|---|
| `compare.py` | 字节级比对 + 自检 |
| `proof_pack.py` | 九项检查 → 判决 |
| `baseline_diff.py` | uplift 基线对比 |
| `trace_rules.py` | 规则到测试 |
| `uplift_checks.py` | 测试文件变化 + delta 覆盖 |
| `make_shards.py` | 规则抽取分片 |
| `render_rules.py` | 规则 Markdown 渲染 |
| `build_report.py` | 单页 HTML 报告 |
| `telemetry.py` | 使用计数 |
| `telemetry.sh` | 遥测启动器 |

### Hooks

| 文件 | 一句话 |
|---|---|
| `hooks.json` | 事件装配 |
| `register.ts` | 宿主绑定与事件处理 |
| `state.ts` | 状态结构 |
| `host.ts` | 宿主接口 |
| `paths.ts` | 路径工具 |
| `text.ts` | 文本清洗 |
| `tests-run.ts` | 测试输出解析 |
| `reader/*` | 各种产物解析 |
| `map/*` | treemap/raster/estate |
| `fleet/*` | 机群与失败签名 |
| `xray/*` | 读取上下文注入 |
| `review/*` | 复核队列与台账 |
| `views/*` | 面板/复核台/签署渲染 |

---

## 阅读技巧

1. **先看 docstring**：每个 Python 脚本头部都有完整输入/输出/规则说明；
2. **先看 schema**：workflow 的 `*_SCHEMA` 是数据结构；
3. **先看不变量**：agent 的「边界」「必须遵守」段；
4. **先看失败处理**：搜索 `null` / `failed` / `unverified` / `gap`；
5. **先看安全**：搜索 `islink` / `commonpath` / `plain` / `fence` / `mask`。

---

## 最后

如果你只读一个文件，读 [scripts/proof_pack.py](../docs/references/claude-plugins-official/plugins/code-modernization/scripts/proof_pack.py) 的 docstring（前 50 行）。它把整个证明体系浓缩在一页里。