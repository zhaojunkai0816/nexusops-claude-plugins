import type { EngineInterface, On, PluginOptions } from 'claude-code'

// session 上下文水位模块：常亮状态行（占用 + 完整会话 id）与 85% 将满提示。
// 窗口固定 1M，阈值取 userConfig；子代理拦截由 session.mjs 负责。

/** 默认提醒阈值（%） */
export const WARN_PERCENT = 60

/** 默认强制交接阈值（%） */
export const HANDOFF_PERCENT = 70

/** 默认临界阈值（%） */
export const CRITICAL_PERCENT = 85

/** 固定上下文窗口 1M */
export const DEFAULT_WINDOW_TOKENS = 1_000_000

/** turn.step 的 usage 形状 */
type TurnUsageLike = {
  input_tokens: number
  output_tokens: number
  cache_read_input_tokens: number
  cache_creation_input_tokens: number
  model: string
}

/** 上下文占用：input + cache 读 + cache 写 */
function ctxOfUsage(usage: {
  input_tokens?: number
  cache_read_input_tokens?: number
  cache_creation_input_tokens?: number
}): number {
  return (
    (usage.input_tokens ?? 0) +
    (usage.cache_read_input_tokens ?? 0) +
    (usage.cache_creation_input_tokens ?? 0)
  )
}

/** 预警回落迟滞（百分点） */
export const FALLBACK_POINTS = 10

/** 估算剩余轮数的最少样本数 */
export const ESTIMATE_MIN_DIFFS = 3

/** 平均增量取样轮数 */
export const AVG_WINDOW_DIFFS = 5

/** 水位档位 */
export type WaterTier = 'safe' | 'warn' | 'handoff' | 'critical'

/** 数值防御 */
function numOf(v: unknown): number | undefined {
  return typeof v === 'number' && Number.isFinite(v) ? v : undefined
}

/** token 缩写：10k / 1.2k / 2M */
export function fmtTokens(v: unknown): string {
  const n = Number(v)
  if (!Number.isFinite(n)) return '0'
  const abs = Math.abs(n)
  if (abs >= 1e6) return `${(n / 1e6).toFixed(1).replace(/\.0$/, '')}M`
  if (abs >= 1e3) {
    const k = n / 1e3
    return `${k >= 100 ? String(Math.round(k)) : k.toFixed(1).replace(/\.0$/, '')}k`
  }
  return String(Math.round(n))
}

/** 运行期阈值 */
export type MeterCfg = {
  warn: number
  handoff: number
  critical: number
}
const DEFAULT_CFG: MeterCfg = {
  warn: WARN_PERCENT,
  handoff: HANDOFF_PERCENT,
  critical: CRITICAL_PERCENT,
}

/** 水位档位 */
export function tierOf(percent: unknown, cfg: MeterCfg = DEFAULT_CFG): WaterTier | undefined {
  const p = numOf(percent)
  if (p === undefined) return undefined
  if (p >= cfg.critical) return 'critical'
  if (p >= cfg.handoff) return 'handoff'
  if (p >= cfg.warn) return 'warn'
  return 'safe'
}

/** 整百分比，非法输入返回 undefined */
export function percentOf(tokens: unknown, window: unknown): number | undefined {
  const t = numOf(tokens)
  const w = numOf(window)
  if (t === undefined || w === undefined || w <= 0) return undefined
  return Math.min(100, Math.round((t / w) * 100))
}

/** 取最后压缩点之后的序列 */
export function seriesSinceCompact(
  series: readonly number[],
  marks: readonly number[],
): readonly number[] {
  const last = marks.length > 0 ? (marks[marks.length - 1] ?? 0) : 0
  return series.slice(last)
}

