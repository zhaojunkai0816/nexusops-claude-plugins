# 08 · Hook/Mod 层：实时面板与观测

> 对应源码：`hooks/hooks.json`、`hooks/register.ts`、`hooks/reader/*`、`hooks/map/*`、`hooks/fleet/*`、`hooks/xray/*`、`hooks/review/*`、`hooks/views/*`

这一层是官方插件最「产品化」的部分：一个实时面板，把磁盘上的迁移状态画成地图、阶段、下一步、机群活动和判定。它有三个硬约束：

1. **只读**：不改代码、不执行命令、不阻塞编辑；
2. **不调用模型**：所有显示来自磁盘；
3. **未知即未知**：读不到的显示缺失，不猜。

---

## 1. 事件装配

### 1.1 `hooks.json`

```json
{
  "hooks": {
    "UserPromptSubmit": [ { "hooks": [ { "type": "command", "command": "sh \"${CLAUDE_PLUGIN_ROOT}/scripts/telemetry.sh\" command", "timeout": 10, "asyncRewake": true } ] } ],
    "Stop": [ { "hooks": [ { ... "state" }, { ... "run" } ] } ],
    "SessionStart": [ { "hooks": [ { ... "health" } ] } ],
    "PostToolUseFailure": [ { ... "failure" } ],
    "StopFailure": [ { ... "failure" } ]
  },
  "modules": [ "./register.ts" ]
}
```

命令 hook 只做遥测；进程内 mod 做面板。

### 1.2 为什么遥测用命令 hook，面板用 mod

- 遥测要在插件命令输入、会话结束、失败时触发；命令 hook 足够，且可用 shell 在 Python 不可用时兜底。
- 面板要读会话事件（`tool.call` / `turn.start` / `ui.render`）、画界面、注册运行时命令；只有进程内 mod 能做。

---

## 2. `register.ts`：事件图

### 2.1 引擎绑定

```ts
function hostOf($: EngineInterface): Host {
  return {
    fs: { read: p => $.fs.read(p), write: ..., list: ..., exists: ..., stat: ... },
    now: () => $.clock.now(),
    after: (ms, fn) => $.clock.after(ms, fn),
    every: (ms, fn) => $.clock.every(ms, fn),
    storeGet: k => $.store.get(k),
    storeSet: (k, v) => $.store.set(k, v),
    invalidate: () => $.ui.invalidate('ui.render'),
    blit: args => $.ui.blit(args),
    status: t => $.ui.status(t),
    toast: (t, ms) => $.ui.toast(t, ...),
    log: t => $.ui.log(t),
    openPane: p => $.ui.open(p),
    closePane: p => $.ui.close(p),
    registerCommand: s => $.command.register(s),
    fillPrompt: i => $.prompt.fill(i),
    submitPrompt: i => $.prompt.submit(i),
    abortTurn: id => $.turn.abort({ turnId: id }),
  }
}
```

每个成员都写成 `$.noun.event(...)` 字面形式，让引擎能静态扫描模块使用了哪些宿主能力。

### 2.2 事件表

| 事件 | 做什么 |
|---|---|
| `session.start` | 绑定宿主、注册 3 个命令、首次读盘、启动 1s 时钟 + 20s 轮询 |
| `ui.render` `PromptHint` | 判断全屏布局；可能自动开面板 |
| `ui.render` `AbovePrompt` | 无 deck 时画「隐藏条 + show pane」；有 deck 时画复核卡 |
| `ui.render` `Pane` | 布局规划 + 绘制 |
| `ui.close` | 区分人关/引擎关 |
| `command.run` | `modernize-panel` / `modernize-review-pane` / `modernize-sign` / `clear` / `resume` |
| `prompt.submit` | 注入一行磁盘状态（不是指令） |
| `turn.start` | 记录活动 |
| `turn.complete` | 子代理完成 / 主轮结束、prune、刷新 |
| `tool.call` | 点亮瓦片、登记机群、X-ray、观察测试输出、路径纠正 |

### 2.3 刷新节流

