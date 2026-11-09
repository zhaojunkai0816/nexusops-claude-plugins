import type { On, PluginOptions } from 'claude-code'
import { describe, expect, mock, test, tier } from 'claude-code/testing'

import {
  DEFAULT_INTERVAL_S,
  DEDUP_WINDOW_MS,
  GAP_HEAD_COUNT,
  GAP_PAGE_SIZE,
  REFRESH_DELAY_MS,
  SHOW_LABEL_LIMIT,
  archiveFileOf,
  archiveRoundOf,
  buildPointOf,
  compareCountLineOf,
  compareLinesOf,
  comparisonRowsOf,
  diffRowsOf,
  deltaPpOf,
  gapClassLineOf,
  gapRowsOf,
  historyBuildsOf,
  intervalOf,
  isCoverageStore,
  isEnabled,
  isoStampOf,
  labelOrderOf,
  overallLineOf,
  parseConfigOut,
  parseDiffJson,
  parseShowJson,
  pctOf,
  ppPlainOf,
  ppTextOf,
  prevOf,
  rateOf,
  roundPointsOf,
  segmentsOf,
  seriesBaseOf,
  seriesOf,
  sequenceLineOf,
  type DiffClass,
  type HistoryBuild,
  type RoundPoint,
  type ShowClass,
} from '../hooks/register'

tier('user')

/** 冲刷 fire-and-forget 异步链（command.run 里的 void refresh 等） */
const flush = async () => {
  for (let i = 0; i < 5; i++) await new Promise<void>(resolve => setTimeout(resolve, 0))
}

const ok = (stdout: string) => ({ value: { exitCode: 0, stdout, stderr: '' } })
const fail = () => ({ value: { exitCode: 1, stdout: '', stderr: '' } })

