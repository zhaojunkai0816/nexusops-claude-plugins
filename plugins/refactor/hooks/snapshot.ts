// —— refactor mod 数据层：一切事实读自 .claude/refactor/<name>/ 状态文件，读不到就显示缺失，不推断 ——
//
// 判定真相源是 VERIFICATION.json（scripts/proof_pack.py 按固定规则算）；UNITS.md 台账的判定列
// 只在其缺失时呈现。门②计划批准与门③证明签收没有确定性文件标记（人手勾），面板只指路文件，
// 不替人判状态——与 /refactor:status 的「文件缺失如实标未产，不臆造」同一口径。
//
// 敌意输入纪律：状态文件可能由模型写过，单行截断到 MAX_LINE 再匹配，防退化正则冻结 hooks 环境。

/** 工作区状态目录（相对会话 cwd；Host 侧已按 cwd 根化） */
export const REFACTOR_DIR = '.claude/refactor'

/** 单行解析上限：一行十万字符必须瞬间可弃 */
export const MAX_LINE = 2_000

/** 目录项（引擎 $.fs.list 调用侧的元素形状） */
export type FsEntry = { name: string; kind: 'file' | 'dir' | 'other'; size: number; isLink?: boolean }

/** stat 结果（引擎 $.fs.stat 调用侧的形状子集） */
export type FsStat = { kind: 'file' | 'dir' | 'other'; size: number; mtimeMs: number; isLink?: boolean }

/**
 * 引擎 fs 的窄接口——调用侧形状：read 直接回文本（缺失/超限 reject）、list 回条目数组、
 * exists 回布尔、stat 回元数据。`{value}/{deny}` 信封是事件应答侧的形状，引擎在中间解包。
 */
export type HostFs = {
  read(path: string): Promise<string>
  list(path?: string): Promise<FsEntry[]>
  exists(path: string): Promise<boolean>
  stat(path: string): Promise<FsStat>
}

/** mtime 键控文本缓存：mtime 变了自动失效，无须手工失配 */
export type SnapshotCache = Map<string, { mtimeMs: number; text: string }>

export const linesOf = (text: string): string[] =>
  text.split('\n').map(line => (line.length > MAX_LINE ? line.slice(0, MAX_LINE) : line))

const readTextOf = async (fs: HostFs, path: string): Promise<string | null> => {
  try {
    return await fs.read(path)
  } catch {
    return null
  }
}

const existsOf = async (fs: HostFs, path: string): Promise<boolean> => {
  try {
    return (await fs.exists(path)) === true
  } catch {
    return false
  }
}

async function cachedTextOf(fs: HostFs, cache: SnapshotCache, path: string): Promise<string | null> {
  let mtimeMs: number
  try {
    const meta = await fs.stat(path)
    if (meta.kind !== 'file') return null
    mtimeMs = meta.mtimeMs
  } catch {
    return null
  }
  const hit = cache.get(path)
  if (hit !== undefined && hit.mtimeMs === mtimeMs) return hit.text
  const text = await readTextOf(fs, path)
  if (text === null) return null
  cache.set(path, { mtimeMs, text })
  return text
}

// —— 纯解析（导出供测试）——

export type TrackKey = 'uplift' | 'transform' | 'reimagine' | 'unknown'

export const TRACK_LABELS: Record<TrackKey, string> = {
  uplift: '同栈升版',
  transform: '保真重构',
  reimagine: '新架构重建',
  unknown: '轨未判',
}

/** INTENT.md 的「轨：transform」行 → 轨键；没有这行 → unknown（与 proof_pack.parse_track 同口径） */
export function parseTrack(text: string | null): TrackKey {
  if (text === null) return 'unknown'
  for (const line of linesOf(text)) {
    const m = /轨\s*[:：]\s*(uplift|transform|reimagine)/i.exec(line)
    if (m !== null) return m[1] as TrackKey
  }
  return 'unknown'
}

/** 首 个 H1 标题文本（INTENT/PLAN 的目标一句话）；没有 → null */
export function titleOf(text: string | null): string | null {
  if (text === null) return null
  for (const line of linesOf(text)) {
    const m = /^#\s+(?!#)(.+)/.exec(line.trim())
    if (m !== null) return m[1]?.trim() ?? null
  }
  return null
}

export type RuleStat = {
  total: number
  /** 待人工确认（门①留白数） */
  pending: number
  /** 已确认 + 已修正（进证明对照） */
  confirmed: number
  rejected: number
  /** 待确认里的 P0（阻塞门①的关键数） */
  p0Pending: number
}

/**
 * BUSINESS_RULES.md 卡片统计：### RULE-NNN: 标题 开卡，卡内 `- 优先级：P0` / `- 状态：待人工确认`。
 * 没写状态字段的卡按流程默认「待人工确认」计（提取后未过门①）。
 */