/** 近 N 轮平均增量 */
export function avgIncrementOf(series: readonly number[], minDiffs: number): number | undefined {
  const diffs: number[] = []
  for (let i = 1; i < series.length; i++) {
    const a = series[i - 1]
    const b = series[i]
    if (a === undefined || b === undefined) continue
    diffs.push(b - a)
  }
  const recent = diffs.slice(-AVG_WINDOW_DIFFS)
  if (recent.length < minDiffs) return undefined
  const avg = recent.reduce((acc, d) => acc + d, 0) / recent.length
  return Number.isFinite(avg) ? avg : undefined
}

/** 估算剩余轮数 */
export function estimateTurnsLeft(
  series: readonly number[],
  line: number | undefined,
): number | undefined {
  const inc = avgIncrementOf(series, ESTIMATE_MIN_DIFFS)
  if (inc === undefined || inc <= 0) return undefined
  const now = series.length > 0 ? (series[series.length - 1] ?? undefined) : undefined
  if (now === undefined || line === undefined) return undefined
  const remaining = line - now
  if (remaining <= 0) return 0
  return Math.floor(remaining / inc)
}

/** 将满提示文案 */
export function fullWarningText(percent: number, turnsLeft: number | undefined): string {
  const pct = Math.round(percent)
  const left = turnsLeft !== undefined ? `预计还剩约 ${turnsLeft} 轮。` : ''
  return `上下文快满了（${pct}%）——${left}建议先让 Claude 总结关键约束与结论。`
}

/** 状态行文案：session plugin：上下文 320k/1M（32%） · <session_id> */
export function meterLineOf(input: {
  percent: number
  tokens?: number | undefined
  window?: number | undefined
  turnsLeft?: number | undefined
  sid?: string | undefined
  cfg?: MeterCfg | undefined
}): string {
  const pct = Math.round(input.percent)
  const sizePart =
    input.tokens !== undefined && input.window !== undefined && input.window > 0
      ? `${fmtTokens(input.tokens)}/${fmtTokens(input.window)}（${pct}%）`
      : `${pct}%`
  const sidPart = input.sid ? ` · ${input.sid}` : ''
  return `session plugin：上下文 ${sizePart}${sidPart}`
}

// —— 模块级状态 ——

type ContextMeterStore = {
  /** 当前会话 id */
  knownSid: string | undefined
  /** 逐轮上下文读数 */
  turnTokens: number[]
  /** 压缩点位置 */
  compactMarks: number[]
  /** 最近水位百分比 */
  lastPercent: number | undefined
  /** 最近上下文占用 tokens */
  lastTokens: number | undefined
  /** 本轮是否已弹 85% 提示 */
  warned: boolean
  /** 周期内峰值 */
  warnPeak: number
  /** 子代理水位 */
  subagents: Map<string, { percent: number; tokens: number; warned: boolean }>
  /** agentId → 类型 */
  agentTypes: Map<string, string>
  /** 运行期配置 */
  cfg: MeterCfg
}

const CONTEXT_METER_STORE = Symbol.for('session.context-meter.store')

const S = ((globalThis as { [CONTEXT_METER_STORE]?: ContextMeterStore })[CONTEXT_METER_STORE] ??= ((
  globalThis as { [CONTEXT_METER_STORE]?: ContextMeterStore }
)[CONTEXT_METER_STORE] = {
  knownSid: undefined,
  turnTokens: [],
  compactMarks: [],
  lastPercent: undefined,
  lastTokens: undefined,
  warned: false,
  warnPeak: 0,
  subagents: new Map(),
  agentTypes: new Map(),
  cfg: { ...DEFAULT_CFG },
}) as ContextMeterStore)

function resetSessionState(): void {
  S.turnTokens.length = 0
  S.compactMarks.length = 0
  S.lastPercent = undefined
  S.lastTokens = undefined
  S.warned = false
  S.warnPeak = 0
  S.subagents.clear()
  S.agentTypes.clear()
}

/** 子代理状态行尾缀 */
function subagentSuffix(): string {
  let worst: { id: string; percent: number } | undefined
  for (const [id, v] of S.subagents) {
    if (v.percent >= S.cfg.warn && (!worst || v.percent > worst.percent)) {
      worst = { id, percent: v.percent }
    }
  }
  if (!worst) return ''
  const label = S.agentTypes.get(worst.id) || worst.id.slice(0, 8)
  return ` · 子代理 ${label} ${Math.round(worst.percent)}%`
}