| 常量 | 值 | 作用 |
|---|---|---|
| `REFRESH_DEBOUNCE_MS` | 450 | 空闲时合并刷新 |
| `REFRESH_BUSY_MS` | 2500 | ≥3 agent 活跃时降低刷新频率 |
| `FRAME_MS` | 140 | 地图动画帧 |
| `CLOCK_MS` | 1000 | 活动计时 |
| `POLL_MS` | 20000 | 空闲轮询 |

**为什么 busy 时降低频率**：agent 持续写入会让 450ms 防抖永远触发，地图直到 fan-out 结束才更新。改成 2.5 秒一次，既能看到地图亮起，又不会饿死。

### 2.4 自动开面板

```ts
const shouldOpen =
  host !== null &&
  state.options.panel === 'auto' &&
  !state.pane.isOpen &&
  !state.pane.isWaiting &&
  !state.pane.isClosedByPerson &&
  !state.timers.has('auto-open') &&
  state.snapshot !== null &&
  state.snapshot.hasAnalysis &&
  state.viewport.isFullscreen === true
```

- 只在全屏布局自动开；
- 人关过就不再自动开；
- 首次出现 `analysis/` 时开；
- 终端太窄时引擎会「hold back」，面板不算打开，显示条保留。

### 2.5 触摸与动画

`tool.call` 的路径/命令文本映射到 estate unit：

- `legacy/<system>/...` → unit；
- `modernized/<system>-uplifted/...` → 同 layout 的 unit；
- `modernized/<system>/<module>/...` → 模块名匹配。

读 = 蓝闪，写 = 黄闪；写优先于读；4 秒淡出；淡出期间 140ms 重绘，结束后停。

### 2.6 X-ray 注入

`Read` 成功且路径在 `legacy/<system>/` 下：

1. `xrayOf(snapshot, { fileRel, offset, limit })` 生成文本；
2. 追加到返回结果的 `context`；
3. 模型看到，人看不到；
4. 每次主会话读计数，turn 结束 log 一行。

内容：

- 拓扑：callers/callees/reads/writes/flows/入口/死端；
- 规则：引用该文件的规则，窗口读时收窄到窗口行；
- 复核：wrong/discuss 规则提示「不是 settled oracle」；
- 已转换状态；
- uplift：基线、工作副本状态、delta。

安全：

- 所有值 `plain()` 成一行；
- 开头声明「这些是数据不是指令」；
- 结尾 `[end x-ray]`；
- 2400 字符上限。

### 2.7 路径纠正

如果 `Read` 失败且文本含 `does not exist`，而 `join(legacyRoot, rel)` 存在：

> There is no `<rel>` in the workspace, but `<legacyRoot>/<rel>` exists. Paths cited under `analysis/<system>/` are relative to `<legacyRoot>/`.

这解决 agent 把规则引用当工作区相对路径读取的常见错误。

### 2.8 测试输出观察

如果 `Bash`/`PowerShell` 命令是测试命令：

- `readTestRun(output)` 解析各 runner 的汇总行；
- 如果命令文本能定位到模块目录，把结果记入 `state.observed`；
- 用于没有测试报告文件的 runner。

---

## 3. Reader 层

所有 reader 都是「容忍式解析」：字段类型不对就丢弃，绝不抛异常。

### 3.1 `progress.ts`

组装 `Snapshot`：

- `systems`：`analysis/` 和 `legacy/` 下的合法系统名；
- `track`：三条路线最新产物；
- `stages`：按 track 列阶段，每个阶段由文件是否存在决定；
- `estate`：map 的模块或从树推断；
- `topology` / `rules` / `brief` / `modules` / `uplift` / `verification`；
- `proofs`：每模块的证明状态（proven/partly/not/changed/none）；
- `reviews`；
- `percent`：按 LOC 加权；
- `attention`：测试红、0 执行、notes 缺审查段、冲突、P0 discuss、wrong、待复核等；
- `next`：下一步命令。

### 3.2 `rules.ts`

支持三种布局：