/** 面板渲染入参（形状同官方样例的 PANE fixture；plugin 字段缺了 mount 直接 TypeError） */
const PANE = {
  plugin: 'autotest',
  component: 'Pane',
  surface: 'terminal',
  requestId: 'jacoco-loop',
  viewport: { columns: 160, rows: 40 },
  props: {
    title: '覆盖率驾驶舱',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work' }
const RUN = {
  command: 'jacoco-loop',
  args: '',
  origin: { kind: 'composer' as const },
  presentation: { isFullscreen: true, columns: 160 },
}

/** 渲染树的可见文本（形状同官方 diff mod 测试的 textOf） */
function textOf(tree: unknown): string {
  if (typeof tree === 'string' || typeof tree === 'number') return String(tree)
  if (Array.isArray(tree)) return tree.map(textOf).join('')
  if (typeof tree !== 'object' || !tree) return ''
  const props: unknown = Reflect.get(tree, 'props')
  const lead = (prop: string) => {
    const v = typeof props === 'object' && props ? Reflect.get(props, prop) : undefined
    return typeof v === 'string' ? v : ''
  }
  return `${lead('label')}${lead('source')}${textOf(Reflect.get(tree, 'children') ?? [])}`
}

// —— 取数 fixture 构造 ——

/** 固定时间基点（只用于相对次序与去重窗口，不断言本地时刻文案） */
const T0 = Date.UTC(2026, 9, 22, 7, 46, 0)

const build = (
  label: string,
  storedAt: number,
  covered: number,
  missed: number,
  classes: number,
  mismatch = 0,
): HistoryBuild => ({
  label,
  storedAt,
  storedAtIso: new Date(storedAt).toISOString(),
  classes,
  mismatch,
  linesCovered: covered,
  linesMissed: missed,
})

const showClass = (cls: string, covered: number[], missed: number[], noMatch = false): ShowClass => ({
  class: cls,
  classId: `${cls}#id`,
  noMatch,
  linesCovered: covered,
  linesMissed: missed,
  totalLines: covered.length + missed.length,
  lineRate: covered.length / (covered.length + missed.length),
})

const showJson = (classes: ShowClass[]) =>
  JSON.stringify({
    summary: { classes: classes.length, mismatch: 0, excludedMismatch: 0, linesCovered: 1, linesMissed: 1 },
    classes,
  })

/** 每个 test 独享一份可变取数桩状态（闭包开关切换应答，坑：on() 首调后不可再注册） */
type Fixture = {
  config: 'ok' | 'missing' | 'broken' | 'pymissing'
  history: 'ok' | 'empty' | 'fail' | 'climissing'
  builds: HistoryBuild[]
  /** label → show JSON；缺该 label = show 失败 */
  shows: Record<string, string>
  diff: { a: string; b: string; body: string } | 'fail' | 'climissing'
  rounds: { name: string; text: string; mtimeMs: number }[]
  /** 存在 report/<label> 的 label 集合 */
  reportDirs: string[]
  /** ui.open 应答：fail = 拒开（command.run 守护路径） */
  uiOpen: 'ok' | 'fail'
}

const fixture = (over: Partial<Fixture> = {}): Fixture => ({
  config: 'ok',
  history: 'ok',
  builds: [],
  shows: {},
  diff: 'fail',
  rounds: [],
  reportDirs: [],
  uiOpen: 'ok',
  ...over,
})

/** 接一个模拟会话：fs/process/ui/command 全打桩，返回记录器（桩注册在首调 $ 之前） */
function wire(on: On, fx: Fixture) {
  const runs: string[][] = []
  const fsWrites: string[] = []
  const paneOpens: { id: string; focus?: boolean }[] = []
  const invalidates: string[] = []
  const root = '/work'
  const roundsDir = `${root}/.autotest-loop/rounds`
  const roundAt = (path: string) => fx.rounds.find(r => path === `${roundsDir}/${r.name}`)

  on('session.start', (_$, e) => ({ cwd: e.cwd }))
  on('session.cwd', () => ({ value: '/work' })) // refresh 第一步 $.session.cwd() 的底层应答
  on('tool.call', () => ({ result: 'ran' }))
  on('command.register', () => ({ value: undefined }))
  on('command.run', () => ({ text: '' }))
  on('ui.open', (_$, e) => {
    if (fx.uiOpen === 'fail') throw new Error('open refused')
    paneOpens.push({ id: e.id, focus: e.focus })
    return { value: { isPlaced: true } }
  })
  on('ui.close', () => ({ value: undefined }))
  on('ui.invalidate', () => ({ value: undefined }))
  on('fs.list', (_$, e) => ({
    value:
      e.path === roundsDir
        ? fx.rounds.map(r => ({ name: r.name, kind: 'file' as const, size: 16, isLink: false }))
        : [],
  }))
  on('fs.read', (_$, e) => {
    const hit = roundAt(e.path)
    if (hit === undefined) throw new Error(`enoent: ${e.path}`)
    return { value: hit.text }
  })
  on('fs.stat', (_$, e) => {
    const hit = roundAt(e.path)
    return { value: { kind: 'file' as const, size: 16, mtimeMs: hit?.mtimeMs ?? 0, isLink: false } }
  })
  on('fs.exists', (_$, e) => ({
    value: fx.reportDirs.some(l => e.path === `${root}/.autotest-loop/report/${l}`),
  }))
  on('fs.write', (_$, e) => {
    fsWrites.push(e.path)
    return { value: undefined }
  })
  on('process.run', async (_$, e) => {
    const [program, sub] = e.argv
    if (String(sub) === '--version') {
      // 解释器探测桩:仅 python3 应答可用;pymissing 场景全缺 → resolvePython 落 null(探测不记入 runs)
      const available = program === 'python3' && fx.config !== 'pymissing'
      return { value: { exitCode: available ? 0 : 1, stdout: '', stderr: '' } }
    }
    runs.push([...e.argv])
    if (program === 'python3') {
      // pymissing 模拟解释器起不来:resolvePython 可能已缓存可用(进程级缓存),真 spawn 失败仍归 broken
      if (fx.config === 'pymissing') throw new Error('spawn python3: not found')
      if (fx.config === 'missing') return ok('{"exists":false}')
      if (fx.config === 'broken') return ok('{"exists":true,"broken":true}')
      return ok(
        JSON.stringify({
          exists: true,
          db: `${root}/.autotest-loop/coverage.db`,
          label: 'autotest-r1',
          exec: `${root}/build/jacoco.exec`,
          root,
        }),
      )
    }
    if (program === 'nexusops-autotest-loop-cli' && sub === 'history') {
      if (fx.history === 'climissing') throw new Error('spawn nexusops-autotest-loop-cli: not found')
      if (fx.history === 'fail') return fail()
      if (fx.history === 'empty') return ok('{"builds":[],"total":0}')
      return ok(JSON.stringify({ builds: fx.builds, total: fx.builds.length }))
    }
    if (program === 'nexusops-autotest-loop-cli' && sub === 'show') {
      const body = fx.shows[String(e.argv[2] ?? '')]
      return body !== undefined ? ok(body) : fail()
    }
    if (program === 'nexusops-autotest-loop-cli' && sub === 'diff') {
      const a = String(e.argv[2] ?? '')
      const b = String(e.argv[3] ?? '')
      if (fx.diff === 'climissing') throw new Error('spawn nexusops-autotest-loop-cli: not found')
      if (fx.diff !== 'fail' && fx.diff.a === a && fx.diff.b === b) return ok(fx.diff.body)
      return fail()
    }
    return fail()
  })
  return { runs, fsWrites, paneOpens, invalidates }
}

// ————————————————————————————————————————————————
// 纯函数测试（无桩）
// ————————————————————————————————————————————————

describe('纯函数：序列归组与轮点', () => {
  test('seriesBaseOf：日期后缀剥尾归组；-r<N> 系列名不归组；不合约定拆序列（归口 2 三样例）', () => {
    expect(seriesBaseOf('autotest-20261022')).toBe('autotest')
    expect(seriesBaseOf('autotest-r1-20261022')).toBe('autotest-r1')
    expect(seriesBaseOf('autotest-2026-10-22')).toBe('autotest')
    expect(seriesBaseOf('autotest-r1')).toBe('autotest-r1') // 数字后缀不归组
    expect(seriesBaseOf('unit-merged')).toBe('unit-merged')
    expect(seriesBaseOf('20261022')).toBe('20261022') // 整名即日期：不剥出空基名
    expect(seriesBaseOf('-20261022')).toBe('-20261022') // 前导 -：剥出空基名同样回退 label 本身
  })

  test('archiveFileOf：合式解析（贪婪中段兼容含连字符 label）；suggest 识别；不合式 undefined', () => {
    expect(archiveFileOf('2026-10-21-autotest-r1-analyze.json')).toEqual({
      date: '2026-10-21',
      label: 'autotest-r1',
      kind: 'analyze',
    })
    expect(archiveFileOf('2026-10-21-a-suggest.json')).toEqual({
      date: '2026-10-21',
      label: 'a',
      kind: 'suggest',
    })
    expect(archiveFileOf('random.json')).toBe(undefined)
    expect(archiveFileOf('20261021-autotest-analyze.json')).toBe(undefined) // 日期不合式
  })

  test('archiveRoundOf：全量快照求和还原；top-N 快照缺数+标注（类数取 analyzed）；坏 JSON undefined', () => {
    const full = JSON.stringify({
      summary: { top: 9999, analyzed: 3 },
      classes: [
        showClass('a.A', [1, 2], [10, 11, 12]),
        showClass('a.B', [1], [10, 11]),
        showClass('a.C', [1, 2, 3], []),
      ],
    })
    expect(archiveRoundOf(full, 1000, 'autotest-r1')).toEqual({
      label: 'autotest-r1',
      source: '归档',
      at: 1000,
      covered: 6,
      missed: 5,
      rate: 6 / 11,
      classes: 3,
    })
    const topN = JSON.stringify({
      summary: { top: 10, analyzed: 158 },
      classes: [showClass('a.A', [1], [2])],
    })
    expect(archiveRoundOf(topN, 2000, 'autotest-r1')).toEqual({
      label: 'autotest-r1',
      source: '归档',
      at: 2000,
      rate: undefined,
      covered: undefined,
      missed: undefined,
      classes: 158,
      mismatch: undefined,
      snapshotNote: 'top-1 快照',
    })
    const noAnalyzed = JSON.stringify({
      summary: { top: 10 },
      classes: [showClass('a.A', [1], [2]), showClass('a.B', [1], [])],
    })
    expect(archiveRoundOf(noAnalyzed, 4000, 'x')).toEqual({
      label: 'x',
      source: '归档',
      at: 4000,
      rate: undefined,
      covered: undefined,
      missed: undefined,
      classes: 2, // 缺 analyzed：类数回退 classes 长度，按快照处理
      mismatch: undefined,
      snapshotNote: 'top-2 快照',
    })
    expect(archiveRoundOf('not json', 3000, 'x')).toBe(undefined)
  })

  test('roundPointsOf：归档+库值合并升序；300s 同轮去重保留「当前」；超窗双点并存', () => {
    const arch = (label: string, at: number): RoundPoint => ({ label, source: '归档', at })
    const cur = (label: string, at: number): RoundPoint => ({ label, source: '当前', at })
    const archives = [arch('autotest-r1', 1_000_000), arch('autotest-r1', 500_000)]
    const builds = [cur('autotest-r1', 1_000_000 + 100_000)] // 100s 后入库：同轮去重
    const merged = roundPointsOf(archives, builds)
    expect(merged.map(p => p.source)).toEqual(['归档', '当前'])
    expect(merged.map(p => p.at)).toEqual([500_000, 1_100_000])
    const far = roundPointsOf([arch('x', 0)], [cur('x', 10 * DEDUP_WINDOW_MS)])
    expect(far.map(p => p.source)).toEqual(['归档', '当前']) // 超窗：数值相同双点如实并存
    const edge = roundPointsOf([arch('y', 1_000_000)], [cur('y', 1_000_000 + DEDUP_WINDOW_MS)])
    expect(edge.map(p => p.source)).toEqual(['当前']) // 恰 300s：仍在窗口内去重（<= 语义钉死）
    const beyond = roundPointsOf([arch('z', 0)], [cur('z', DEDUP_WINDOW_MS + 1)])
    expect(beyond.map(p => p.source)).toEqual(['归档', '当前']) // 差 1ms 超窗：双点并存
  })

  test('labelOrderOf/buildPointOf/prevOf/seriesOf：总览倒序、库值轮点推导、序列内上一点', () => {
    const builds = [
      build('b-20261022', 2000, 2019, 582, 164),
      build('a-20261021', 1000, 1000, 500, 100),
      build('a-20261020', 500, 800, 200, 90),
    ]
    expect(labelOrderOf(builds)).toEqual(['b-20261022', 'a-20261021', 'a-20261020'])
    const point = buildPointOf(builds[0] as HistoryBuild)
    expect(point.rate).toBe(2019 / 2601) // 口径=covered/(covered+missed)，同表达式同浮点
    const points = roundPointsOf([], builds.map(buildPointOf))
    const aSeries = seriesOf('a-20261021', points)
    expect(aSeries.map(p => p.label)).toEqual(['a-20261020', 'a-20261021']) // 不混入 b 序列
    expect(prevOf(aSeries, aSeries[1] as RoundPoint)?.label).toBe('a-20261020')
    expect(prevOf(aSeries, aSeries[0] as RoundPoint)).toBe(undefined) // 首轮无上一点
  })
})

describe('纯函数：缺口清单', () => {
  test('segmentsOf：连续行合并 `[1,2,3,7,8,20]→[1-3][7-8][20]`；按段长降序 top5 截取', () => {
    const segs = segmentsOf([20, 1, 3, 2, 8, 7])
    expect(segs).toEqual([
      { from: 1, to: 3, count: 3 },
      { from: 7, to: 8, count: 2 },
      { from: 20, to: 20, count: 1 },
    ])
    expect(segmentsOf([1, 1, 2, 3])).toEqual([{ from: 1, to: 3, count: 3 }]) // 重复行号合并去重
    const many = segmentsOf(
      [1, 2, 3, 4, 10, 11, 12, 13, 20, 21, 22, 23, 30, 31, 32, 33, 40, 41, 42, 43, 50, 51, 52, 53, 60, 61, 62, 63],
      5,
    )
    expect(many).toHaveLength(5)
    expect(many[0]).toEqual({ from: 1, to: 4, count: 4 })
    expect(many.map(s => s.count)).toEqual([4, 4, 4, 4, 4]) // 同长稳定序
  })

  test('gapRowsOf：missed 降序 → 同数 lineRate 升序 → 全覆盖沉底', () => {
    const rows = gapRowsOf([
      showClass('c-full', [1, 2], []),
      showClass('c-eq-a', [1], [1, 2]), // missed 2 rate 1/3
      showClass('c-30', [1], [1, 2, 3]),
      showClass('c-50', [], [1, 2, 3, 4, 5]),
      showClass('c-eq-b', [], [1, 2]), // missed 2 rate 0
    ])
    expect(rows.map(r => r.class)).toEqual(['c-50', 'c-30', 'c-eq-b', 'c-eq-a', 'c-full'])
    expect(rows[0]?.noMatch).toBe(false)
  })

  test('gapClassLineOf：未覆盖行数 类名 总行数 行覆盖率 [⚠失配]', () => {
    const row = gapRowsOf([showClass('com.x.A', [1], [1, 2, 3], true)])[0]
    expect(gapClassLineOf(row as NonNullable<typeof row>)).toBe('3 行  com.x.A  共 4 行  25.0%  ⚠失配')
  })
})

describe('纯函数：对比归类', () => {
  test('diffRowsOf：unchanged 按 newRate-baseRate 分改善/恶化/持平；added/removed/unreliable 如实归类', () => {
    const rows = diffRowsOf([
      { class: 'a', status: 'unchanged', baseRate: 0.5, newRate: 0.7, delta: 0.2 },
      { class: 'b', status: 'unchanged', baseRate: 0.8, newRate: 0.6, delta: null }, // delta null 不可依赖
      { class: 'c', status: 'unchanged', baseRate: 0.5, newRate: 0.5, delta: 0 },
      { class: 'd', status: 'added', baseRate: null, newRate: 0.4, delta: null },
      { class: 'e', status: 'removed', baseRate: 0.9, newRate: null, delta: null },
      { class: 'f', status: 'unreliable', baseRate: 0.5, newRate: 0.5, delta: null },
    ])
    expect(rows.map(r => r.kind)).toEqual(['improved', 'worsened', 'flat', 'added', 'removed', 'unreliable'])
  })

  test('comparisonRowsOf：FQN 配对改善/恶化/持平；失配不可比；新增/移除归类', () => {
    const base = [
      showClass('a.Up', [1], [1]),
      showClass('a.Down', [1, 2, 3], [1]),
      showClass('a.Flat', [1], [1]),
      showClass('a.Gone', [1], []),
      showClass('a.Mismatch', [1], [1], true),
    ]
    const cur = [
      showClass('a.Up', [1, 2, 3], [1]),
      showClass('a.Down', [1], [1, 2, 3]),
      showClass('a.Flat', [1], [1]),
      showClass('a.New', [1], [1]),
      showClass('a.Mismatch', [1], [1], true),
    ]
    const rows = comparisonRowsOf(base, cur)
    expect(rows.find(r => r.class === 'a.Up')?.kind).toBe('improved')
    expect(rows.find(r => r.class === 'a.Down')?.kind).toBe('worsened')
    expect(rows.find(r => r.class === 'a.Flat')?.kind).toBe('flat')
    expect(rows.find(r => r.class === 'a.Gone')?.kind).toBe('removed')
    expect(rows.find(r => r.class === 'a.New')?.kind).toBe('added')
    expect(rows.find(r => r.class === 'a.Mismatch')?.kind).toBe('unreliable') // 失配不可比不混入涨跌
  })

  test('compareCountLineOf/compareLinesOf/overallLineOf：计数行只列非零段；端点缺数 overall undefined', () => {
    const rows = diffRowsOf([
      { class: 'a', status: 'unchanged', baseRate: 0.5, newRate: 0.7 },
      { class: 'b', status: 'unchanged', baseRate: 0.8, newRate: 0.6 },
      { class: 'd', status: 'added', newRate: 0.4 },
    ])
    expect(compareCountLineOf(rows)).toBe('类级：改善 1 · 恶化 1 · 新增 1')
    const a: RoundPoint = { label: 'x', source: '归档', at: 1000 }
    const b: RoundPoint = { label: 'x', source: '当前', at: 2000, rate: 0.776 }
    expect(overallLineOf(a, b)).toBe(undefined) // 基线 top-N 缺全局数字
    expect(overallLineOf({ ...a, rate: 0.825 }, { ...b, rate: 0.776 })).toBe('82.5% → 77.6%（-4.9pp）')
    const cv = {
      a: { ...a, rate: 0.5, classes: 10 },
      b: { ...b, rate: 0.6, classes: 11 },
      overall: '50.0% → 60.0%（+10.0pp）',
      rows,
    }
    const lines = compareLinesOf(cv)
    expect(lines[1]).toBe('类 10 → 11')
    expect(lines.join('\n')).toContain('改善 1')
  })
})

describe('纯函数：命令识别与解析容错', () => {
  test('isCoverageStore：三命中样式；git stash store / npm store / history 不命中', () => {
    expect(isCoverageStore('nexusops-autotest-loop-cli store --label x --classfiles build/classes')).toBe(true)
    expect(isCoverageStore('nexusops-jacoco store --label x --classfiles build/classes')).toBe(true) // 兼容别名（CLI 前身命令名）
    expect(isCoverageStore('cd /work && nexusops-autotest-loop-cli store --label autotest-r1')).toBe(true)
    expect(isCoverageStore('bash skills/jacoco-autotest-loop/scripts/cli-from-config.sh store')).toBe(true)
    expect(isCoverageStore('python3 -c "..." .autotest-loop coverage store')).toBe(true)
    expect(isCoverageStore('git stash store')).toBe(false)
    expect(isCoverageStore('npm store')).toBe(false)
    expect(isCoverageStore('nexusops-autotest-loop-cli history --format json')).toBe(false)
  })

  test('parseShowJson：干净 JSON；尾部 !! excluded 提示行容错（带/不带换行）；垃圾 undefined', () => {
    const body = JSON.stringify({ summary: { classes: 1 }, classes: [showClass('a', [1], [])] })
    expect(parseShowJson(body)?.classes).toHaveLength(1)
    expect(parseShowJson(`${body}\n!! excluded 3 mismatch classes`)?.classes).toHaveLength(1)
    expect(parseShowJson(`${body}!! excluded 3 mismatch classes`)?.classes).toHaveLength(1)
    expect(parseShowJson('boom')).toBe(undefined)
    expect(parseShowJson('{"summary":{},"classes":"x"}')).toBe(undefined)
  })

  test('historyBuildsOf/parseDiffJson：取 builds/classes；坏输出 undefined', () => {
    expect(historyBuildsOf('{"builds":[],"total":0}')).toEqual([])
    expect(historyBuildsOf('garbage')).toBe(undefined)
    expect(parseDiffJson('{"summary":{"baseRate":0.5},"classes":[]}')?.summary?.baseRate).toBe(0.5)
    expect(parseDiffJson('nope')).toBe(undefined)
  })

  test('parseConfigOut：exists 分流引导态；broken 区别于引导态；字段齐全 ok；垃圾 broken', () => {
    expect(parseConfigOut('{"exists":false}')).toEqual({ kind: 'missing' })
    expect(parseConfigOut('{"exists":true,"broken":true}')).toEqual({ kind: 'broken' })
    expect(
      parseConfigOut(
        '{"exists":true,"db":"/w/.autotest-loop/coverage.db","label":"l","exec":"/w/x.exec","root":"/w"}',
      ),
    ).toEqual({ kind: 'ok', db: '/w/.autotest-loop/coverage.db', label: 'l', exec: '/w/x.exec', root: '/w' })
    expect(parseConfigOut('garbage')).toEqual({ kind: 'broken' })
    expect(parseConfigOut('{"exists":true,"db":"","root":"/w"}')).toEqual({ kind: 'broken' })
  })
})

describe('纯函数：格式化与 userConfig', () => {
  test('rateOf/pctOf/ppTextOf/ppPlainOf/deltaPpOf：口径与缺数呈现', () => {
    expect(rateOf(2019, 582)).toBe(2019 / 2601)
    expect(rateOf(0, 0)).toBe(undefined)
    expect(pctOf(undefined)).toBe('—')
    expect(pctOf(0.77609)).toBe('77.6%')
    expect(ppTextOf(-4.9)).toBe('▼-4.9pp')
    expect(ppTextOf(4.9)).toBe('▲+4.9pp')
    expect(ppPlainOf(-4.9)).toBe('-4.9pp')
    expect(
      deltaPpOf(
        { label: 'x', source: '归档', at: 1, rate: 0.825 },
        { label: 'x', source: '当前', at: 2, rate: 0.776 },
      ),
    ).toBe((0.776 - 0.825) * 100)
    expect(deltaPpOf(undefined, { label: 'x', source: '当前', at: 2, rate: 0.7 })).toBe(undefined)
    expect(deltaPpOf({ label: 'x', source: '归档', at: 1 }, { label: 'x', source: '当前', at: 2, rate: 0.7 })).toBe(
      undefined,
    ) // 基线 top-N 缺数：不显示变化、不显示 0
    expect(isoStampOf('2026-10-22T07:46:00.000Z')).toBeDefined()
    expect(isoStampOf('garbage')).toBe(undefined)
  })

  test('isEnabled/intervalOf：缺省开；非法值回落默认并钳 30–3600（§8.7）', () => {
    expect(isEnabled(undefined)).toBe(true)
    expect(isEnabled({} as PluginOptions)).toBe(true)
    expect(isEnabled({ JACOCO_LOOP_PANEL_ENABLED: false })).toBe(false)
    expect(intervalOf(undefined)).toBe(DEFAULT_INTERVAL_S)
    expect(intervalOf({} as PluginOptions)).toBe(180)
    expect(intervalOf({ JACOCO_LOOP_PANEL_INTERVAL_SECONDS: 10 })).toBe(30)
    expect(intervalOf({ JACOCO_LOOP_PANEL_INTERVAL_SECONDS: 9999 })).toBe(3600)
    expect(intervalOf({ JACOCO_LOOP_PANEL_INTERVAL_SECONDS: 'x' as never })).toBe(DEFAULT_INTERVAL_S)
  })

  test('sequenceLineOf/pointTextOf：两点连线带来源；缺数点「类 N · top-N 快照」；单点只列当前', () => {
    const arch: RoundPoint = { label: 'l', source: '归档', at: Date.UTC(2026, 9, 21), rate: 0.825 }
    const topN: RoundPoint = {
      label: 'l',
      source: '归档',
      at: Date.UTC(2026, 9, 21),
      classes: 158,
      snapshotNote: 'top-10 快照',
    }
    const cur: RoundPoint = { label: 'l', source: '当前', at: Date.UTC(2026, 9, 22), rate: 0.776 }
    expect(sequenceLineOf([arch, cur])).toContain('82.5% ─▶ 77.6%')
    expect(sequenceLineOf([arch, cur])).toContain('归档 → ')
    expect(sequenceLineOf([topN, cur])).toContain('类 158 · top-10 快照 ─▶ 77.6%')
    expect(sequenceLineOf([cur])).not.toContain('─▶')
  })
})

// ————————————————————————————————————————————————
// 集成测试（wire 桩；mock.clock 驱动周期/去抖）
// ————————————————————————————————————————————————

describe('面板承载与总览（story-cockpit-overview）', () => {
  test('打开 /jacoco-loop：标头 + 多 label 总览分组全列、最近活动倒序（AC1/AC2）', async ($, on) => {
    const clock = mock.clock(on)
    wire(
      on,
      fixture({
        builds: [
          build('new-20261022', T0, 2019, 582, 164),
          build('old-20261021', T0 - 3_600_000, 1000, 500, 100),
        ],
        shows: {
          'new-20261022': showJson([showClass('com.n.A', [1], [2])]),
          'old-20261021': showJson([showClass('com.o.A', [1], [2])]),
        },
        reportDirs: ['new-20261022'],
      }),
    )

    await $.session.start(START)
    expect(textOf(await $.ui.render(PANE))).toContain('正在读取覆盖率数据…') // 首刷未完成

    await $.command.run(RUN)
    await flush()
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('覆盖率驾驶舱')
    expect(text).toContain('· work') // 仓库名取 basename
    expect(text).toContain('77.6%') // gab 锚定口径：2019/2601
    expect(text).toContain('66.7%') // 1000/1500
    expect(text).toContain('行 2019/582')
    expect(text).toContain('类 164')
    expect(text).toContain('完整报告: .autotest-loop/report/new-20261022/') // 存在才指路
    expect(text.indexOf('new-20261022'), '最近活动倒序').toBeLessThan(text.indexOf('old-20261021'))
    expect(text).toContain('暂无可对比的第二轮数据') // 各自序列仅一轮
  })

  test('未初始化：整板仅引导态，不代跑、无空表格（AC3）', async ($, on) => {
    mock.clock(on)
    wire(on, fixture({ config: 'missing' }))

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('尚未初始化补测闭环')
    expect(text).toContain('init-autotest-loop.sh')
    expect(text).toContain('cli-from-config.sh store')
    expect(text).not.toContain('总览') // 不显示空数据表格
    expect(text).not.toContain('最新轮')
  })

  test('打开即刷新；已开再敲命令幂等重开并重刷（AC4）', async ($, on) => {
    mock.clock(on)
    const w = wire(
      on,
      fixture({
        builds: [build('solo-1', T0, 3, 1, 4)],
        shows: { 'solo-1': showJson([showClass('a', [3], [1])]) },
      }),
    )

    await $.session.start(START)
    expect(w.runs).toEqual([]) // session.start 不取数（面板关着 gate）

    await $.command.run(RUN)
    await flush()
    const first = w.runs.length
    expect(first).toBeGreaterThan(0)
    expect(w.paneOpens).toContainEqual({ id: 'jacoco-loop', focus: true })

    await $.command.run(RUN)
    await flush()
    expect(w.paneOpens).toHaveLength(2)
    expect(w.runs.length).toBeGreaterThan(first) // 重开重刷
  })

  test('CLI 不可用 / 配置损坏 / python 缺失：分态呈现，不误判为未初始化（§8.8）', async ($, on) => {
    const clock = mock.clock(on)
    const fx = fixture({ history: 'climissing', builds: [build('solo-1', T0, 3, 1, 4)] })
    wire(on, fx)

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()
    expect(textOf(await $.ui.render(PANE))).toContain('CLI 不可用')

    fx.config = 'broken'
    await clock.advance(180_000)
    await flush()
    const broken = textOf(await $.ui.render(PANE))
    expect(broken).toContain('工作区配置解析失败')
    expect(broken).not.toContain('尚未初始化')

    fx.config = 'pymissing'
    await clock.advance(180_000)
    await flush()
    const pymissing = textOf(await $.ui.render(PANE))
    expect(pymissing).toContain('工作区配置解析失败') // python 缺失 ≠ 未初始化
    expect(pymissing).not.toContain('尚未初始化')
  })

  test('history 失败：保持上一已知 view + 数据时间，标注缺失不清屏（AC5）', async ($, on) => {
    const clock = mock.clock(on)
    const fx = fixture({
      builds: [build('keep-1', T0, 100, 100, 10)],
      shows: { 'keep-1': showJson([showClass('a', [1], [1])]) },
    })
    wire(on, fx)

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()
    expect(textOf(await $.ui.render(PANE))).toContain('keep-1')

    fx.history = 'fail'
    await clock.advance(180_000)
    await flush()
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('keep-1') // 上一已知数据保留
    expect(text).toContain('数据缺失 · 保留数据时间')
    expect(text).not.toContain('（暂无 label 数据）') // 未清屏

    fx.history = 'empty'
    await clock.advance(180_000)
    await flush()
    expect(textOf(await $.ui.render(PANE))).toContain('先跑 store') // 从未 store 引导
  })

  test('失配徽标与口径说明（AC6）：mismatch>0 徽标 + 分母口径一行', async ($, on) => {
    mock.clock(on)
    wire(
      on,
      fixture({
        builds: [build('mm-1', T0, 90, 10, 10, 2)],
        shows: { 'mm-1': showJson([showClass('a', [1], [1])]) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('⚠失配 2')
    expect(text).toContain('已排除失配类不计入统计分母')
  })

  test('ui.open 被拒：不记开态、不触发刷新，静默返回（command.run 守护）', async ($, on) => {
    mock.clock(on)
    const w = wire(
      on,
      fixture({
        uiOpen: 'fail',
        builds: [build('refused-1', T0, 3, 1, 4)],
        shows: { 'refused-1': showJson([showClass('a', [3], [1])]) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()
    expect(w.paneOpens).toEqual([]) // 未记开态
    expect(w.runs).toEqual([]) // open 失败不取数
  })
})

describe('刷新 gate（周期 timer 常驻 · 面板关着零子进程）', () => {
  // 本文件第一个集成测试：模块态全新（paneOpen=false），验证 gate 真的挡住周期刷新
  test('周期刷新 gate：面板未开零子进程；打开后周期触发（AC6）', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(
      on,
      fixture({
        builds: [build('gate-1', T0, 3, 1, 4)],
        shows: { 'gate-1': showJson([showClass('a', [3], [1])]) },
      }),
    )

    await $.session.start(START)
    await clock.advance(180_000)
    await flush()
    expect(w.runs).toEqual([]) // 面板从未打开：timer 常驻但 gate 挡住，零子进程

    await $.command.run(RUN)
    await flush()
    const before = w.runs.length
    expect(before).toBeGreaterThan(0) // 打开即刷

    await clock.advance(180_000)
    await flush()
    expect(w.runs.length).toBeGreaterThan(before) // 开着：周期触发
    // 注：「开→ui.close→后续周期零子进程」全路径，$.ui.close 在测试驱动面不可用
    // （测试 $ 无该 noun，上轮实测）——留批 5 gab 真机项；ui.close hook 本体已在 register。
  })
})

describe('联动刷新与周期刷新（story-round-trend AC4）', () => {
  test('store 命令联动去抖 3s；非 store 命令不触发', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(
      on,
      fixture({
        builds: [build('link-1', T0, 3, 1, 4)],
        shows: { 'link-1': showJson([showClass('a', [3], [1])]) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()
    const before = w.runs.length

    await $.tool.call({ tool: 'Bash', command: 'nexusops-autotest-loop-cli store --label link-1 --classfiles build/classes' })
    expect(w.runs.length).toBe(before) // 去抖窗口内不动

    await clock.advance(REFRESH_DELAY_MS)
    await flush()
    expect(w.runs.length).toBeGreaterThan(before) // 联动刷新一次

    const mid = w.runs.length
    await $.tool.call({ tool: 'Bash', command: 'git commit -m "x"' })
    await clock.advance(REFRESH_DELAY_MS)
    await flush()
    expect(w.runs.length).toBe(mid) // 非 store 不触发
  })
})

describe('趋势区（story-round-trend AC1/AC3/AC7）', () => {
  test('形态 A：归档 2 文件 + 库值 1 条 → 三轮点、来源标注、top-N 缺数标注、全量求和还原', async ($, on) => {
    mock.clock(on)
    const full = JSON.stringify({
      summary: { top: 9999, analyzed: 3 },
      classes: [
        showClass('com.a.A', [1, 2], [10, 11, 12]),
        showClass('com.a.B', [1], [10, 11]),
        showClass('com.a.C', [1, 2, 3], []),
      ],
    })
    const topN = JSON.stringify({
      summary: { top: 10, analyzed: 158 },
      classes: [showClass('com.a.A', [1], [2, 3, 4])],
    })
    wire(
      on,
      fixture({
        builds: [build('autotest-r1', T0, 2019, 582, 164)],
        shows: { 'autotest-r1': showJson([showClass('com.a.A', [1], [2])]) },
        rounds: [
          { name: '2026-10-21-autotest-r1-analyze.json', text: topN, mtimeMs: T0 - 86_400_000 },
          { name: '2026-10-20-autotest-r1-analyze.json', text: full, mtimeMs: T0 - 2 * 86_400_000 },
        ],
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('54.5%') // 10-20 全量归档求和还原 6/11
    expect(text).toContain('77.6%') // 10-22 库值
    expect(text).toContain('top-1 快照') // 10-21 top-N 缺数标注（不虚构 82.5%）
    expect(text).toContain('类 158')
    expect(text).toContain('· 归档 ·') // 明细行来源标注（归档）
    expect(text).toContain('· 当前') // 来源标注（当前）
    expect(text).not.toContain('▲') // prev 为 top-N 缺全局数字：不显示较上轮（AC7）
    expect(text).not.toContain('▼')
  })
})

describe('缺口明细区（story-class-gap-report AC1-AC4）', () => {
  /** 26 类：5 个具名（排序/失配/行段样例）+ 20 个零填充 filler（确定性词序） */
  const gapShow = () =>
    showJson([
      showClass('gaplab.c-full', [1, 2], []),
      showClass('gaplab.c-eq-a', [1], [1, 2]), // missed 2 rate 1/3
      showClass('gaplab.c-30', [1], [1, 2, 3]),
      showClass('gaplab.c-50', [], [1, 2, 3, 10, 11, 50, 51, 52, 99, 200], true), // 失配样例
      showClass('gaplab.c-eq-b', [], [1, 2]), // missed 2 rate 0
      ...Array.from({ length: GAP_HEAD_COUNT }, (_, i) =>
        showClass(`gaplab.filler-${String(i).padStart(2, '0')}`, [], [i + 1]),
      ),
    ])

  test('排序 + 失配标识 + 头部窗口 + 展开全部（AC1/AC2/AC4）', async ($, on) => {
    mock.clock(on)
    wire(on, fixture({ builds: [build('gaplab', T0, 10, 100, 26)], shows: { gaplab: gapShow() } }))

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    let text = textOf(await $.ui.render(PANE))
    expect(text.indexOf('gaplab.c-50'), 'missed 降序首位').toBeLessThan(text.indexOf('gaplab.c-30'))
    expect(text.indexOf('gaplab.c-eq-b'), '同数 lineRate 升序').toBeLessThan(text.indexOf('gaplab.c-eq-a'))
    expect(text.indexOf('gaplab.c-eq-a'), '全覆盖沉底（相对具名类）').toBeLessThan(text.indexOf('gaplab.filler-00'))
    expect(text).toContain(`展开全部 ${GAP_HEAD_COUNT + 5} 类`)
    expect(text).not.toContain('gaplab.filler-19') // 头部 20 类之外（配额窗口）
    expect(text).not.toContain('gaplab.c-full') // 全覆盖类沉底在头部窗口外

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'gap-all:gaplab' })
    await ui.unmount()

    text = textOf(await $.ui.render(PANE))
    expect(text).toContain('gaplab.filler-19') // 展开后全量可得（不静默截断）
    expect(text).toContain('gaplab.c-full')
    expect(text).toContain('收起明细')
    expect(text).toContain('⚠失配') // 失配显式标识
  })

  test('类行展开行段（press→remount 断言）+ 段数指路（AC3）', async ($, on) => {
    mock.clock(on)
    wire(on, fixture({ builds: [build('gaplab', T0, 10, 100, 2)], shows: { gaplab: gapShow() } }))

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    let text = textOf(await $.ui.render(PANE))
    expect(text).not.toContain('L1-3（3 行）') // 未展开无行段

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'gap:gaplab:gaplab.c-50' }) // 10 缺口行 → [1-3][10-11][50-52][99][200] 恰 5 段
    await ui.unmount()

    text = textOf(await $.ui.render(PANE))
    expect(text).toContain('L1-3（3 行）')
    expect(text).toContain('L50-52（3 行）')
    expect(text).toContain('L200（1 行）')
    expect(text).not.toContain('还有') // 恰 5 段无截断提示
  })

  test('某 label show 失败：该 label 缺口明细数据缺失，总览与趋势不受影响（AC5）', async ($, on) => {
    mock.clock(on)
    wire(
      on,
      fixture({
        builds: [
          build('oklab', T0, 3, 1, 4),
          build('badlab', T0 - 3_600_000, 2, 2, 4),
        ],
        shows: { oklab: showJson([showClass('com.ok.A', [3], [1])]) }, // badlab 缺 → 该 label show 失败
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('缺口明细：数据缺失（保留数据时间）') // badlab 缺口区块缺失态
    expect((text.match(/缺口明细：数据缺失/g) ?? []).length).toBe(1) // 仅该 label，其余照常
    expect(text).toContain('行 2/2 · 类 4') // badlab 总览卡不受影响（数据来自 history）
    expect(text).toContain('· badlab ·') // 趋势轮次明细照常
    expect(text).toContain('com.ok.A') // oklab 缺口清单照常
  })

  test('段数超 top5 截取 + 「还有 N 段」指路；展开后分页至全量（AC3/AC4）', async ($, on) => {
    mock.clock(on)
    const manySegs = showClass(
      'gaplab.segs',
      [],
      [1, 2, 3, 10, 11, 12, 20, 21, 22, 30, 31, 32, 40, 41, 42, 50, 51, 52, 60, 61, 62],
    ) // 7 段
    wire(
      on,
      fixture({
        builds: [build('gaplab', T0, 10, 100, 3), build('pagelab', T0, 1, 2, 2)],
        shows: {
          gaplab: showJson([manySegs]),
          pagelab: showJson(
            Array.from({ length: GAP_PAGE_SIZE + 20 }, (_, i) =>
              showClass(`page.c-${String(i).padStart(4, '0')}`, [], [i + 1]),
            ),
          ),
        },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    let text = textOf(await $.ui.render(PANE))
    expect(text).not.toContain('L60-62（3 行）') // top5 截取（第 6 段起不铺）

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'gap:gaplab:gaplab.segs' })
    await ui.unmount()
    text = textOf(await $.ui.render(PANE))
    expect(text).toContain('L1-3（3 行）')
    expect(text).toContain('还有 2 段') // 7 段只列 5，指路完整报告

    const uiPage = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await uiPage.press({ key: 'gap-all:pagelab' })
    await uiPage.unmount()
    text = textOf(await $.ui.render(PANE))
    expect(text).toContain('第 1/2 页') // 520 类 → 2 页
    expect(text).toContain('page.c-0499')
    expect(text).not.toContain('page.c-0500')

    const ui2 = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui2.press({ key: 'gap-next:pagelab' })
    await ui2.unmount()
    text = textOf(await $.ui.render(PANE))
    expect(text).toContain('第 2/2 页')
    expect(text).toContain('page.c-0519') // 翻页至全量，不静默截断
    expect(text).not.toContain('page.c-0499')
  })
})

describe('对比区（story-round-comparison AC1-AC4）', () => {
  const diffClasses: DiffClass[] = [
    { class: 'com.f.A', status: 'unchanged', baseRate: 0.5, newRate: 0.7, delta: 0.2 },
    { class: 'com.f.B', status: 'unchanged', baseRate: 0.8, newRate: 0.6, delta: -0.2 },
    { class: 'com.f.NEW', status: 'added', baseRate: null, newRate: 0.4, delta: null },
    { class: 'com.f.OLD', status: 'removed', baseRate: 0.9, newRate: null, delta: null },
    { class: 'com.f.M', status: 'unreliable', baseRate: 0.5, newRate: 0.5, delta: null },
  ]
  const diffBody = (baseRate: number, newRate: number): string =>
    JSON.stringify({
      baseline: 'fly-20261021',
      new: 'fly-20261022',
      summary: { baseClasses: 10, newClasses: 11, baseRate, newRate, rateDelta: newRate - baseRate },
      classes: diffClasses,
    })

  test('形态 B：两轮在库走只读 diff；无第二轮的序列如实说明（AC1/AC3）', async ($, on) => {
    mock.clock(on)
    wire(
      on,
      fixture({
        builds: [
          build('fly-20261022', T0, 600, 400, 11),
          build('fly-20261021', T0 - 86_400_000, 500, 500, 10),
        ],
        shows: {
          'fly-20261022': showJson([showClass('com.f.A', [1], [1])]),
          'fly-20261021': showJson([showClass('com.f.A', [1], [1])]),
        },
        diff: { a: 'fly-20261021', b: 'fly-20261022', body: diffBody(0.5, 0.6) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('50.0% → 60.0%（+10.0pp）') // 整体涨跌
    expect(text).toContain('类 10 → 11')
    expect(text).toContain('改善 1')
    expect(text).toContain('恶化 1')
    expect(text).toContain('新增 1')
    expect(text).toContain('移除 1')
    expect(text).toContain('失配不可比 1') // 如实归类不混入涨跌统计
    expect(text).toContain('暂无可对比的第二轮数据') // fly-20261021 是序列首轮
  })

  test('形态 A：基线只在归档 → 模块内纯计算（归档 classes × 当前 show）', async ($, on) => {
    mock.clock(on)
    const archive = JSON.stringify({
      summary: { top: 9999, analyzed: 2 },
      classes: [showClass('com.a.A', [1], [1]), showClass('com.a.Gone', [1], [])],
    })
    wire(
      on,
      fixture({
        builds: [build('archlab', T0, 3, 1, 3)],
        shows: {
          archlab: showJson([showClass('com.a.A', [1, 2, 3], []), showClass('com.a.New', [1], [1])]),
        },
        rounds: [{ name: '2026-10-21-archlab-analyze.json', text: archive, mtimeMs: T0 - 86_400_000 }],
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('66.7% → 75.0%（+8.3pp）') // 归档 2/3 → 库值 3/4
    expect(text).toContain('类 2 → 3')
    expect(text).toContain('改善 1') // A: 0.5 → 1.0
    expect(text).toContain('新增 1')
    expect(text).toContain('移除 1')
    expect(text).not.toContain('基线轮为') // 全量基线不缺数，无口径注
  })

  test('形态 A 基线 top-N：整体涨跌「—」+ 口径标注（AC1）', async ($, on) => {
    mock.clock(on)
    const topN = JSON.stringify({
      summary: { top: 10, analyzed: 158 },
      classes: [showClass('com.a.A', [1], [2, 3, 4])],
    })
    wire(
      on,
      fixture({
        builds: [build('snaplab', T0, 776, 224, 164)],
        shows: { snaplab: showJson([showClass('com.a.A', [1], [2])]) },
        rounds: [{ name: '2026-10-21-snaplab-analyze.json', text: topN, mtimeMs: T0 - 86_400_000 }],
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('整体涨跌 —')
    expect(text).toContain('类 158 → 164') // 类数如实呈现
    expect(text).toContain('top-1 快照缺全局数字') // 口径标注
    expect(text).toContain('类级对比仅两轮快照交集口径')
  })

  test('形态 B diff 失败：回退模块内计算（两轮 show 已在手）', async ($, on) => {
    mock.clock(on)
    wire(
      on,
      fixture({
        builds: [
          build('fb-20261022', T0, 750, 250, 10),
          build('fb-20261021', T0 - 86_400_000, 500, 500, 10),
        ],
        shows: {
          'fb-20261022': showJson([showClass('com.b.A', [3], [1])]), // 1/2 = 50%
          'fb-20261021': showJson([showClass('com.b.A', [1], [1, 2, 3])]), // 1/4 = 25%
        },
        diff: 'fail',
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('50.0% → 75.0%（+25.0pp）') // 回退成功
    expect(text).toContain('改善 1')
  })

  test('跨序列不配对（AC4）：各序列各自配对，首轮序列无对比', async ($, on) => {
    mock.clock(on)
    const w = wire(
      on,
      fixture({
        builds: [
          build('aa-20261022', T0, 600, 400, 10),
          build('bb-20261021', T0 - 3_600_000, 700, 300, 10),
          build('aa-20261021', T0 - 86_400_000, 500, 500, 10),
        ],
        shows: {
          'aa-20261022': showJson([showClass('a', [1], [1])]),
          'aa-20261021': showJson([showClass('a', [1], [1])]),
          'bb-20261021': showJson([showClass('b', [1], [1])]),
        },
        diff: { a: 'aa-20261021', b: 'aa-20261022', body: diffBody(0.5, 0.6) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const diffs = w.runs.filter(a => a[0] === 'nexusops-autotest-loop-cli' && a[1] === 'diff')
    expect(diffs).toHaveLength(1) // bb-20261021 首轮：不跨序列找对象
    expect(diffs[0]).toEqual([
      'nexusops-autotest-loop-cli',
      'diff',
      'aa-20261021',
      'aa-20261022',
      '--db',
      '/work/.autotest-loop/coverage.db',
      '--format',
      'json',
    ])
    const text = textOf(await $.ui.render(PANE))
    expect((text.match(/暂无可对比的第二轮数据/g) ?? []).length).toBe(2) // aa-20261021 与 bb-20261021
  })

  test('同 label 多 build：diff 按标签无法消歧 → 对比如实缺失（归口 1 边界）', async ($, on) => {
    mock.clock(on)
    wire(
      on,
      fixture({
        builds: [build('dupe', 2000, 4, 0, 4), build('dupe', 1000, 2, 2, 4)],
        shows: { dupe: showJson([showClass('a', [1], [1])]) },
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('对比：对比缺失') // prev 与 latest 同 label：diff 无法消歧，不虚构
    expect(text).not.toContain('+0.0pp')
  })
})

describe('show 上限与零写守卫（§8.4-5 / §8.9 红线）', () => {
  test('label 超 8 个：只取 8 个 show，显式计数「其余 N 个」', async ($, on) => {
    mock.clock(on)
    const labels = Array.from({ length: SHOW_LABEL_LIMIT + 1 }, (_, i) => `many-${i}`)
    const w = wire(
      on,
      fixture({
        builds: labels.map((l, i) => build(l, T0 - i * 1000, 3, 1, 4)),
        shows: Object.fromEntries(labels.map(l => [l, showJson([showClass('a', [3], [1])])])),
      }),
    )

    await $.session.start(START)
    await $.command.run(RUN)
    await flush()

    const shows = w.runs.filter(a => a[0] === 'nexusops-autotest-loop-cli' && a[1] === 'show')
    expect(shows).toHaveLength(SHOW_LABEL_LIMIT)
    expect(textOf(await $.ui.render(PANE))).toContain(
      `其余 1 个 label 未展开明细（show 上限 ${SHOW_LABEL_LIMIT}）`,
    )
  })

  test('零写守卫：整轮交互后 process.run argv 全集 ⊆ {python3, history|show|diff} 且零 fs.write（P0）', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(
      on,
      fixture({
        builds: [
          build('zw-20261022', T0, 600, 400, 10),
          build('zw-20261021', T0 - 86_400_000, 500, 500, 10),
          build('zwpage', T0 - 7_200_000, 1, 2, 2),
        ],
        shows: {
          'zw-20261022': showJson([
            showClass(
              'com.zw.A',
              [],
              [1, 2, 3, 10, 11, 12, 20, 21, 22, 30, 31, 32, 40, 41, 42, 50, 51, 52, 60, 61, 62],
            ),
            showClass('com.zw.B', [1], [1]),
          ]),
          'zw-20261021': showJson([showClass('com.zw.A', [1], [1])]),
          zwpage: showJson(
            Array.from({ length: GAP_PAGE_SIZE + 20 }, (_, i) =>
              showClass(`page.c-${String(i).padStart(4, '0')}`, [], [i + 1]),
            ),
          ),
        },
        diff: 'fail',
        rounds: [
          {
            name: '2026-10-21-zw-20261021-analyze.json',
            text: JSON.stringify({
              summary: { top: 9999, analyzed: 1 },
              classes: [showClass('com.zw.A', [1], [1])],
            }),
            mtimeMs: T0 - 86_400_000, // 与库值同刻：300s 同轮去重路径也走到
          },
        ],
        reportDirs: ['zw-20261022'],
      }),
    )

    await $.session.start(START)
    // 整轮交互：打开 → 联动 → 展开类 → 展开全部 → 翻页/回翻 → 收起 → 周期
    await $.command.run(RUN)
    await flush()
    await $.tool.call({ tool: 'Bash', command: 'nexusops-autotest-loop-cli store --label zw-20261022 --classfiles build/classes' })
    await clock.advance(REFRESH_DELAY_MS)
    await flush()

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'gap:zw-20261022:com.zw.A' })
    await ui.press({ key: 'gap-all:zwpage' }) // 520 类：分页出现
    await ui.unmount()
    const ui2 = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui2.press({ key: 'gap-next:zwpage' })
    await ui2.press({ key: 'gap-prev:zwpage' })
    await ui2.unmount()
    const ui3 = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui3.press({ key: 'gap-all:zwpage' }) // 收起
    await ui3.unmount()
    await flush()

    await clock.advance(180_000) // 周期刷新
    await flush()

    expect(w.runs.length).toBeGreaterThan(0)
    for (const argv of w.runs) {
      expect(['python3', 'nexusops-autotest-loop-cli'], `argv: ${argv.join(' ')}`).toContain(argv[0])
      if (argv[0] === 'nexusops-autotest-loop-cli') {
        expect(['history', 'show', 'diff'], `argv: ${argv.join(' ')}`).toContain(argv[1])
      }
    }
    expect(w.fsWrites).toEqual([]) // 零写路径
    expect(textOf(await $.ui.render(PANE))).toContain('覆盖率驾驶舱') // 面板照常
  })
})