/** 记录子代理水位并刷新状态行 */
function applySubagentUsage($: EngineInterface, agentId: string, tokens: number): void {
  try {
    const pct = percentOf(tokens, DEFAULT_WINDOW_TOKENS)
    if (pct === undefined) return
    const prev = S.subagents.get(agentId)
    S.subagents.set(agentId, {
      percent: pct,
      tokens,
      warned: prev?.warned ?? false,
    })
    if (S.subagents.size > 32) {
      const oldest = S.subagents.keys().next().value
      if (oldest !== undefined && oldest !== agentId) S.subagents.delete(oldest)
    }
    if (!S.agentTypes.has(agentId)) {
      S.agentTypes.set(agentId, '')
      if (S.agentTypes.size > 32) {
        const oldest = S.agentTypes.keys().next().value
        if (oldest !== undefined && oldest !== agentId) S.agentTypes.delete(oldest)
      }
      try {
        void $.agent
          .list()
          .then((list) => {
            const hit = list.find((a) => a && a.id === agentId)
            if (hit?.type) S.agentTypes.set(agentId, String(hit.type))
            applyWaterState($)
          })
          .catch(() => {})
      } catch {
        }
    }
    applyWaterState($)
  } catch {
  }
}

/** 读取 userConfig 阈值 */
function cfgFromOptions(options: PluginOptions | undefined): MeterCfg {
  const num = (key: string, fallback: number): number => {
    const raw = options?.[key]
    const n = typeof raw === 'number' ? raw : Number.parseInt(String(raw ?? ''), 10)
    return Number.isFinite(n) && n > 0 ? n : fallback
  }
  return {
    warn: num('SESSION_CONTEXT_WARN', WARN_PERCENT),
    handoff: num('SESSION_CONTEXT_HANDOFF', HANDOFF_PERCENT),
    critical: num('SESSION_CONTEXT_CRITICAL', CRITICAL_PERCENT),
  }
}

/** 会话变化时清零会话状态 */
async function ensureSameSession($: EngineInterface): Promise<void> {
  const sid = await $.session.id().catch(() => '')
  if (sid === '') return
  if (S.knownSid !== undefined && sid !== S.knownSid) resetSessionState()
  S.knownSid = sid
}

/** 刷新状态行，并按需弹 85% 提示 */
function applyWaterState($: EngineInterface): void {
  try {
    const pct = S.lastPercent
    if (pct === undefined || !Number.isFinite(pct)) return
    if (S.warned) {
      if (pct < S.warnPeak - FALLBACK_POINTS) {
        S.warned = false // 回落超 10 点：激活周期重置，允许再警
        S.warnPeak = pct
      } else {
        S.warnPeak = Math.max(S.warnPeak, pct)
      }
    }
    const tier = tierOf(pct, S.cfg)
    const series = seriesSinceCompact(S.turnTokens, S.compactMarks)
    const turnsLeft =
      tier === 'critical' ? estimateTurnsLeft(series, DEFAULT_WINDOW_TOKENS) : undefined
    $.ui.status(
      meterLineOf({
        percent: pct,
        tokens: S.lastTokens,
        window: DEFAULT_WINDOW_TOKENS,
        turnsLeft,
        sid: S.knownSid,
        cfg: S.cfg,
      }) + subagentSuffix(),
    )
    if (tier === 'critical' && !S.warned) {
      S.warned = true
      S.warnPeak = pct
      $.ui.toast(fullWarningText(pct, turnsLeft))
    }
    for (const [id, v] of S.subagents) {
      if (v.percent >= S.cfg.critical && !v.warned) {
        v.warned = true
        const label = S.agentTypes.get(id) || id.slice(0, 8)
        $.ui.toast(`子代理 ${label} 上下文快满了（${Math.round(v.percent)}%）——建议收尾。`)
      }
    }
  } catch {
  }
}

