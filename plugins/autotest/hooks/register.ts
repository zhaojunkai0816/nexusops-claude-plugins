import type { Engine, On, PluginOptions, Timer } from 'claude-code'

// —— 覆盖率驾驶舱（jacoco 的 mod 组件，纯只读报表）——
//
// /jacoco-loop 打开侧栏窗格：总览（多 label 分组全列）· 趋势（形态 A 归档聚合+当前库值 /
// 形态 B 多 label 同序列）· 缺口明细（类降序 + 行段下钻）· 对比（同序列最近两轮）。
//
// 红线（epic §8.9）：面板零写路径——子进程仅 python 解析链探测出的解释器（只读解析 config）/
// nexusops-autotest-loop-cli
// history|show|diff（实测只读），$.fs 仅 read/list/stat/exists，禁 store/analyze/suggest；
// 无任何操作按钮（仅阅读性展开/折叠/翻页）；全失败路径静默（不弹错不阻塞，三 skill 照常）。
//
// 刷新三时机（epic §8.7）：①打开时（/jacoco-loop → ui.open → refresh）；
// ②补测入库联动（tool.call(Bash) 后置观察识别 store 命令 → 去抖 3s）；
// ③打开期间周期（默认 180s，userConfig 可配；refresh 首行 paneOpen gate，关着零子进程）。
//
// 数据策略（epic §8.2）：mod 只做壳，数据全走 nexusops-autotest-loop-cli 子进程 JSON，不直查
// coverage.db；绕行 cli-from-config.sh（其对 history/trend 自动拼 CLI 不认的 --label），
// 自己解析 .autotest-loop/config.yaml（python+pyyaml，CRG PARSE_CONFIG 同款）后直调
// CLI 显式 --db/--format。取数命令清单见 epic §8.2 表。

/** 面板窗格 id（/jacoco-loop 命令开；ui.render 按 requestId 判定） */
export const PANE_ID = 'jacoco-loop'

/** 补测入库后的联动刷新去抖（ms）：等同轮后续命令（analyze/archive）跑完 */
export const REFRESH_DELAY_MS = 3_000

/** 单次取数超时（ms）：gab 实测全刷新 ≈1.2s，余量充足 */
export const FETCH_TIMEOUT_MS = 15_000

/** 周期刷新默认周期（s），userConfig 可配（30–3600） */
export const DEFAULT_INTERVAL_S = 180
export const MIN_INTERVAL_S = 30
export const MAX_INTERVAL_S = 3600

/** label show 取数上限（按最近活动倒序，超出显式计数提示）——防异常多 label 拖垮刷新 */
export const SHOW_LABEL_LIMIT = 8

/** 缺口清单默认头部类数（阅读性窗口；展开全部见 GAP_PAGE_SIZE） */
export const GAP_HEAD_COUNT = 20

/** 展开全部后的分页大小（单树 10 万字符上限 ≈1200 类，每页 500 类翻阅至全量） */
export const GAP_PAGE_SIZE = 500

/** 每类展开的 top 缺口行段数（连续未覆盖行合并、按段长降序） */
export const SEGMENTS_PER_CLASS = 5

/** 轮次明细每序列上限（超出提示走 nexusops-autotest-loop-cli history 看全量） */
export const ROUND_DETAIL_LIMIT = 50

/** 归档轮点与库值轮点同轮去重窗口（ms）：store→archive 正常间隔量级 */
export const DEDUP_WINDOW_MS = 300_000

/** 对比区改善/恶化各列头部条数（完整清单计数呈现） */
export const COMPARE_HEAD_COUNT = 5

// —— 数据形状（epic §8.3 实测）——

/** .autotest-loop/config.yaml 解析结果：missing=未初始化；broken=存在但解析失败 */
export type ParsedConfig =
  | { kind: 'missing' }
  | { kind: 'broken' }
  | { kind: 'ok'; db: string; label: string; exec: string; root: string }

/** `nexusops-autotest-loop-cli history --format json` 的 builds[] 条目 */
export type HistoryBuild = {
  label: string
  storedAt: number
  storedAtIso?: string
  classes?: number
  mismatch?: number
  linesCovered?: number
  linesMissed?: number
}

/** history/show/analyze 的 classes[] 条目（行号数组形态；analyze/show 同构） */
export type ShowClass = {
  class: string
  classId?: string
  noMatch?: boolean
  linesCovered?: number[]
  linesMissed?: number[]
  totalLines?: number
  lineRate?: number
}

/** `nexusops-autotest-loop-cli show --format json` 结果（summary 默认已排除失配类） */
export type ShowData = {
  summary?: {
    classes?: number
    mismatch?: number
    excludedMismatch?: number
    linesCovered?: number
    linesMissed?: number
  }
  classes: ShowClass[]
}

/** `nexusops-autotest-loop-cli diff --format json` 的 classes[] 条目 */
export type DiffClass = {
  class: string
  status?: 'unchanged' | 'added' | 'removed' | 'unreliable'
  baseRate?: number | null
  newRate?: number | null
  delta?: number | null
}

/** `nexusops-autotest-loop-cli diff --format json` 结果 */
export type DiffData = {
  summary?: {
    baseClasses?: number
    newClasses?: number
    baseRate?: number | null
    newRate?: number | null
    rateDelta?: number | null
  }
  classes?: DiffClass[]
}

/** 趋势序列轮点（归档=rounds/ 归档还原；当前=库值） */
export type RoundPoint = {
  label: string
  source: '归档' | '当前'
  at: number
  rate?: number
  covered?: number
  missed?: number
  classes?: number
  mismatch?: number
  /** top-N 快照等缺数口径标注（rate 缺数时必带） */
  snapshotNote?: string
}

/** 连续未覆盖行段 */
export type LineSegment = { from: number; to: number; count: number }

/** 缺口清单行（missed 降序；全覆盖沉底） */
export type GapRow = {
  class: string
  missed: number
  total?: number
  rate?: number
  noMatch?: boolean
  /** top 段（SEGMENTS_PER_CLASS 截取后） */
  segments: LineSegment[]
  /** 合并后的全部段数（> segments.length 时渲染「还有 N 段」指路） */
  segmentCount: number
}

export type GapView = {
  rows: GapRow[]
  /** 清单全长（展开全部的 N） */
  total: number
  /** 本次取数失败沿用旧值（或缺数）标注 */
  stale?: true
  excludedMismatch?: number
}

export type CompareKind = 'improved' | 'worsened' | 'flat' | 'added' | 'removed' | 'unreliable'

export type CompareRow = { class: string; kind: CompareKind; baseRate?: number; newRate?: number }

/** 同序列最近两轮对比视图 */
export type ComparisonView = {
  a: RoundPoint
  b: RoundPoint
  /** 整体涨跌行（基线缺全局数字时 undefined，渲染「—」+ note） */
  overall?: string
  rows: CompareRow[]
  note?: string
}

/** 每 label 的面板视图（refresh 填、ui.render 读） */
export type LabelView = {
  label: string
  /** 趋势序列（归档+库值合并去重，升序；形态 B 含同序列兄弟 label 的库值点） */
  series: RoundPoint[]
  /** 总览主数字（该 label 自己的最新库值） */
  latest: RoundPoint
  /** 序列内上一点（较上轮；仅一轮或上点缺全局数字时不参与变化计算） */
  prev?: RoundPoint
  mismatch: number
  gap: GapView
  /** report/<label> 相对路径（存在才显示指路） */
  reportDir?: string
  comparison?: ComparisonView
  /** 无对比数据的说明（暂无可对比 / 对比缺失） */
  noComparison?: string
}

