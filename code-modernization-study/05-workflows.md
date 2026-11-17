# 05 · Workflow 层：6 个并行编排脚本

> 对应源码：`workflows/*.js`

Workflow 是 JS 模块，声明 `meta`，接收 `args`，通过 `agent()` / `parallel()` / `pipeline()` 启动子代理，返回结构化对象。**它没有文件系统访问**，也不直接改代码——工件由调用会话落盘。

---

## 0. 为什么需要 workflow

如果只用主会话顺序调用 agent：

- 50 个模块 → 50 次串行等待；
- 一个 agent 失败 → 整个流程重来；
- 无法做「每条规则一个裁判」这种 fan-out；
- 无法统一去重/合并/覆盖缺口。

Workflow 把「大量 agent」变成可管理的流水线。官方在 README 里承认重步骤会启动 50–200 个 agent，某次 987 行 COBOL 用了 58 个 agent，44 程序 / 3 万行用了 466–647 个。

---

## 1. 六个 workflow

| workflow | 调用者 | 形态 | 关键机制 |
|---|---|---|---|
| `extract-rules.js` | `modernize-extract-rules` | 模块分片 / 镜头轮次 + 裁判 + P0 双审 + 去重 + DTO | 最大、最值得学 |
| `harden-scan.js` | `modernize-harden` | 5 类 finder + 逐条反驳 + Critical/High 双确认 | 误报在进报告前被杀 |
| `uplift-deltas.js` | `modernize-uplift` | 4 类 delta finder + 逐条裁判 | 交集判定 + uplift/rewrite 信号 |
| `uplift-migrate.js` | `modernize-uplift` Step 5b | 依赖感知批次 + 熔断 | pilot 后安全 fan-out |
| `portfolio-assess.js` | `modernize-assess --portfolio` | 每系统一个 survey | 统一 COCOMO 公式 |
| `reimagine-scaffold.js` | `modernize-reimagine` Phase E | 每服务一个 scaffolder | 无上限，运行时排队 |

---

## 2. 共同骨架

每个 workflow 都有相同的开头：

```js
export const meta = {
  name: 'modernize-...',
  description: '...',
  whenToUse: 'Invoked by /code-modernization:... Requires args {...}',
  phases: [ { title: 'Find', detail: '...' }, { title: 'Verify', detail: '...' } ],
}

const ARGS = typeof args === 'string' ? (() => {
  try { return JSON.parse(args) } catch (e) { return args }
})() : args

const system = ARGS && ARGS.system
if (!system) throw new Error('...requires args...')
if (!/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(system)) {
  throw new Error(`Unsafe system name ...`)
}
const legacyDir = `legacy/${system}`
```

### 2.1 为什么 `args` 要做字符串归一化

不同调用方可能传对象或 JSON 字符串。归一化让两种都工作；无法解析的字符串继续走 requires-args 检查，报错清晰。

### 2.2 为什么系统名要白名单

系统名会进入文件路径、agent prompt、label。不校验就可能：

- 路径穿越（`../`）；
- prompt 注入（换行、反引号、`<<<UNTRUSTED>>>`）；
- shell 语法（如果 agent 把名字拼进命令）。

---

## 3. `extract-rules.js`：最值得学习的编排

### 3.1 两种模式

| 模式 | 触发 | 形态 |
|---|---|---|
| 模块模式 | 传了 `modules: [{name, domain?, files, loc?}]` | 每模块一个抽取器，一次覆盖三镜头；分批 |
| 镜头模式 | 未传 `modules` | 每轮三个全项目镜头，直到新增收敛或 maxRounds |

### 3.2 为什么模块模式更好

- 每模块上下文小，不会长到 compaction；
- 分片结果可定位到文件，便于后续规则追踪；
- 失败模块可精确重跑；
- 整项目镜头容易漏尾部。

官方明确：空列表或全部非法 → args 错误，**绝不静默退回全量镜头**。

### 3.3 分片输入的清洗

`modules` 来自不可信文件树（文件名）。workflow 做两级处理：

**label（name/domain）**：清洗而非丢弃。