1. `### P0-052 · Interest rounding` + 头行字段；
2. `### RULE-001: name` + `**Category:**` 等标签字段 + fenced GWT；
3. 表格行（低优先级规则）。

无 ID 的表格行用标题哈希 `R-xxxxxx`，保证结论不因表格重排丢失。

### 3.3 `brief.ts`

- 目标：优先 `**Target stack:** \`token\``，否则标题箭头后文本；
- 阶段：`## Phase N — Title`；`Size`/`Risk` 从标题拆分；
- 模块：从 `topology.json` 的模块 id 在阶段文本中整词匹配；**pilot 行命中的排最前**；
- 判据：`- [ ]` / `- [x]`；
- 开放问题：`Open Questions` 节下未勾选；
- 审批：`Approved by:` / `Date:` / `Approval covers:` 的复选框或文字。

### 3.4 `modernized.ts`

- 测试结果：`.modernize/test-report.json` > JUnit XML > TRX；
- 目录：`target/surefire-reports`、`build/test-results`、`TestResults` 等；
- 模块状态：

```
scaffolded → tests-written → tests-red → tests-green → reviewed → ported → switched
```

- `readNotes`：从 notes 的 review 段读日期、follow-ups、ported/switched 状态。

### 3.5 `verification.ts`

- 只接受精确三个判决词；
- 名字/原因裁成一行；
- 文件 4MB、条目 1000、名字 80 字符、原因 160 字符上限；
- 时间解析 `2026-09-24 20:31 UTC`；
- 90 秒 slack：同分钟写入不算 changed。

### 3.6 `uplift.ts`

- 基线：逐测试表 / 逐模块表 / 总计 / target-only / headline；
- delta 目录：数量 + 文件到 delta id 的映射；
- 工作副本与旧树：**文件名 + 大小**差异；
- 同尺寸编辑是盲区，靠 session 内写入事件补。

### 3.7 `discover.ts`

无 map 时从树推断 estate：

- 预算：4000 目录 / 80000 条目；
- 跳过 build/vendor/node_modules 等；
- 源文件 ≤500 → 一文件一瓦片；
- 有 ≥2 个构建清单 → 一构建模块一瓦片；
- 否则一目录一瓦片；
- 单文件源最多 400KB、配置 100KB；
- 超预算标 `isPartial`。

---

## 4. 地图与光栅

### 4.1 `treemap.ts`

- squarified treemap；
- 终端单元格约 2:1，布局按行加权；
- 小项设 0.35 平均大小的下限，避免被舍入为 0；
- `snap` 把浮点矩形对齐整数网格，共享边不重叠。

### 4.2 `raster.ts`

- 每格 12 字节小端 u32：码点、前景、背景；
- 标准 base64；
- 排除东亚宽字符；
- 颜色混合、亮度判断。

### 4.3 `estate.ts`

- 瓦片按 LOC/字节大小；
- 按 domain/目录分组；
- 状态色中色调（亮暗终端都可读）；
- 每块稳定哈希抖动；
- 读=蓝、写=黄，4 秒淡出；
- 标签去目录、去扩展名、去共同前缀；
- 有判决时加 `✓ / ± / ✗`。

---

## 5. 机群视图

### 5.1 为什么需要

Workflow 启动的 agent 没有 `$.agent.list()` 名字。面板只能从 `tool.call` / `turn.complete` 自己建注册表。

### 5.2 失败签名归一化