export function parseRules(text: string | null): RuleStat | null {
  if (text === null) return null
  const stat: RuleStat = { total: 0, pending: 0, confirmed: 0, rejected: 0, p0Pending: 0 }
  // 逐卡累积，卡结束（下一个标题行或文件尾）时结算——不在行间做增减，避免负数
  let card: { isP0: boolean; status: string | null } | null = null

  const flush = (): void => {
    if (card === null) return
    stat.total += 1
    if (card.status === null || card.status === '待人工确认') {
      stat.pending += 1
      if (card.isP0) stat.p0Pending += 1
    } else if (card.status === '已确认' || card.status === '已修正') {
      stat.confirmed += 1
    } else if (card.status === '已否决') {
      stat.rejected += 1
    }
    card = null
  }

  for (const raw of linesOf(text)) {
    const line = raw.trim()
    if (/^#{1,3}\s/.test(line)) {
      flush()
      if (/^###\s+RULE-\d+\b/.test(line)) card = { isP0: false, status: null }
      continue
    }
    if (card === null) continue
    const prio = /^[-*]\s*优先级\s*[:：]\s*P0\b/.exec(line)
    if (prio !== null) card.isP0 = true
    const status = /^[-*]\s*状态\s*[:：]\s*(待人工确认|已确认|已修正|已否决)/.exec(line)
    if (status !== null) card.status = status[1] ?? null
  }
  flush()
  return stat.total > 0 ? stat : null
}

export type UnitRow = {
  unit: string
  files: string[]
  /** 台账状态：pending / executing / verified / proven */
  status: string
  /** 台账判定列（大写）；VERIFICATION.json 在场时被脚本判定盖过 */
  verdict: string
  commit: string
}

/** UNITS.md 台账表 → 行数组；解析不出任何行 → null（与 proof_pack.parse_units_md 同口径） */
export function parseUnits(text: string | null): UnitRow[] | null {
  if (text === null) return null
  const rows: UnitRow[] = []
  for (const raw of linesOf(text)) {
    const line = raw.trim()
    if (!line.startsWith('|')) continue
    const cells = line
      .replace(/^\|/, '')
      .replace(/\|$/, '')
      .split('|')
      .map(c => c.trim())
    if (cells.length < 5) continue
    const head = cells[0] ?? ''
    if (head === 'Unit' || head === '单元' || /^[:\s—-]*$/.test(head)) continue
    const files = (cells[1] ?? '')
      .split(/[,，;；]/)
      .map(f => f.trim())
      .filter(f => f !== '')
    rows.push({
      unit: head,
      files,
      status: (cells[2] ?? '').toLowerCase(),
      verdict: (cells[3] ?? '').toUpperCase(),
      commit: cells[4] ?? '',
    })
  }
  return rows.length > 0 ? rows : null
}

export type ProofEntry = { verdict: string; reason: string | null }

export type Verification = {
  date: string
  proven: number
  partly: number
  not: number
  /** 工作区级原因（老仓脏 / HEAD 变化等）——施加在全部单元上 */
  workspaceReasons: string[]
  /** 单元 id → 脚本判定 + 首条原因 */
  byUnit: Map<string, ProofEntry>
}

/** VERIFICATION.json（proof_pack.py 产物）→ 面板判定视图；形状不对如实返回 null，不猜 */
export function parseVerification(text: string | null): Verification | null {
  if (text === null) return null
  let data: unknown
  try {
    data = JSON.parse(text)
  } catch {
    return null
  }
  if (typeof data !== 'object' || data === null) return null
  const root = data as Record<string, unknown>
  const summary = shaped(root.summary)
  const unitsRaw = shaped(root.units)
  const byUnit = new Map<string, ProofEntry>()
  if (unitsRaw !== null) {
    for (const [id, value] of Object.entries(unitsRaw)) {
      const entry = shaped(value)
      if (entry === null) continue
      const verdict = typeof entry.verdict === 'string' ? entry.verdict : ''
      if (verdict === '') continue
      const reasons = Array.isArray(entry.reasons) ? entry.reasons : []
      const first = reasons.length > 0 ? shaped(reasons[0]) : null
      const reason = first !== null && typeof first.reason === 'string' ? first.reason : null
      byUnit.set(id, { verdict, reason })
    }
  }
  const workspaceRaw = shaped(root.workspace)
  const workspaceReasons: string[] = []
  if (workspaceRaw !== null && Array.isArray(workspaceRaw.reasons)) {
    for (const item of workspaceRaw.reasons) {
      const shapedItem = shaped(item)
      if (shapedItem !== null && typeof shapedItem.reason === 'string') workspaceReasons.push(shapedItem.reason)
    }
  }
  const num = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) ? v : 0)
  return {
    date: typeof root.date === 'string' ? root.date : '',
    proven: num(summary?.proven),
    partly: num(summary?.partly),
    not: num(summary?.not),
    workspaceReasons,
    byUnit,
  }
}

function shaped(v: unknown): Record<string, unknown> | null {
  return typeof v === 'object' && v !== null ? (v as Record<string, unknown>) : null
}

export type Stage = { label: string; isDone: boolean; detail?: string }