/** session.measure 主驱动刷新水位 */
function applyMeasure($: EngineInterface, e: unknown): void {
  try {
    const ctx = (e as { context?: unknown }).context
    if (ctx === null || typeof ctx !== 'object') return
    const x = ctx as { tokens?: unknown }
    const tokens = numOf(x.tokens)
    if (tokens !== undefined && tokens >= 0) S.lastTokens = tokens
    const pct = tokens !== undefined ? percentOf(tokens, DEFAULT_WINDOW_TOKENS) : undefined
    if (pct !== undefined) S.lastPercent = pct
    applyWaterState($)
  } catch {
  }
}

/** 轮末兜底读取 usage 并刷新水位 */
async function refreshAfterTurn($: EngineInterface): Promise<void> {
  try {
    await ensureSameSession($)
    const u = await $.session.usage().catch(() => undefined)
    if (u === null || typeof u !== 'object') return
    const ctx = (u as { context?: unknown }).context
    if (ctx === null || typeof ctx !== 'object') return
    const x = ctx as { tokens?: unknown }
    const tokens = numOf(x.tokens)
    if (tokens !== undefined && tokens >= 0) {
      S.lastTokens = tokens
      const pct = percentOf(tokens, DEFAULT_WINDOW_TOKENS)
      if (pct !== undefined) S.lastPercent = pct
      S.turnTokens.push(tokens)
    }
    applyWaterState($)
  } catch {
  }
}

/** 压缩时重置预警周期 */
function applyCompact(): void {
  S.compactMarks.push(S.turnTokens.length)
  S.warned = false
  S.warnPeak = S.lastPercent ?? 0
}

/** 注册上下文水位 hook */
export function register(on: On, options: PluginOptions | undefined) {
  S.cfg = cfgFromOptions(options)

  // 会话起点画初始水位行
  on('session.start', { cwd: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      await ensureSameSession($)
      const u = await $.session.usage().catch(() => undefined)
      const tokens = numOf(u?.context.tokens)
      if (tokens !== undefined) {
        S.lastTokens = tokens
        S.lastPercent = percentOf(tokens, DEFAULT_WINDOW_TOKENS)
      } else if (S.lastPercent === undefined) {
        // 无读数时按 0 画，已有读数则保持
        S.lastTokens = 0
        S.lastPercent = 0
      }
      applyWaterState($)
    } catch {
      }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 轮内实时刷新水位，子代理单独记账
  on('turn.step', { turnId: /.*/ }, async function* ($, e, next) {
    const result = yield* next(e)
    try {
      await ensureSameSession($)
      const usage = (result as { usage?: TurnUsageLike | null } | undefined)?.usage
      if (usage !== null && usage !== undefined && typeof usage.input_tokens === 'number') {
        const ctx = ctxOfUsage(usage)
        if (e.agentId === undefined) {
          S.lastTokens = ctx
          const pct = percentOf(ctx, DEFAULT_WINDOW_TOKENS)
          if (pct !== undefined) S.lastPercent = pct
          applyWaterState($)
        } else {
          applySubagentUsage($, String(e.agentId), ctx)
        }
      }
    } catch {
    }
    return result
  }).catch(async function* (_$, _e, next) {
    return yield* next(_e)
  })

  // 轮末兜底刷新（忽略子代理轮）
  on('turn.complete', { turnId: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      if (e.agentId === undefined) void refreshAfterTurn($)
    } catch {
      }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // session.measure 主驱动
  on('session.measure', { changed: [/./] }, async ($, e, next) => {
    const result = await next(e)
    try {
      await ensureSameSession($)
      applyMeasure($, e)
    } catch {
      }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 压缩时重置预警周期
  on('session.compact', { trigger: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      await ensureSameSession($)
      applyCompact()
    } catch {
      }
    return result
  }).catch(async (_$, _e, next) => next(_e))
}