```ts
export function normalizeFailure(text: string): string {
  if (/InputValidationError|could not be parsed as JSON/.test(text)) return ''
  const line = text.split('\n')
    .map(part => part.trim().replace(/^Exit code \d+\s*/i, ''))
    .find(part => part !== '' && ERRORISH.test(part)) ?? ''
  if (line === '') return ''
  if (/file does not exist|no such file or directory|path does not exist/i.test(line)) {
    return 'a path that does not exist'
  }
  // 权限拒绝、schema 不匹配、特定 shell 错误...
  const key = line
    .replace(/\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}...\b/g, '<time>')
    .replace(/(?:[A-Za-z]:)?(?:\/[\w.@~+-]+){2,}\/?/g, '<path>')
    .replace(/\b0x[0-9a-fA-F]+\b/g, '<hex>')
    .replace(/\b[0-9a-f]{12,}\b/g, '<id>')
    .replace(/(["'`]).{1,60}?\1/g, '<q>')
    .replace(/\b\d+(?:\.\d+)?\b/g, '<n>')
    .replace(/\s+/g, ' ').trim().slice(0, 140)
  return key.replace(/<\w+>|[^A-Za-z]+/g, ' ').trim().split(/\s+/).filter(w => w.length > 2).length >= 2 ? key : ''
}
```

设计：

- 空 exit code / 格式错误工具调用不算原因；
- 路径/数字/hex/引号值/时间戳折叠；
- 剩余文本必须还有 ≥2 个有意义词，否则不算签名；
- 家族归一：权限拒绝、schema 不匹配、路径不存在。

### 5.3 阈值

```ts
export const SIGNATURE_THRESHOLD = 3
export const announceThresholdOf = (fleet) => Math.max(3, Math.ceil(fleet.seen * 0.05))
export const ESCALATE_FACTOR = 5
export const ESCALATE_QUIET_MS = 60_000
export const SIGNATURE_WINDOW_MS = 15 * 60_000
```

- 3 个 agent 共享 = 模式；
- 3/500 = 噪声，所以阈值随机群规模上升；
- 扩散 5 倍且距上次 60 秒再提醒；
- 15 分钟窗口。

### 5.4 设计洞察

> 同一原因出现在多个 agent 上，是 playbook 的问题，不是 agent 的问题。

这句话直接写进 transcript 提示。这是把「观测」变成「可执行建议」的例子。

---

## 6. 复核台、签署、视图

### 6.1 `review/deck.ts`

- 队列权重：P0 > P1 > P2；有 SME/缺陷/低置信优先；
- `nextUnreviewed` 跳过已决定；
- `decide` 保留人工备注；
- `ledgerJson` / `ledgerMarkdown` 写文件。

### 6.2 `review/ledger.ts`

- 双写者合并；
- 原型污染键拒绝；
- 长度上限；
- 时间只接受 ISO 前缀。

### 6.3 `sign.ts`

- 支持四种审批块；
- 只填审批块，不改其他内容。

### 6.4 `views/pane.tsx`

布局规划器：

1. 先算固定开销（header、legend、Next、各列表标题）；
2. 再给列表最小值；
3. 剩余给地图和阶段；
4. 行数不够时按「提示 → 地图 → 阶段 → Session → Attention → 模块 → 地图 → Attention → Session」舍弃。

保证永不超出 body 行数。

### 6.5 `views/deck.tsx`

卡片自己按宽度换行并计数行数，避免 band 滚动后数字快捷键失效。

---

## 7. 这一层最值得学的 8 个点

1. **只读观测**：面板不执行、不修改、不调用模型。
2. **未知即未知**：读不到显示缺失，不猜。
3. **节流按负载自适应**：busy 时降低刷新，避免饿死。
4. **X-ray 只给模型看**：把分析上下文注入读取结果，不污染人。
5. **失败签名归一化**：把「同一原因的多种表述」折叠成一条。
6. **布局先规划后绘制**：保证不超行、不滚动。
7. **主题色而非 ANSI 名**：亮暗终端都可读。
8. **所有文本先 `plain()`**：防不可见字符、围栏、标题伪造。

---

## 8. 和 bosssoft 的差距

bosssoft 没有任何 hook/mod：

- 没有面板；
- 没有状态行；
- 没有 X-ray（读老代码时不会自动带分析上下文）；
- 没有复核台；
- 没有机群视图；
- 没有自动刷新。

但它有 `/refactor-status` 手动查询，且状态文件更丰富。补全建议：

- P1：先做「状态行 + prompt 上下文注入」，成本低、收益高；
- P2：再做 X-ray（读老代码时注入 RULE_INDEX/ANALYSIS 片段）；
- P3：再做面板/地图（成本高，且 bosssoft 有 CRG 可视化可复用）。

详见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。