/** 整板视图：state 分流四态（§8.8 降级映射） */
export type CockpitView = {
  state: 'uninitialized' | 'configBroken' | 'cliMissing' | 'ready'
  /** 仓根绝对路径（标头仓库名取 basename） */
  root: string
  labels: LabelView[]
  /** 数据时间 = history builds storedAtIso 最大值 */
  dataAt?: string
  /** 本次刷新时刻（「刷新于」） */
  checkedAt: number
  /** 整体提示行（数据缺失/先跑 store 等） */
  note?: string
  /** 超出 show 上限未展开明细的 label 计数 */
  extraLabels?: number
}

// ————————————————————————————————————————————————
// 纯函数层（全部 export，零 $ 依赖，单测主战场）
// ————————————————————————————————————————————————

/** 仓库名 = 路径末段（标头用；Windows 反斜杠同为分隔符） */
export function nameOf(path: string): string {
  return path.replace(/[\\/]+$/, '').split(/[\\/]/).at(-1) ?? path
}

/** 覆盖率口径与 CLI 一致：covered/(covered+missed)；分母 0 视为缺数 */
export function rateOf(covered: number | undefined, missed: number | undefined): number | undefined {
  if (covered === undefined || missed === undefined || covered + missed <= 0) return undefined
  return covered / (covered + missed)
}

/**
 * 形态 B「同一覆盖序列」归组（epic §8.4-2，保守日期后缀规则）：
 * `-(YYYYMMDD | YYYY-MM-DD)` 结尾剥尾得基名，未命中即 label 本身。
 * `-r<N>` 数字后缀不归组（gab 的 r1 是系列名，剥了会跨序列混比）；
 * 宁拆不并——不合约定的命名表现为序列被拆多条（劣化但不混比）。
 */
export function seriesBaseOf(label: string): string {
  const m = /^(.*)-(\d{8}|\d{4}-\d{2}-\d{2})$/.exec(label)
  const base = m?.[1] ?? ''
  return base === '' ? label : base
}

/** 归档文件名解析（epic §8.4-7）：`日期-label-(analyze|suggest).json`，贪婪中段=label；不合式 undefined */
export function archiveFileOf(
  name: string,
): { date: string; label: string; kind: 'analyze' | 'suggest' } | undefined {
  const m = /^(\d{4}-\d{2}-\d{2})-(.+)-(analyze|suggest)\.json$/.exec(name)
  if (m === null) return undefined
  return { date: m[1] ?? '', label: m[2] ?? '', kind: m[3] as 'analyze' | 'suggest' }
}

/**
 * 归档轮点还原（epic §8.4-8）：归档 analyze JSON 无全局 rate/covered/missed——
 * 全量快照（classes 数 ≥ summary.analyzed）→ 求和还原；top-N 快照 → 数字缺数 +
 * 「top-N 快照」标注（类数取 summary.analyzed）。不虚构、不从人类台账抽数。
 */
export function archiveRoundOf(text: string, at: number, label: string): RoundPoint | undefined {
  let data: { summary?: { analyzed?: number }; classes?: ShowClass[] }
  try {
    data = JSON.parse(text) as { summary?: { analyzed?: number }; classes?: ShowClass[] }
  } catch {
    return undefined
  }
  const classes = Array.isArray(data.classes) ? data.classes : undefined
  if (classes === undefined) return undefined
  const analyzed = data.summary?.analyzed
  let covered = 0
  let missed = 0
  for (const c of classes) {
    covered += c.linesCovered?.length ?? 0
    missed += c.linesMissed?.length ?? 0
  }
  if (analyzed !== undefined && classes.length >= analyzed) {
    return { label, source: '归档', at, covered, missed, rate: rateOf(covered, missed), classes: analyzed }
  }
  return {
    label,
    source: '归档',
    at,
    classes: analyzed ?? classes.length,
    snapshotNote: `top-${classes.length} 快照`,
  }
}

/** history 库值 build → 轮点（rate/covered/missed 直接来自 history 字段推导） */
export function buildPointOf(b: HistoryBuild): RoundPoint {
  const covered = b.linesCovered
  const missed = b.linesMissed
  return {
    label: b.label,
    source: '当前',
    at: b.storedAt,
    rate: rateOf(covered, missed),
    covered,
    missed,
    classes: b.classes,
    mismatch: b.mismatch,
  }
}

/**
 * 归档 + 库值轮点合并：同 label 且 |归档mtime − 库值storedAt| ≤ 300s 视为同轮，
 * 保留库值点（来源「当前」）；超窗的数值相同双点如实并存；按时间升序。
 */
export function roundPointsOf(
  archives: readonly RoundPoint[],
  builds: readonly RoundPoint[],
): RoundPoint[] {
  const points: RoundPoint[] = [...builds]
  for (const a of archives) {
    const twin = builds.some(b => b.label === a.label && Math.abs(b.at - a.at) <= DEDUP_WINDOW_MS)
    if (!twin) points.push(a)
  }
  return [...points].sort((x, y) => x.at - y.at)
}

/** 某 label 的序列（按 §8.4-2 基名归组；永不跨序列） */
export function seriesOf(label: string, points: readonly RoundPoint[]): RoundPoint[] {
  const base = seriesBaseOf(label)
  return points.filter(p => seriesBaseOf(p.label) === base)
}

/** 序列内 latest 的上一点（没有即 undefined——仅一轮不显示较上轮） */
export function prevOf(series: readonly RoundPoint[], latest: RoundPoint): RoundPoint | undefined {
  const idx = series.findIndex(p => p.label === latest.label && p.at === latest.at)
  if (idx > 0) return series[idx - 1]
  return undefined
}

/** 各 label 按最新入库时间倒序（总览分组全列的顺序） */
export function labelOrderOf(builds: readonly HistoryBuild[]): string[] {
  const latest = new Map<string, number>()
  for (const b of builds) latest.set(b.label, Math.max(latest.get(b.label) ?? 0, b.storedAt))
  return [...latest.entries()].sort((a, b) => b[1] - a[1]).map(([label]) => label)
}

/** 连续行号合并为行段（全量，不截取）：`[1,2,3,7,8,20] → [1-3][7-8][20]`，段长随扩随记 */
function mergeSegments(lines: readonly number[]): LineSegment[] {
  const sorted = [...lines].sort((a, b) => a - b)
  const segs: LineSegment[] = []
  for (const n of sorted) {
    const last = segs.at(-1)
    if (last !== undefined && last.to === n - 1) {
      last.to = n
      last.count = n - last.from + 1
    } else if (last !== undefined && last.to === n) {
      // 重复行号：跳过
    } else {
      segs.push({ from: n, to: n, count: 1 })
    }
  }
  return segs
}

/** top 缺口行段：段长降序取前 N */
export function segmentsOf(lines: readonly number[], max: number = SEGMENTS_PER_CLASS): LineSegment[] {
  return mergeSegments(lines).sort((a, b) => b.count - a.count).slice(0, max)
}

/** 合并后的全部段数（截取前计数，供「还有 N 段」指路） */
export function segmentCountOf(lines: readonly number[]): number {
  return mergeSegments(lines).length
}

