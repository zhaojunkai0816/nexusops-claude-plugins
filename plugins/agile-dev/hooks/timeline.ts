// —— agile-dev mod 会话内角色时间线：只存内存、不落台账 ——
//
// 台账归 ainmm 观测采集（②不重复写台账，见 mod-opportunities §2④ 关联裁定）；本文件只维护
// 「本会话内」的呈现态：哪些角色 agent 在跑、谁完成了、本会话 token 花了多少。
// 注册表只从 agent.spawn + turn.complete 事件建（workflow 的 agent 引擎不列名，$.agent.list() 不可靠——官方 fleet 同口径）。

export type RoleRow = {
  agentId: string
  /** 子代理类型（剥掉插件命名空间前缀，如 agile-dev:code-reviewer → code-reviewer） */
  role: string
  firstMs: number
  lastMs: number
  isDone: boolean
  inTok: number
  outTok: number
}

export type Timeline = {
  /** 本会话最近一次编排入口锚点：director | design | ui | quick（prompt.submit 文本匹配） */
  entry: string | null
  entryMs: number
  agents: Map<string, RoleRow>
  mainIn: number
  mainOut: number
}

export const newTimeline = (): Timeline => ({ entry: null, entryMs: 0, agents: new Map(), mainIn: 0, mainOut: 0 })

/** 角色 tye 剥插件命名空间前缀（agile-dev:architect → architect；裸名原样） */
export const roleOf = (subagentType: string): string => subagentType.split(':').at(-1) ?? subagentType

/** agent.spawn 启动一行（重复 agentId 幂等）；type 缺失记 unknown */
export function noteSpawn(tl: Timeline, agentId: string, subagentType: string | null, ms: number): void {
  if (agentId === '') return
  const held = tl.agents.get(agentId)
  if (held !== undefined) {
    held.lastMs = ms
    return
  }
  tl.agents.set(agentId, {
    agentId,
    role: subagentType !== null && subagentType !== '' ? roleOf(subagentType) : 'unknown',
    firstMs: ms,
    lastMs: ms,
    isDone: false,
    inTok: 0,
    outTok: 0,
  })
}

/** turn.complete：带 agentId 归到该角色（记完成 + token）；不带 = 主循环 token */
export function noteTurn(
  tl: Timeline,
  agentId: string | null,
  usage: { inputTokens: number; outputTokens: number } | null,
  ms: number,
): void {
  const inTok = usage?.inputTokens ?? 0
  const outTok = usage?.outputTokens ?? 0
  if (agentId === null || agentId === '') {
    tl.mainIn += inTok
    tl.mainOut += outTok
    return
  }
  const row = tl.agents.get(agentId)
  if (row === undefined) {
    // 重载窗口的子代理 turn（spawn 没观察到）——按 agentId 建行，类型如实 unknown
    tl.agents.set(agentId, { agentId, role: 'unknown', firstMs: ms, lastMs: ms, isDone: true, inTok, outTok })
    return
  }
  row.lastMs = ms
  row.isDone = true
  row.inTok += inTok
  row.outTok += outTok
}

/** prompt.submit 文本里的编排入口锚点：/agile-dev:director / /director 等形态 */
export function entryOf(text: string): string | null {
  const m = /\/(?:[\w-]+:)?(director|design|ui|quick)\b/.exec(text)
  return m !== null ? (m[1] ?? null) : null
}

export function noteEntry(tl: Timeline, entry: string, ms: number): void {
  tl.entry = entry
  tl.entryMs = ms
}

/** 活跃（未完成）角色行数 */
export const activeCountOf = (tl: Timeline): number => {
  let n = 0
  for (const row of tl.agents.values()) if (!row.isDone) n += 1
  return n
}

/** 会话 token 合计（主循环 + 全部子代理） */
export const tokensOf = (tl: Timeline): { inTok: number; outTok: number } => {
  let inTok = tl.mainIn
  let outTok = tl.mainOut
  for (const row of tl.agents.values()) {
    inTok += row.inTok
    outTok += row.outTok
  }
  return { inTok, outTok }
}

/** 最近完成的 N 行（按完成时间倒序），时间线呈现用 */
export function recentDoneOf(tl: Timeline, n: number): RoleRow[] {
  return [...tl.agents.values()]
    .filter(row => row.isDone)
    .sort((a, b) => b.lastMs - a.lastMs)
    .slice(0, Math.max(0, n))
}

/** 引擎 usage 形状（turn.complete 的 e.usage）→ 安全的 in/out；形状不对回 0 */
export function usageOf(raw: unknown): { inputTokens: number; outputTokens: number } {
  const shaped = typeof raw === 'object' && raw !== null ? (raw as Record<string, unknown>) : {}
  const num = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) && v > 0 ? Math.floor(v) : 0)
  return {
    inputTokens: num(shaped.input_tokens),
    outputTokens: num(shaped.output_tokens),
  }
}

/** 1.8k 式短 token 计数（呈现用） */
export const shortTok = (n: number): string => (n >= 1000 ? `${(n / 1000).toFixed(n >= 10000 ? 0 : 1)}k` : String(n))