export type Snapshot = {
  name: string
  track: TrackKey
  /** 一句目标（INTENT H1）——有就显示 */
  title: string | null
  /** 阶段轨道：产物在即算数（与 /refactor:status「在 = 对应阶段有产出」同口径） */
  stages: Stage[]
  rules: RuleStat | null
  units: UnitRow[]
  verify: Verification | null
  /** 下一步精确命令（镜像 /refactor:status 的推进语义）；null = 全链已证明待签收 */
  next: { text: string; reason: string } | null
}

/** 列出 .claude/refactor/ 下的工作区名（目录）；目录不存在 → 空数组 */
export async function discoverWorkspaces(fs: HostFs): Promise<string[]> {
  try {
    const entries = await fs.list(REFACTOR_DIR)
    return entries
      .filter(entry => entry.kind === 'dir')
      .map(entry => entry.name)
      .sort()
  } catch {
    return []
  }
}

/** 读一个工作区的完整快照；工作区目录不存在 → null */
export async function readSnapshot(fs: HostFs, cache: SnapshotCache, name: string): Promise<Snapshot | null> {
  const base = `${REFACTOR_DIR}/${name}`
  if (!(await existsOf(fs, base))) return null

  const [intentText, assessmentIn, rulesText, planIn, unitsText, baselineIn, verifyText] = await Promise.all([
    cachedTextOf(fs, cache, `${base}/INTENT.md`),
    existsOf(fs, `${base}/ASSESSMENT.md`),
    cachedTextOf(fs, cache, `${base}/BUSINESS_RULES.md`),
    existsOf(fs, `${base}/PLAN.md`),
    cachedTextOf(fs, cache, `${base}/UNITS.md`),
    existsOf(fs, `${base}/evidence/baseline.json`),
    cachedTextOf(fs, cache, `${base}/VERIFICATION.json`),
  ])

  const track = parseTrack(intentText)
  const rules = parseRules(rulesText)
  const units = parseUnits(unitsText) ?? []
  const verify = parseVerification(verifyText)

  const provenRows = units.filter(row => row.status === 'proven').length
  const stages: Stage[] = [
    { label: '意图', isDone: intentText !== null },
    { label: '盘点', isDone: assessmentIn },
    { label: '规则', isDone: rulesText !== null },
    { label: '计划', isDone: planIn },
    { label: '基线', isDone: baselineIn },
    { label: '执行', isDone: units.length > 0 && provenRows === units.length, detail: `${provenRows}/${units.length}` },
    { label: '验证', isDone: verify !== null && verify.not === 0 && verify.proven + verify.partly + verify.not > 0 },
  ]

  return {
    name,
    track,
    title: titleOf(intentText),
    stages,
    rules,
    units,
    verify,
    next: nextOf(intentText !== null, rules, planIn, units, verify, name),
  }
}

/** 下一步精确命令——镜像 /refactor:status 的推进语义，一条可粘贴命令 + 一行理由 */
function nextOf(
  hasIntent: boolean,
  rules: RuleStat | null,
  hasPlan: boolean,
  units: UnitRow[],
  verify: Verification | null,
  name: string,
): { text: string; reason: string } | null {
  if (!hasIntent) return { text: '/refactor:start <目标>', reason: '还没有重构工作区——从意图开始' }
  if (rules === null) return { text: '/refactor:start 继续从盘点开始', reason: '意图已定，接续盘点与规则提取' }
  if (rules.pending > 0) {
    return {
      text: '/refactor:start 继续过规则门',
      reason: `规则待人工确认 ${rules.pending} 条${rules.p0Pending > 0 ? `（P0 ${rules.p0Pending} 条）` : ''}——过门才进计划`,
    }
  }
  const allProven = units.length > 0 && units.every(row => row.status === 'proven')
  if (verify !== null) {
    if (verify.not > 0) return { text: `/refactor:verify ${name}`, reason: `有 ${verify.not} 个单元未证明——回炉后重验（建议新会话）` }
    if (allProven) return null // 全部已证明：门③签收是人的动作，面板不代答
  }
  if (!hasPlan && units.length === 0) return { text: '/refactor:start 继续', reason: '计划未产出，续跑到计划阶段' }
  if (!allProven && units.length > 0) return { text: '/refactor:start 继续', reason: `执行中——${provenCount(units)}/${units.length} 单元已过门` }
  if (units.length === 0) return { text: '/refactor:start 继续', reason: '计划已出，基线与执行未启动' }
  return { text: `/refactor:verify ${name}`, reason: '台账齐了，跑独立验证出证明（建议新会话）' }
}

const provenCount = (units: UnitRow[]): number => units.filter(row => row.status === 'proven').length

/** 单元呈现判定：脚本判定（VERIFICATION.json）优先，缺则台账判定列，再缺则空 */
export function verdictOf(row: UnitRow, verify: Verification | null): string {
  const proof = verify?.byUnit.get(row.unit)
  if (proof !== undefined) return proof.verdict
  return row.verdict
}

/** 单元未证明的首条原因（脚本产物里有），没有 → null */
export function reasonOf(row: UnitRow, verify: Verification | null): string | null {
  const proof = verify?.byUnit.get(row.unit)
  return proof?.reason ?? null
}