/** 缺口清单（epic §5 裁决）：未覆盖行数降序 → 同数行覆盖率升序 → 全覆盖沉底 */
export function gapRowsOf(classes: readonly ShowClass[]): GapRow[] {
  const rows: GapRow[] = classes.map(c => {
    const missedLines = c.linesMissed ?? []
    const segs = mergeSegments(missedLines)
    return {
      class: c.class,
      missed: missedLines.length,
      total: c.totalLines,
      rate: c.lineRate,
      noMatch: c.noMatch === true,
      segments: segs.sort((a, b) => b.count - a.count).slice(0, SEGMENTS_PER_CLASS),
      segmentCount: segs.length,
    }
  })
  const byMissed = (a: GapRow, b: GapRow) =>
    b.missed - a.missed || (a.rate ?? 1) - (b.rate ?? 1) || a.class.localeCompare(b.class)
  const open = rows.filter(r => r.missed > 0).sort(byMissed)
  const full = rows.filter(r => r.missed === 0).sort(byMissed)
  return [...open, ...full]
}

/** diff classes[] → 归类行（epic §8.4-1：unchanged 内按 newRate−baseRate 分改善/恶化/持平；
 *  diff 自带 delta 在零行/失配侧为 null 不可依赖，方向一律现算） */
export function diffRowsOf(classes: readonly DiffClass[]): CompareRow[] {
  return classes.map(c => {
    const base = typeof c.baseRate === 'number' ? c.baseRate : undefined
    const neu = typeof c.newRate === 'number' ? c.newRate : undefined
    if (c.status === 'added') return { class: c.class, kind: 'added' as const, newRate: neu }
    if (c.status === 'removed') return { class: c.class, kind: 'removed' as const, baseRate: base }
    if (c.status === 'unreliable') {
      return { class: c.class, kind: 'unreliable' as const, baseRate: base, newRate: neu }
    }
    return { class: c.class, kind: kindOfDelta(base, neu), baseRate: base, newRate: neu }
  })
}

/** 形态 A 类级配对（归档 classes × 当前 show classes 按 FQN；失配类不可比不混入涨跌） */
export function comparisonRowsOf(base: readonly ShowClass[], cur: readonly ShowClass[]): CompareRow[] {
  const baseMap = new Map(base.map(c => [c.class, c]))
  const curMap = new Map(cur.map(c => [c.class, c]))
  const rows: CompareRow[] = []
  for (const [name, c] of curMap) {
    const b = baseMap.get(name)
    if (b === undefined) {
      rows.push({ class: name, kind: 'added', newRate: c.lineRate })
      continue
    }
    if (b.noMatch === true || c.noMatch === true) {
      rows.push({ class: name, kind: 'unreliable', baseRate: b.lineRate, newRate: c.lineRate })
      continue
    }
    rows.push({ class: name, kind: kindOfDelta(b.lineRate, c.lineRate), baseRate: b.lineRate, newRate: c.lineRate })
  }
  for (const [name, b] of baseMap) {
    if (!curMap.has(name)) rows.push({ class: name, kind: 'removed', baseRate: b.lineRate })
  }
  return rows
}

function kindOfDelta(base: number | undefined, neu: number | undefined): CompareKind {
  const d = base !== undefined && neu !== undefined ? neu - base : undefined
  if (d === undefined || d === 0) return 'flat'
  return d > 0 ? 'improved' : 'worsened'
}

function rowDelta(r: CompareRow): number {
  return (r.newRate ?? 0) - (r.baseRate ?? 0)
}

/**
 * 补测入库命令识别（epic §8.4-3）：命中 `nexusops-autotest-loop-cli … store` /
 * `cli-from-config.sh … store` /（含 .autotest-loop 且含词 store）。
 * 兼容别名：`nexusops-jacoco`（CLI 前身命令名，npm 全局包保留）同命中。
 * 误触发代价=一次只读刷新（无害）；`git stash store`、`npm store` 不命中。
 */
export function isCoverageStore(command: string): boolean {
  if (/\bstore\b/.test(command) === false) return false
  if (/(^|[\s/\\])(nexusops-autotest-loop-cli|nexusops-jacoco)(\s|$)/.test(command)) return true
  if (/(^|[\s/\\])cli-from-config\.sh(\s|$)/.test(command)) return true
  return command.includes('.autotest-loop')
}

/** show 输出解析（容错尾部 `!! excluded N mismatch classes` 提示行） */
export function parseShowJson(stdout: string): ShowData | undefined {
  const attempt = (text: string): ShowData | undefined => {
    try {
      const data = JSON.parse(text) as ShowData
      if (data === null || typeof data !== 'object') return undefined
      if (typeof data.summary !== 'object' || data.summary === null) return undefined
      if (!Array.isArray(data.classes)) return undefined
      return data
    } catch {
      return undefined
    }
  }
  const direct = attempt(stdout)
  if (direct !== undefined) return direct
  const note = stdout.lastIndexOf('\n!!')
  if (note >= 0) return attempt(stdout.slice(0, note))
  const brace = stdout.lastIndexOf('}')
  return brace >= 0 ? attempt(stdout.slice(0, brace + 1)) : undefined
}

/** history 输出解析（builds 数组；条目形状过滤防 {builds:[null]} 类畸形；解析失败 undefined 供上层分「失败/空」两态） */
export function historyBuildsOf(stdout: string): HistoryBuild[] | undefined {
  try {
    const data = JSON.parse(stdout) as { builds?: HistoryBuild[] }
    if (!Array.isArray(data.builds)) return undefined
    return data.builds.filter(
      (b): b is HistoryBuild =>
        b !== null && typeof b === 'object' && typeof b.label === 'string' && typeof b.storedAt === 'number',
    )
  } catch {
    return undefined
  }
}

/** diff 输出解析 */
export function parseDiffJson(stdout: string): DiffData | undefined {
  try {
    const data = JSON.parse(stdout) as DiffData
    if (data === null || typeof data !== 'object') return undefined
    return data
  } catch {
    return undefined
  }
}

/** config 解析输出 → 分态（epic §8.2：exists 分流引导态，broken 区别于引导态） */
export function parseConfigOut(stdout: string): ParsedConfig {
  let data: {
    exists?: boolean
    broken?: boolean
    db?: string
    label?: string
    exec?: string
    root?: string
  }
  try {
    data = JSON.parse(stdout) as typeof data
  } catch {
    return { kind: 'broken' }
  }
  if (data.exists !== true) return { kind: 'missing' }
  if (
    data.broken === true ||
    typeof data.db !== 'string' ||
    data.db === '' ||
    typeof data.root !== 'string' ||
    data.root === ''
  ) {
    return { kind: 'broken' }
  }
  return { kind: 'ok', db: data.db, label: data.label ?? '', exec: data.exec ?? '', root: data.root }
}

// —— 格式化 ——

/** 百分比：77.6%；缺数「—」 */
export function pctOf(rate: number | undefined): string {
  return rate === undefined ? '—' : `${(rate * 100).toFixed(1)}%`
}

/** 带箭头的百分点变化（箭头+符号双编码，不只靠色）：▲+4.9pp / ▼-4.9pp */
export function ppTextOf(pp: number): string {
  const sign = pp >= 0 ? '+' : ''
  return `${pp >= 0 ? '▲' : '▼'}${sign}${pp.toFixed(1)}pp`
}

/** 纯数值百分点（对比行括号内）：+4.9pp / -4.9pp */
export function ppPlainOf(pp: number): string {
  return `${pp >= 0 ? '+' : ''}${pp.toFixed(1)}pp`
}

/** 较上轮变化（pp）；无上轮或任一端缺全局数字 → undefined（不显示、不显示 0） */
export function deltaPpOf(prev: RoundPoint | undefined, cur: RoundPoint): number | undefined {
  if (prev?.rate === undefined || cur.rate === undefined) return undefined
  return (cur.rate - prev.rate) * 100
}