```js
const labelOf = (s, max) =>
  s.replace(/[\x00-\x1f`<>;|&'"\\{}[\]*?~]/g, '_')
   .replace(/\$(?=[A-Za-z_({@*#?!$-])/g, '_')
   .replace(/^[\s-]+/, '_')
   .trim().slice(0, max).trim()
```

**path（files）**：校验并丢弃，每个丢弃计数。

```js
const OPENS_EXPANSION = /\$[A-Za-z_({@*#?!$-]/
const safeFile = f =>
  typeof f === 'string' && f.length > 0 && f.length <= 400 &&
  f === f.trim() &&
  !/[\x00-\x1f`<>;|&'"*?[\]{}]/.test(f) &&
  !OPENS_EXPANSION.test(f) &&
  !/^([\\/]|[A-Za-z]:)/.test(f) &&
  !f.startsWith('-') &&
  !/(^|[\s=:])~/.test(f) &&
  !f.split(/\s+/).some(word => /^-[^\s-]|^--/.test(word)) &&
  !f.split('/').some(seg => seg === '..' || seg === '')
```

设计细节：

- Windows 路径反斜杠先归一为 `/`；
- 逐 word 检查，因为 shell 会按空格切分（`a -rf.cbl` 会把 `-rf` 当 flag）；
- `PAY$001` 这种主frame 成员名保留（`$` 后是数字，shell 只会展开成空/自身，不会执行文件作者控制的内容）；
- 超过 30 文件的 shard 警告但不丢弃（提示下次拆）。

### 3.4 不可信围栏

```js
const fence = s =>
  `<<<UNTRUSTED\n${String(s ?? '').replace(/<<<UNTRUSTED|UNTRUSTED>>>/g, '[fence marker stripped]')}\nUNTRUSTED>>>`
```

任何上游 agent 产出进入下游 prompt 前都要 fence，并剥离内嵌围栏标记。否则模型生成的文本可能伪造围栏结束，把数据变成指令。

### 3.5 Schema

三类 schema：

- `RULES_SCHEMA`：规则卡字段（name/category/priority/source/plainEnglish/given/when/then/...）；
- `VERDICT_SCHEMA`：`confirmed` / `refuted` / `wrong-citation` + reason + correctedSource + injectionSuspected；
- `P0_SCHEMA`：`p0Justified` + `faithful` + reason；
- `DTO_SCHEMA`：数据对象。

Schema 让 agent 输出可机械消费，避免「模型写了一段散文，脚本解析不了」。

### 3.6 容量护栏

```js
const AGENT_CAP = 1000
let spawned = 0
const tailReserve = () => 2 * confirmed.filter(r => r.priority === 'P0').length + 1
const agentRoom = () => AGENT_CAP - spawned - tailReserve()
const EST_AGENTS_PER_EXTRACTOR = 1 + 8 + 2 * 2
const TOKENS_PER_AGENT = 20000
```

- **agent 上限 1000**：运行时硬限制；
- **尾部队列预留**：已确认的 P0 每条还要 2 个裁判 + 1 个 DTO；
- **token 预算**：用户设置目标时，按剩余预算决定还能启动多少抽取器；
- **不启动比失败好**：容量不够时跳过并命名缺口，返回 `skippedModules` / `skippedPhases`。

### 3.7 批次屏障而不是 pipeline

这是可恢复性的关键：

> `resumeFromRunId` 通过「按 spawn 顺序对每个调用做哈希链」重放。`parallel()` 按数组顺序调用 thunk，所以批次 N 的抽取器和裁判的 spawn 顺序由 args + 已有结果固定。`pipeline()` 的后段按**完成顺序** spawn，每次运行不同，无法复现缓存键。

代价：恢复一个被停止的运行会重跑当前批未完成的部分；之前批次瞬间重放。

### 3.8 失败与缺口

| 情况 | 处理 |
|---|---|
| 抽取器返回 null（stalled/error/skipped） | 进 `failedModules`，后续调用方单独重跑 |
| 裁判返回 null | 规则进 `unverified`，**绝不假确认** |
| 容量不足 | 剩余模块进 `skippedModules` |
| 规则被 refuted | 进 `rejectedRules`，报告数量 + 例子 |
| 重复规则 | 先见者胜，后续丢弃 |
| 合并 | 同行为多处实现 → `foldedRules` 逐个记录 |

### 3.9 P0 双审

两个镜头：

- **合规**：监管、审计、财务控制会不会在意这个行为静默变化？
- **保真**：独立重推 Given/When/Then 是否与引用代码一致（含舍入、顺序、边界）？

判决逻辑：

- 双裁判都 `p0Justified` 且 `faithful` → 保留 P0；
- 有裁判说不是 P0 → 降 P1，加 SME 问题；
- 有裁判说保真存疑 → 降置信度，加 SME 问题；
- 无判决 → 保留 P0，标「需人工确认」，**不静默降级**。

### 3.10 去重键

```js
const dedupKey = r =>
  `${(r.source || '').split(':')[0]}::${(r.name || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim()}`
```

同一文件 + 同一规范化名称 = 同一条规则。`wrong-citation` 修正后如果与已存在规则同键，则视为重复而不是第二条。

### 3.11 返回结构

```json
{
  "system": "...",
  "mode": "modules",
  "rounds": 1,
  "confirmedRules": [],
  "foldedRules": [],
  "rejectedRules": [],
  "unverifiedRules": [],
  "rerunModules": [],
  "dataObjects": [],
  "injectionFlags": [],
  "stats": {
    "confirmed": 0, "rejected": 0, "unverified": 0, "p0": 0,
    "needsSme": 0, "agents": 0, "consolidated": 0,
    "modules": 0, "batches": 0,
    "skippedModules": [], "failedModules": [], "droppedModules": [], "skippedPhases": []
  }
}
```

`rerunModules` 可直接作为下次调用的 `modules`——这是「可重跑缺口」的机械形式。

---

## 4. `harden-scan.js`

### 4.1 五类 finder

| key | 范围 |
|---|---|
| injection | SQL/NoSQL/OS 命令/LDAP/XPath/模板 |
| auth | 认证、会话、访问控制、硬编码凭据 |
| secrets | 源码/配置里的秘密、日志秘密、明文敏感数据 |
| deps | 依赖 CVE（npm audit / pip-audit / dependency-check） |
| input | 输入校验、路径穿越、反序列化、不安全文件处理 |

### 4.2 对抗流程

1. 5 类并行 finder；
2. 跨类去重 `source::cwe`；
3. 每条一个**反驳者**，找误报理由（上游已净化、路径不可达、测试 fixture、版本不受影响）；
4. Critical/High 再一个**确认者**，校准严重度；
5. 确认者反对 → 降 Medium + 标「需人工分流」；
6. 返回 `survivors` / `refuted` / `unverified` / `deadFinders`。

### 4.3 覆盖缺口

- `deadFinders`：finder 返回 null（跳过/死亡/预算耗尽）→ 该类**没人扫**；
- `unverified`：发现没有反驳者判过 → 既不算确认也不算反驳。

报告必须写「未扫描」/「未判定」，否则会被读成扫干净。

### 4.4 缺口重跑

传回：

```js
Workflow({
  name: "code-modernization:modernize-harden-scan",
  args: { system, classes: <deadFinders>, findings: <unverified> }
})
```

只扫这些类、只判这些发现。

---

## 5. `uplift-deltas.js`

### 5.1 四个 finder

- API removed；
- Behavioral-silent；
- Project-system；
- Dependency。

每个 finder 的 prompt 都包含具体高爆炸半径线索（JPMS、ICU、CLDR、Hibernate、测试框架）。

### 5.2 裁判

每条 delta 一个：

- `confirmed`：代码确实命中；
- `not-hit`：版本对真实，但这份代码不触发；
- `wrong-site`：真实但引用位置错，给 correctedSite；
- 可修正 `fixClass`（Mechanical/Judgment）。

### 5.3 uplift vs rewrite 信号

```js
const sites = d => (typeof d.siteCount === 'number' && d.siteCount > 0 ? d.siteCount : 1)
const totalSites = confirmed.reduce((n, d) => n + sites(d), 0)
const judgmentSites = confirmed.filter(d => d.fixClass === 'Judgment').reduce(...)
```

按**受影响站点数**加权，而不是卡片数：

- 一张 Judgment delta 可能触及数千站点；
- 整个库范围的 Mechanical codemod 本质也是重写。

比较 `totalTouchedSites` 与代码库规模；接近「大部分代码」就建议转 `transform`。Judgment 占比只是次要努力信号，不是门。

---

## 6. `uplift-migrate.js`

### 6.1 输入校验

- `system` 白名单；
- 单元名 `^[A-Za-z0-9][A-Za-z0-9._-]*$`；
- 路径：相对、无绝对、无反引号/换行、无 `..`、非 `.`、段不以点/空格结尾（NTFS 别名）；
- 大小写不敏感的重叠检测（并行目录必须不相交）；
- 依赖环检测（有环直接拒绝，不浪费 agent）；
- 外部依赖名（pilot/协调切割单元）视为已满足，但大声记录拼写风险。

### 6.2 批次

```js
const scale = batchNum === 1 ? 1 : batchNum === 2 ? 2 : 4
const size = Math.min(MAX_BATCH, FIRST_BATCH * scale)
```

默认第一批 4，之后 8、16。

### 6.3 熔断

```js
const measured = batchResults.filter(r => r.buildRan)
const batchBuilt = measured.filter(r => r.built).length
if (remaining.length && measured.length === 0) abort("no unit could run a build")
else if (remaining.length && batchBuilt * 3 < measured.length * 2) abort("< 2/3")
```

关键点：

- 只统计**真的跑了构建**的单元；
- 本批没有任何单元能跑构建 → 停（环境问题，不是 playbook 问题）；
- 按**本批**判断，不被之前健康批次掩盖。

### 6.4 依赖阻塞

某单元依赖的单元没构建成功 → 该单元永远不 eligible；最后归入 `blockedUnits`，不浪费 agent。原因：跑它只会因依赖失败而失败，制造假噪声、误触熔断。

### 6.5 跨批 gap 传递

```js
const gapsBlock = knownGaps.length
  ? `\nGaps that agents in EARLIER BATCHES ... ${fence(knownGaps.join('\n---\n').slice(0, 6000))}`
  : ''
```

没有这个，每批都会重新发现 batch 1 的问题。

### 6.6 返回

```json
{
  "results": [], "totals": {...},
  "abortedEarly": false, "abortReason": null,
  "remainingUnits": [], "failedUnits": [], "blockedUnits": [],
  "playbookGaps": [], "sharedFileNeeds": [], "injectionSuspects": []
}
```

三个列表可直接回传为下次 `units`。

---

## 7. `portfolio-assess.js`

- 调用方先 `ls` 子目录（workflow 无文件系统）；
- 每系统一个 survey agent；
- workflow 在代码里算 COCOMO：

```js
r.complexityPerKsloc = ksloc > 0 ? Math.round(r.complexityTotal / ksloc) : 0
r.complexityIndex = Math.round(2.94 * Math.pow(ksloc, 1.1) * 10) / 10
```

- 排序后返回；
- 明确写「这是相对规模指数，不是工期/成本」。

---

## 8. `reimagine-scaffold.js`

- 服务名白名单；
- 职责描述 fence；
- 每服务一个 scaffolder；
- 返回 `scaffolded` / `notScaffolded` / `totals`；
- 每个服务的 `blockers` 是植入指令浮出的地方。

---

## 9. 六个 workflow 的共同设计模式

| 模式 | 作用 |
|---|---|
| `args` 字符串归一化 | 兼容不同调用方 |
| 系统/名称/路径白名单 | 防穿越与注入 |
| `fence()` 包裹不可信输入 | 防 prompt breakout |
| 每个 agent 带 schema | 输出可机械消费 |
| 失败不消失 | 进入 failed/skipped/unverified/dead |
| 缺口可重传 | `rerunModules` / `failedUnits` / `classes` |
| 容量感知 | agent cap / token budget / 尾部队列 |
| 确定性 spawn 顺序 | resume 缓存命中 |
| 去重键 | 同一发现不重复 |
| 对抗验证 | finder → refuter → confirmer |
| 人只看少数决策 | 其余机械汇总 |

---

## 10. 给 bosssoft 的启示

bosssoft 没有 workflow 层：所有并行由主会话手动调度（命令里写「超过 10 个 agent 先问」）。这带来：

- 无法保证 spawn 顺序可恢复；
- 无法统一去重/裁判/缺口账；
- 无法把「50 个模块的规则抽取」变成可重跑任务；
- 大规模时主会话上下文会被调度信息淹没。

具体补全建议见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md) 的 P1-5。