/** `MM-DD HH:mm`（轮次时间） */
export function stampOf(at: number): string {
  const d = new Date(at)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

/** `MM-DD`（序列行端点日期） */
export function dateOf(at: number): string {
  return stampOf(at).slice(0, 5)
}

/** `HH:mm:ss`（刷新于） */
export function clockOf(at: number): string {
  const d = new Date(at)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

/** ISO → `MM-DD HH:mm`；解析不了 undefined */
export function isoStampOf(iso: string): string | undefined {
  const t = Date.parse(iso)
  return Number.isNaN(t) ? undefined : stampOf(t)
}

// —— 行文本装配（§8.5：供渲染与 textOf 断言） ——

/** 轮点在序列行里的文本；缺数点「类 N · top-N 快照」不虚构 */
export function pointTextOf(p: RoundPoint): string {
  if (p.rate !== undefined) return pctOf(p.rate)
  if (p.classes !== undefined) {
    return `类 ${p.classes}${p.snapshotNote !== undefined ? ` · ${p.snapshotNote}` : ''}`
  }
  return '—'
}

/** 趋势序列行：`82.5% ─▶ 77.6%（10-21 归档 → 10-22 当前）`；单点只列当前 */
export function sequenceLineOf(series: readonly RoundPoint[]): string {
  const first = series.at(0)
  const last = series.at(-1)
  if (first === undefined || last === undefined) return '序列：—'
  if (series.length < 2) return `序列：${pointTextOf(last)}（${dateOf(last.at)} ${last.source}）`
  return `序列：${pointTextOf(first)} ─▶ ${pointTextOf(last)}（${dateOf(first.at)} ${first.source} → ${dateOf(last.at)} ${last.source}）`
}

/** 轮次明细行（时间/label/覆盖率/covered/missed/类数/失配/来源，逐轮一行） */
export function roundLinesOf(series: readonly RoundPoint[]): { lines: string[]; total: number } {
  const lines = series.slice(-ROUND_DETAIL_LIMIT).map(p =>
    [
      stampOf(p.at),
      p.label,
      pctOf(p.rate),
      p.covered !== undefined && p.missed !== undefined ? `行 ${p.covered}/${p.missed}` : '行 —',
      p.classes !== undefined ? `类 ${p.classes}` : '类 —',
      p.mismatch !== undefined ? `失配 ${p.mismatch}` : '失配 —',
      p.source,
      p.snapshotNote,
    ]
      .filter(s => s !== undefined)
      .join(' · '),
  )
  return { lines, total: series.length }
}

export type OverviewParts = {
  label: string
  rate?: number
  /** 较上轮（pp）；无上轮/缺数 undefined */
  pp?: number
  mismatch: number
  line2: string
}

/** 总览卡结构化部件（渲染着色用；overviewLinesOf 供纯文本断言） */
export function overviewPartsOf(lv: LabelView): OverviewParts {
  const pp = deltaPpOf(lv.prev, lv.latest)
  const covered = lv.latest.covered
  const missed = lv.latest.missed
  return {
    label: lv.label,
    rate: lv.latest.rate,
    pp,
    mismatch: lv.mismatch,
    line2: `行 ${covered ?? '—'}/${missed ?? '—'} · 类 ${lv.latest.classes ?? '—'} · 最新轮 ${stampOf(lv.latest.at)}`,
  }
}

/** 总览卡纯文本（行 1 主数字+变化+徽标；行 2 dim 详情） */
export function overviewLinesOf(lv: LabelView): string[] {
  const parts = overviewPartsOf(lv)
  const line1 = [
    parts.label,
    pctOf(parts.rate),
    parts.pp !== undefined ? ppTextOf(parts.pp) : undefined,
    parts.mismatch > 0 ? `⚠失配 ${parts.mismatch}` : undefined,
  ]
    .filter(s => s !== undefined)
    .join('  ')
  return [line1, parts.line2]
}

/** 缺口类行：`未覆盖行数 类名 总行数 行覆盖率 [⚠失配]` */
export function gapClassLineOf(row: GapRow): string {
  return [
    `${row.missed} 行`,
    row.class,
    row.total !== undefined ? `共 ${row.total} 行` : undefined,
    row.rate !== undefined ? pctOf(row.rate) : undefined,
    row.noMatch === true ? '⚠失配' : undefined,
  ]
    .filter(s => s !== undefined)
    .join('  ')
}

/** 行段行：`L147-158（12 行）`；单行 `L20（1 行）` */
export function gapSegmentLineOf(s: LineSegment): string {
  return s.from === s.to ? `L${s.from}（1 行）` : `L${s.from}-${s.to}（${s.count} 行）`
}

/** 对比区类级计数行（只列非零段） */
export function compareCountLineOf(rows: readonly CompareRow[]): string {
  const count = (kind: CompareKind) => rows.filter(r => r.kind === kind).length
  const parts = [
    count('improved') > 0 ? `改善 ${count('improved')}` : undefined,
    count('worsened') > 0 ? `恶化 ${count('worsened')}` : undefined,
    count('added') > 0 ? `新增 ${count('added')}` : undefined,
    count('removed') > 0 ? `移除 ${count('removed')}` : undefined,
    count('unreliable') > 0 ? `失配不可比 ${count('unreliable')}` : undefined,
  ].filter(s => s !== undefined)
  return parts.length === 0 ? '类级：两轮类集无可比变化' : `类级：${parts.join(' · ')}`
}

/** 对比类级行：`↑ 类 71.2% → 85.0%`（新增/移除/失配如实归类） */
export function compareRowLineOf(row: CompareRow): string {
  const arrow = row.kind === 'improved' ? '↑' : row.kind === 'worsened' ? '↓' : '·'
  const kindText =
    row.kind === 'added'
      ? '（新增）'
      : row.kind === 'removed'
        ? '（移除）'
        : row.kind === 'unreliable'
          ? '（失配）'
          : ''
  return `${arrow} ${row.class}  ${pctOf(row.baseRate)} → ${pctOf(row.newRate)}${kindText}`
}

/** 对比区整体涨跌行：`82.5% → 77.6%（-4.9pp）`；端点缺数 undefined（渲染「—」+ note） */
export function overallLineOf(a: RoundPoint, b: RoundPoint): string | undefined {
  if (a.rate === undefined || b.rate === undefined) return undefined
  return `${pctOf(a.rate)} → ${pctOf(b.rate)}（${ppPlainOf((b.rate - a.rate) * 100)}）`
}

/** 对比区纯文本装配（供断言） */
export function compareLinesOf(cv: ComparisonView): string[] {
  const lines = [`对比（${stampOf(cv.a.at)} → ${stampOf(cv.b.at)}）：${cv.overall ?? '整体涨跌 —'}`]
  lines.push(`类 ${cv.a.classes ?? '—'} → ${cv.b.classes ?? '—'}`)
  lines.push(compareCountLineOf(cv.rows))
  const improved = cv.rows
    .filter(r => r.kind === 'improved')
    .sort((x, y) => rowDelta(y) - rowDelta(x))
    .slice(0, COMPARE_HEAD_COUNT)
  const worsened = cv.rows
    .filter(r => r.kind === 'worsened')
    .sort((x, y) => rowDelta(x) - rowDelta(y))
    .slice(0, COMPARE_HEAD_COUNT)
  for (const r of improved) lines.push(compareRowLineOf(r))
  for (const r of worsened) lines.push(compareRowLineOf(r))
  if (cv.note !== undefined) lines.push(cv.note)
  return lines
}

// ————————————————————————————————————————————————
// IO 层（$ 只出现在模块顶层函数——validate 硬约束）
// ————————————————————————————————————————————————

// —— python 解释器探测（Windows 无 python3 常名，仅 python/py；解释器解析链 + 进程级缓存）——

/** 候选统一 python3 → python → py：macOS/Linux 首个即中；Windows 上 python3 spawn 失败
 *  （ENOENT，mod 运行时无 process 全局，不判平台）自然落到 python/py。
 *  WindowsApps 的 python 商店 stub --version 退出码非 0，探测同样跳过，无须特判。 */
const PY_CANDIDATES: readonly string[] = ['python3', 'python', 'py']

let pyProbe: Promise<string | null> | undefined

/** 探测 PATH 上可用的 python 解释器（进程级缓存含 in-flight；全缺返回 null，调用方静默归类——失败静默红线） */
function resolvePython($: Engine): Promise<string | null> {
  pyProbe ??= (async () => {
    for (const cand of PY_CANDIDATES) {
      const ok = await $.process
        .run([cand, '--version'], { timeoutMs: 3_000 })
        .then(r => r.exitCode === 0)
        .catch(() => false)
      if (ok) return cand
    }
    return null
  })()
  return pyProbe
}

// python3 + pyyaml 解析 .autotest-loop/config.yaml（仓库规范：复杂配置不做手写 YAML 解析）。
// 分态输出（epic §8.2）：缺失 {exists:false} / 解析失败 {exists:true,broken:true} /
// 正常 {exists:true,db,label,exec,root}（db/exec 相对路径按仓根转绝对）——均 exit 0，
// 由 mod 读 flags 分流引导态 vs 配置损坏态，防 python3 缺失被误判为未初始化。
const PARSE_CONFIG = [
  'import json, os, sys',
  'p = sys.argv[1]',
  'try:',
  '    import yaml',
  'except Exception:',
  "    print(json.dumps({'exists': True, 'broken': True}))",
  '    sys.exit(0)',
  'try:',
  '    with open(p) as f:',
  '        c = yaml.safe_load(f)',
  'except FileNotFoundError:',
  "    print(json.dumps({'exists': False}))",
  '    sys.exit(0)',
  'except Exception:',
  "    print(json.dumps({'exists': True, 'broken': True}))",
  '    sys.exit(0)',
  'if not isinstance(c, dict) or not c.get("db"):',
  "    print(json.dumps({'exists': True, 'broken': True}))",
  '    sys.exit(0)',
  'root = os.path.dirname(os.path.dirname(os.path.abspath(p)))',
  'def absp(rel):',
  '    return rel if os.path.isabs(rel) else os.path.normpath(os.path.join(root, rel))',
  'print(json.dumps({',
  "    'exists': True,",
  "    'db': absp(str(c.get('db'))),",
  "    'label': str(c.get('label') or ''),",
  "    'exec': absp(str(c.get('exec'))) if c.get('exec') else '',",
  "    'root': root,",
  '}))',
].join('\n')

/** 子进程取数的统一形态：cli=起不来（CLI 不可用态）；fail=退出非 0/解析失败（数据缺失态） */
type Fetch<T> = { kind: 'ok'; data: T } | { kind: 'cli' } | { kind: 'fail' }

/** 跑一个只读命令拿 JSON：起不来/超时/非 0/解析失败全部静默归类（不抛不弹） */
async function runJson<T>(
  $: Engine,
  argv: readonly string[],
  parse: (stdout: string) => T | undefined,
): Promise<Fetch<T>> {
  const ran = await $.process.run(argv, { timeoutMs: FETCH_TIMEOUT_MS }).catch(() => undefined)
  if (ran === undefined) return { kind: 'cli' }
  if (ran.exitCode !== 0) return { kind: 'fail' }
  const data = parse(ran.stdout)
  return data === undefined ? { kind: 'fail' } : { kind: 'ok', data }
}

/** config 解析（python+pyyaml 子进程；python 缺失/超时/解析失败 → broken，绝不误判为未初始化） */
async function parseConfigOf($: Engine, cwd: string): Promise<ParsedConfig> {
  const py = await resolvePython($)
  if (py === null) return { kind: 'broken' } // python 全缺 → 配置态不可判,归 broken
  const res = await runJson($, [py, '-c', PARSE_CONFIG, `${cwd}/.autotest-loop/config.yaml`], parseConfigOut)
  return res.kind === 'ok' ? res.data : { kind: 'broken' }
}

async function fetchHistory($: Engine, db: string): Promise<Fetch<HistoryBuild[]>> {
  return runJson($, ['nexusops-autotest-loop-cli', 'history', '--db', db, '--format', 'json'], historyBuildsOf)
}

/** label 作 argv 位置参数前的防护：`-` 前导会被 CLI 当 flag（质量门 P2）；不合法走数据缺失降级 */
function labelSafe(label: string): boolean {
  return label !== '' && !label.startsWith('-')
}

async function fetchShow($: Engine, db: string, label: string): Promise<Fetch<ShowData>> {
  if (!labelSafe(label)) return { kind: 'fail' }
  return runJson(
    $,
    ['nexusops-autotest-loop-cli', 'show', label, '--db', db, '--format', 'json', '--no-method'],
    parseShowJson,
  )
}

async function fetchDiff($: Engine, db: string, older: string, newer: string): Promise<Fetch<DiffData>> {
  if (!labelSafe(older) || !labelSafe(newer)) return { kind: 'fail' }
  return runJson($, ['nexusops-autotest-loop-cli', 'diff', older, newer, '--db', db, '--format', 'json'], parseDiffJson)
}

/** rounds/ 归档轮点（§8.4-7：文件名归 label、mtime 为轮点时间、stat 失败回退文件名日期 00:00；
 *  suggest 不产轮点；坏文件跳过不虚构），classes[] 随行供形态 A 对比模块内计算 */
async function readArchives($: Engine, root: string): Promise<{ point: RoundPoint; classes: ShowClass[] }[]> {
  const dir = `${root}/.autotest-loop/rounds`
  const entries = await $.fs.list(dir).catch(() => undefined)
  if (entries === undefined) return []
  const out: { point: RoundPoint; classes: ShowClass[] }[] = []
  for (const entry of entries) {
    if (entry.kind !== 'file') continue
    const file = archiveFileOf(entry.name)
    if (file === undefined || file.kind !== 'analyze') continue
    const path = `${dir}/${entry.name}`
    const text = await $.fs.read(path).catch(() => undefined)
    if (text === undefined) continue
    const stat = await $.fs.stat(path).catch(() => undefined)
    const fallbackAt = Date.parse(`${file.date}T00:00:00`)
    const at = stat?.mtimeMs ?? (Number.isNaN(fallbackAt) ? 0 : fallbackAt)
    const point = archiveRoundOf(text, at, file.label)
    if (point === undefined) continue
    let classes: ShowClass[] = []
    try {
      const parsed = JSON.parse(text) as { classes?: ShowClass[] }
      if (Array.isArray(parsed.classes)) classes = parsed.classes
    } catch {
      // classes 解析失败只影响形态 A 对比，轮点已还原
    }
    out.push({ point, classes })
  }
  return out
}

/** 既有完整报告指路（只指路不代开；不存在则不显示） */
async function reportDirOf($: Engine, root: string, label: string): Promise<string | undefined> {
  const rel = `.autotest-loop/report/${label}`
  const exists = await $.fs.exists(`${root}/${rel}`).catch(() => false)
  return exists ? rel : undefined
}

/** 对比区装配（§8.4-1）：形态 B 两轮在库 → 实时只读 diff（失败回退模块内计算，两轮
 *  show 已在手）；形态 A 基线只在归档 → 模块内纯计算；无上轮 → 暂无可对比 */
async function comparisonOf(
  $: Engine,
  db: string,
  latest: RoundPoint,
  prev: RoundPoint | undefined,
  shows: ReadonlyMap<string, ShowData>,
  archives: readonly { point: RoundPoint; classes: ShowClass[] }[],
): Promise<{ comparison?: ComparisonView; note?: string }> {
  if (prev === undefined) return { note: '对比：暂无可对比的第二轮数据' }
  if (prev.source === '归档') {
    const arch = archives.find(a => a.point.label === prev.label && a.point.at === prev.at)
    const cur = shows.get(latest.label)
    if (arch === undefined || cur === undefined) return { note: '对比：对比缺失' }
    const rows = comparisonRowsOf(arch.classes, cur.classes)
    const overall = overallLineOf(prev, latest)
    return {
      comparison: {
        a: prev,
        b: latest,
        overall,
        rows,
        note:
          overall === undefined
            ? `基线轮为${prev.snapshotNote ?? 'top-N 快照'}缺全局数字 · 类级对比仅两轮快照交集口径`
            : undefined,
      },
    }
  }
  if (prev.label !== latest.label) {
    const res = await fetchDiff($, db, prev.label, latest.label)
    if (res.kind === 'ok') {
      const d = res.data
      let a = prev
      let b = latest
      if (typeof d.summary?.baseRate === 'number') a = { ...a, rate: d.summary.baseRate }
      if (typeof d.summary?.newRate === 'number') b = { ...b, rate: d.summary.newRate }
      return {
        comparison: {
          a,
          b,
          overall: overallLineOf(a, b),
          rows: diffRowsOf(d.classes ?? []),
        },
      }
    }
    const baseShow = shows.get(prev.label)
    const curShow = shows.get(latest.label)
    if (baseShow !== undefined && curShow !== undefined) {
      return {
        comparison: {
          a: prev,
          b: latest,
          overall: overallLineOf(prev, latest),
          rows: comparisonRowsOf(baseShow.classes, curShow.classes),
        },
      }
    }
    return { note: '对比：对比缺失' }
  }
  // 同 label 多 build：diff 按标签定位无法消歧，也不重取历史 show——如实缺失
  return { note: '对比：对比缺失' }
}

// ————————————————————————————————————————————————
// 视图状态（模块级：refresh 填、ui.render 读；阅读态跨刷新保留，会话内有效）
// ————————————————————————————————————————————————

let view: CockpitView | undefined
let paneOpen = false
let refreshing = false
let pending: Timer | undefined
const expandedClasses = new Set<string>()
const gapExpanded = new Set<string>()
const gapPage = new Map<string, number>()

let panelEnabled = true
let intervalMs = DEFAULT_INTERVAL_S * 1000

/** userConfig 开关（/config 面板声明，register(on, options) 进程内读，缺省开） */
export function isEnabled(options: PluginOptions | undefined): boolean {
  return (options?.JACOCO_LOOP_PANEL_ENABLED ?? true) !== false
}

/** 刷新周期（s）：非法值回落默认，钳在 30–3600 */
export function intervalOf(options: PluginOptions | undefined): number {
  const raw = options?.JACOCO_LOOP_PANEL_INTERVAL_SECONDS
  const n = typeof raw === 'number' ? raw : Number(raw)
  if (!Number.isFinite(n) || n <= 0) return DEFAULT_INTERVAL_S
  return Math.min(MAX_INTERVAL_S, Math.max(MIN_INTERVAL_S, Math.round(n)))
}

export function applyOptions(options: PluginOptions | undefined): void {
  panelEnabled = isEnabled(options)
  intervalMs = intervalOf(options) * 1000
}

/** 安排一次延迟刷新，覆盖上一次未触发的（去抖收敛；§8.7 并发护栏的落地路径） */
function scheduleRefresh($: Engine, delayMs: number): void {
  pending?.cancel()
  pending = $.clock.after(delayMs, () => {
    pending = undefined
    void refresh($)
  })
}

/** 刷新入口：面板关着零子进程（周期 timer 常驻的 gate）；刷新中只安排去抖重刷 */
async function refresh($: Engine): Promise<void> {
  if (!paneOpen) return
  if (refreshing) {
    scheduleRefresh($, REFRESH_DELAY_MS)
    return
  }
  refreshing = true
  try {
    await assemble($)
  } catch {
    // 全失败静默：保住上一已知 view，不弹错不清屏（§8.8）
  } finally {
    refreshing = false
  }
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话（claude -p 等）
  }
}

/** 取数管线（§8.2 命令清单）：config → history → show×label → 归档 → 对比，分区降级 */
async function assemble($: Engine): Promise<void> {
  const cwd = await $.session.cwd().catch(() => undefined)
  if (cwd === undefined) return
  const cfg = await parseConfigOf($, cwd)
  if (cfg.kind === 'missing') {
    view = { state: 'uninitialized', root: cwd, labels: [], checkedAt: Date.now() }
    return
  }
  if (cfg.kind === 'broken') {
    view = { state: 'configBroken', root: cwd, labels: [], checkedAt: Date.now() }
    return
  }
  const root = cfg.root
  const hist = await fetchHistory($, cfg.db)
  if (hist.kind === 'cli') {
    view = { state: 'cliMissing', root, labels: [], checkedAt: Date.now() }
    return
  }
  if (hist.kind === 'fail') {
    // history 失败：保持上一已知 view + 数据时间，标注缺失（§8.8）
    const base = view !== undefined && view.state === 'ready' ? view : undefined
    const hasData = (base?.labels.length ?? 0) > 0
    view = {
      state: 'ready',
      root,
      labels: base?.labels ?? [],
      dataAt: base?.dataAt,
      checkedAt: Date.now(),
      note: hasData ? '数据缺失 · 保留数据时间' : '取数失败 · 若尚未入库先跑 store（cli-from-config.sh store）',
    }
    return
  }
  const builds = hist.data
  if (builds.length === 0) {
    view = {
      state: 'ready',
      root,
      labels: [],
      checkedAt: Date.now(),
      note: '库内还没有入库轮 · 先跑 store（cli-from-config.sh store）',
    }
    return
  }
  const archives = await readArchives($, root)
  const order = labelOrderOf(builds)
  const shown = order.slice(0, SHOW_LABEL_LIMIT)
  const extra = order.length - shown.length
  const shows = new Map<string, ShowData>()
  for (const label of shown) {
    const res = await fetchShow($, cfg.db, label)
    if (res.kind === 'ok') shows.set(label, res.data)
  }
  const points = roundPointsOf(
    archives.map(a => a.point),
    builds.map(buildPointOf),
  )
  const dataAt = builds
    .map(b => b.storedAtIso)
    .filter((iso): iso is string => typeof iso === 'string')
    .sort()
    .at(-1)
  const labels: LabelView[] = []
  for (const label of shown) {
    const build = builds.filter(b => b.label === label).sort((a, b) => a.storedAt - b.storedAt).at(-1)
    if (build === undefined) continue
    const latest = buildPointOf(build)
    const series = seriesOf(label, points)
    const prev = prevOf(series, latest)
    const show = shows.get(label)
    const old = view !== undefined && view.state === 'ready' ? view.labels.find(l => l.label === label) : undefined
    const rows = show !== undefined ? gapRowsOf(show.classes) : undefined
    const gap: GapView =
      rows !== undefined
        ? { rows, total: rows.length, excludedMismatch: show?.summary.excludedMismatch }
        : { rows: old?.gap.rows ?? [], total: old?.gap.total ?? 0, stale: true }
    const reportDir = await reportDirOf($, root, label)
    const cmp = await comparisonOf($, cfg.db, latest, prev, shows, archives)
    labels.push({
      label,
      series,
      latest,
      prev,
      mismatch: build.mismatch ?? show?.summary.mismatch ?? 0,
      gap,
      reportDir,
      comparison: cmp.comparison,
      noComparison: cmp.note,
    })
  }
  view = {
    state: 'ready',
    root,
    labels,
    dataAt,
    checkedAt: Date.now(),
    extraLabels: extra > 0 ? extra : undefined,
  }
}

// —— 阅读性交互（展开/折叠/翻页——只读红线允许的全部交互；$ 传模块顶层函数）——

function toggleClass($: Engine, label: string, cls: string): void {
  const key = `${label}::${cls}`
  if (expandedClasses.has(key)) expandedClasses.delete(key)
  else expandedClasses.add(key)
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

function toggleGapAll($: Engine, label: string): void {
  if (gapExpanded.has(label)) {
    gapExpanded.delete(label)
    gapPage.delete(label)
  } else {
    gapExpanded.add(label)
  }
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

function pageGap($: Engine, label: string, dir: -1 | 1): void {
  gapPage.set(label, Math.max(0, (gapPage.get(label) ?? 0) + dir))
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

// ————————————————————————————————————————————————
// register：session.start 装配周期 timer 与命令；command.run 开面板；
// tool.call(Bash) 后置观察联动刷新；ui.render 画面板四区两态
// ————————————————————————————————————————————————

export function register(on: On, options: PluginOptions | undefined) {
  applyOptions(options)

  on('session.start', async ($, e, next) => {
    if (panelEnabled) {
      // 周期 timer 常驻，refresh 首行 paneOpen gate（面板关着零子进程，无动态起停泄漏）
      $.clock.every(intervalMs, () => void refresh($))
      // 命令注册放最后：名字撞车抛错不影响上面的装配（§8.1）；注册失败静默（fail-open，
      // 面板不开、周期 timer 照常，三 skill 不受影响）
      try {
        await $.command.register({ name: PANE_ID, description: '覆盖率驾驶舱（只读面板）', immediate: true })
      } catch {
        // 注册失败静默
      }
    }
    return next(e)
  })

  // 打开面板：已开再敲 = 幂等重开（ui.open 对已开 id 仅改标题）+ 重刷（overview AC4）
  on('command.run', { command: PANE_ID }, async $ => {
    try {
      await $.ui.open({ id: PANE_ID, title: '覆盖率驾驶舱', focus: true, closeOnEscape: true })
      paneOpen = true
    } catch {
      paneOpen = false
      return {}
    }
    void refresh($)
    return {}
  })

  on('ui.close', async ($, e, next) => {
    if (e.id === PANE_ID) paneOpen = false
    return next(e)
  })

  // 唯一事件 hook：后置观察——next(e) 在前、处理在后、.catch fail-open（绝不挡 Bash 执行）
  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const result = await next(e)
    if (isCoverageStore(e.command)) scheduleRefresh($, REFRESH_DELAY_MS)
    return result
  }).catch(async (_$, _e, next) => {
    return next(_e)
  })

  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    if (e.requestId !== PANE_ID) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const v = view
    const divider = () =>
      Text({ children: ['─'.repeat(Math.max(8, Math.min(e.props.bodyColumns - 2, 48)))], dimColor: true })
    const header = [
      Box({
        flexDirection: 'row',
        columnGap: 2,
        children: [
          Text({ children: ['覆盖率驾驶舱'], bold: true }),
          ...(v !== undefined ? [Text({ children: [`· ${nameOf(v.root)}`], bold: true })] : []),
        ],
      }),
      Text({
        children: [
          `数据：${v?.dataAt !== undefined ? (isoStampOf(v.dataAt) ?? v.dataAt) : '—'} · 刷新于 ${v !== undefined ? clockOf(v.checkedAt) : '—'}`,
        ],
        dimColor: true,
      }),
    ]

    // 首刷未完成
    if (v === undefined) {
      return Box({
        flexDirection: 'column',
        children: [...header, Text({ children: [' '] }), Text({ children: ['正在读取覆盖率数据…'], dimColor: true })],
      })
    }

    // —— 替代态：未初始化引导（整板仅指引，不代跑、无空表格）——
    if (v.state === 'uninitialized') {
      return Box({
        flexDirection: 'column',
        children: [
          ...header,
          Text({ children: [' '] }),
          Text({ children: ['本仓还没有初始化覆盖率补测（缺 .autotest-loop/config.yaml）。'] }),
          Text({ children: ['初始化：按 jacoco-autotest-loop skill 的 scripts/init-autotest-loop.sh 用法在仓根执行（面板只读，不代跑）。'] }),
          Text({ children: ['入库示例：bash skills/jacoco-autotest-loop/scripts/cli-from-config.sh store'], dimColor: true }),
          Text({ children: ['入库后此处呈现覆盖态势、趋势、缺口明细与轮次对比。'], dimColor: true }),
        ],
      })
    }

    // —— 替代态：配置损坏 / CLI 不可用（区别于引导态，全区块缺失）——
    if (v.state === 'configBroken') {
      return Box({
        flexDirection: 'column',
        children: [
          ...header,
          Text({ children: [' '] }),
          Text({
            children: ['工作区配置解析失败 · 检查 .autotest-loop/config.yaml 与 python3/pyyaml（非未初始化，勿重跑 init）'],
            color: 'yellow',
          }),
        ],
      })
    }
    if (v.state === 'cliMissing') {
      return Box({
        flexDirection: 'column',
        children: [
          ...header,
          Text({ children: [' '] }),
          Text({ children: ['覆盖率工具不可用 · 检查 autotest 插件安装（nexusops-autotest-loop-cli）'], color: 'red' }),
        ],
      })
    }

    // —— ready：四区（总览/趋势/缺口明细/对比）——
    const overviewRows = v.labels.flatMap(lv => {
      const parts = overviewPartsOf(lv)
      const pp = parts.pp
      return [
        Box({
          flexDirection: 'row',
          columnGap: 2,
          children: [
            Text({ children: [parts.label], bold: true }),
            Text({ children: [pctOf(parts.rate)] }),
            ...(pp !== undefined ? [Text({ children: [ppTextOf(pp)], color: pp >= 0 ? 'green' : 'red' })] : []),
            ...(parts.mismatch > 0 ? [Text({ children: [`⚠失配 ${parts.mismatch}`], color: 'yellow' })] : []),
          ],
        }),
        Text({ children: [parts.line2], dimColor: true }),
      ]
    })

    // 趋势：每序列一段（形态 A 归档聚合+当前库值；形态 B 多 label 同序列）；
    // 序列按基名去重——同序列只画一段，永不跨序列混画（trend AC2）
    const trendRows = v.labels.flatMap((lv, i) => {
      const base = seriesBaseOf(lv.label)
      if (v.labels.findIndex(x => seriesBaseOf(x.label) === base) !== i) return []
      const { lines, total } = roundLinesOf(lv.series)
      const memberLabels = [...new Set(lv.series.map(p => p.label))]
      return [
        Box({
          flexDirection: 'row',
          columnGap: 2,
          children: [
            Text({ children: [`▸ ${base}`], bold: true }),
            ...(base !== lv.label || memberLabels.length > 1
              ? [Text({ children: [`label：${memberLabels.join('、')}`], dimColor: true })]
              : []),
          ],
        }),
        Text({ children: [sequenceLineOf(lv.series)], dimColor: true }),
        ...lines.map(l => Text({ children: [l], dimColor: true })),
        ...(total > ROUND_DETAIL_LIMIT
          ? [Text({ children: [`共 ${total} 轮 · 更多轮次: nexusops-autotest-loop-cli history`], dimColor: true })]
          : []),
        Text({ children: [' '] }),
      ]
    })

    // 缺口明细（核心报表）：降序类清单 + 阅读性展开（行段下钻）+ 配额控件（不静默截断）
    const gapRows = v.labels.flatMap(lv => {
      const { rows, total, stale } = lv.gap
      const expanded = gapExpanded.has(lv.label)
      const pages = Math.max(1, Math.ceil(total / GAP_PAGE_SIZE))
      const page = Math.min(gapPage.get(lv.label) ?? 0, pages - 1)
      const visible = expanded
        ? rows.slice(page * GAP_PAGE_SIZE, (page + 1) * GAP_PAGE_SIZE)
        : rows.slice(0, GAP_HEAD_COUNT)
      return [
        Box({
          flexDirection: 'row',
          columnGap: 2,
          children: [
            Text({ children: [`▸ ${lv.label}`], bold: true }),
            Text({
              children: [
                `按未覆盖行数降序 · ${expanded ? `第 ${page + 1}/${pages} 页` : `头部 ${Math.min(GAP_HEAD_COUNT, total)} / ${total} 类`}`,
              ],
              dimColor: true,
            }),
            ...(lv.reportDir !== undefined
              ? [Text({ children: [`完整报告: ${lv.reportDir}/`], dimColor: true })]
              : []),
          ],
        }),
        ...(stale === true
          ? [Text({ children: ['缺口明细：数据缺失（保留数据时间）'], color: 'yellow' })]
          : []),
        ...visible.flatMap(row => {
          const open = expandedClasses.has(`${lv.label}::${row.class}`)
          return [
            Button({
              key: `gap:${lv.label}:${row.class}`,
              label: `${open ? '▾' : '▸'} ${gapClassLineOf(row)}`,
              plain: true,
              onPress: () => toggleClass($, lv.label, row.class),
            }),
            ...(open
              ? [
                  ...row.segments.map(s => Text({ children: [`    ${gapSegmentLineOf(s)}`], dimColor: true })),
                  ...(row.segmentCount > row.segments.length
                    ? [
                        Text({
                          children: [
                            `    还有 ${row.segmentCount - row.segments.length} 段 · 完整明细见 ${lv.reportDir ?? '.autotest-loop/report/'} 下的完整报告`,
                          ],
                          dimColor: true,
                        }),
                      ]
                    : []),
                ]
              : []),
          ]
        }),
        ...(total > GAP_HEAD_COUNT || expanded
          ? [
              Box({
                flexDirection: 'row',
                columnGap: 1,
                children: [
                  ...(expanded && pages > 1
                    ? [
                        Button({
                          key: `gap-prev:${lv.label}`,
                          label: '上一页',
                          plain: true,
                          dimColor: page === 0,
                          onPress: () => pageGap($, lv.label, -1),
                        }),
                        Button({
                          key: `gap-next:${lv.label}`,
                          label: '下一页',
                          plain: true,
                          dimColor: page >= pages - 1,
                          onPress: () => pageGap($, lv.label, 1),
                        }),
                      ]
                    : []),
                  Button({
                    key: `gap-all:${lv.label}`,
                    label: expanded ? '收起明细' : `展开全部 ${total} 类`,
                    plain: true,
                    onPress: () => toggleGapAll($, lv.label),
                  }),
                ],
              }),
            ]
          : []),
        Text({ children: [' '] }),
      ]
    })

    // 对比区：同序列最近两轮自动配对（无选择器）；无对比数据如实说明
    const compareRows = v.labels.flatMap(lv => {
      const head = Text({ children: [`▸ ${lv.label}`], bold: true })
      if (lv.noComparison !== undefined || lv.comparison === undefined) {
        return [
          head,
          Text({ children: [lv.noComparison ?? '对比：对比缺失'], dimColor: true }),
          Text({ children: [' '] }),
        ]
      }
      const cv = lv.comparison
      const improved = cv.rows
        .filter(r => r.kind === 'improved')
        .sort((a, b) => rowDelta(b) - rowDelta(a))
        .slice(0, COMPARE_HEAD_COUNT)
      const worsened = cv.rows
        .filter(r => r.kind === 'worsened')
        .sort((a, b) => rowDelta(a) - rowDelta(b))
        .slice(0, COMPARE_HEAD_COUNT)
      return [
        head,
        Text({ children: [`对比（${stampOf(cv.a.at)} → ${stampOf(cv.b.at)}）`], dimColor: true }),
        ...(cv.overall !== undefined
          ? [Text({ children: [cv.overall] })]
          : [Text({ children: ['整体涨跌 —'], color: 'yellow' })]),
        Text({ children: [`类 ${cv.a.classes ?? '—'} → ${cv.b.classes ?? '—'}`] }),
        Text({ children: [compareCountLineOf(cv.rows)] }),
        ...improved.map(r => Text({ children: [compareRowLineOf(r)], color: 'green' })),
        ...worsened.map(r => Text({ children: [compareRowLineOf(r)], color: 'red' })),
        ...(cv.note !== undefined ? [Text({ children: [cv.note], dimColor: true })] : []),
        Text({ children: [' '] }),
      ]
    })

    return Box({
      flexDirection: 'column',
      children: [
        ...header,
        ...(v.note !== undefined ? [Text({ children: [v.note], color: 'yellow' })] : []),
        Text({ children: [' '] }),
        Text({ children: ['总览（按 label 分组全列 · 最近活动倒序）'], bold: true }),
        ...(v.labels.length === 0 ? [Text({ children: ['（暂无 label 数据）'], dimColor: true })] : overviewRows),
        ...(v.labels.some(l => l.mismatch > 0)
          ? [
              Text({
                children: ['⚠ 失配口径：标⚠的类源码与采集时不一致，行级对照不可尽信；已排除失配类不计入统计分母'],
                dimColor: true,
              }),
            ]
          : []),
        ...(v.extraLabels !== undefined
          ? [Text({ children: [`其余 ${v.extraLabels} 个 label 未展开明细（show 上限 ${SHOW_LABEL_LIMIT}）`], dimColor: true })]
          : []),
        Text({ children: [' '] }),
        divider(),
        Text({ children: [' '] }),
        Text({ children: ['趋势（每序列一条 · 不跨序列混画）'], bold: true }),
        ...(trendRows.length === 0 ? [Text({ children: ['趋势：数据缺失 · 保留数据时间'], dimColor: true })] : trendRows),
        divider(),
        Text({ children: [' '] }),
        Text({ children: ['缺口明细（核心报表 · 未覆盖行数降序）'], bold: true }),
        ...(gapRows.length === 0
          ? [Text({ children: ['缺口明细：数据缺失（保留数据时间）'], dimColor: true })]
          : gapRows),
        divider(),
        Text({ children: [' '] }),
        Text({ children: ['对比（同序列最近两轮自动配对）'], bold: true }),
        ...(compareRows.length === 0
          ? [Text({ children: ['对比：暂无可对比的第二轮数据'], dimColor: true })]
          : compareRows),
      ],
    })
  })
}
