// —— agile-dev mod 数据层：交付状态全部读自 .claude/delivery/<id>/ 状态文件，读不到就显示缺失，不推断 ——
//
// 状态语义与 skills/agile-delivery-flow/references/delivery-workspace.md 同口径：
//   INTENT.md 文头 frontmatter 的 status（active | blocked | done）是确定性交付状态；
//   TASKS.md 是唯一进度源（列：单元 | 名称 | 状态 | 提交 sha | 门控 | 证据 | 轮次 | 隔离 | 会话 | 备注；
//   状态 done / wip / wip(uncertain) / blocked；门控三态 PASS / FAIL(原因) / SKIP(原因)）；
//   SUMMARY.md 落各门 verdict（PASS / CONDITIONAL_PASS / FAIL / block / SKIP + 计数）。
// 门控 verdict 只认白名单词，提取不到就如实显示缺失——面板不替主会话判阶段（投影回退事实是既有裁定）。
//
// 敌意输入纪律：状态文件由模型写过，单行截断到 MAX_LINE 再匹配，防退化正则冻结 hooks 环境。

/** 交付工作空间目录（相对会话 cwd；Host 侧已按 cwd 根化） */
export const DELIVERY_DIR = '.claude/delivery'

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

export type IntentMeta = {
  title: string | null
  /** INTENT frontmatter 的 status：active | blocked | done | null（未记） */
  status: 'active' | 'blocked' | 'done' | null
  risk: string | null
  feature: string | null
}

export const STATUS_WORDS: Record<string, string> = {
  active: '进行中',
  blocked: '受阻',
  done: '已完成',
}

/** INTENT.md 文头 frontmatter（--- 包裹的 key: value 行）→ 交付元数据；无 frontmatter → 全 null */
export function parseIntents(text: string | null): IntentMeta {
  const meta: IntentMeta = { title: null, status: null, risk: null, feature: null }
  if (text === null) return meta
  let inFront = false
  for (const raw of linesOf(text)) {
    const line = raw.trim()
    if (line === '---') {
      if (inFront) break
      inFront = true
      continue
    }
    if (!inFront || line === '') continue
    const m = /^(title|status|risk|feature)\s*:\s*(.+)$/.exec(line)
    if (m === null) continue
    const value = (m[2] ?? '').trim()
    if (m[1] === 'title') meta.title = value
    else if (m[1] === 'status') meta.status = value === 'active' || value === 'blocked' || value === 'done' ? value : null
    else if (m[1] === 'risk') meta.risk = value
    else if (m[1] === 'feature') meta.feature = value
  }
  return meta
}

export type UnitRow = {
  unit: string
  name: string
  /** 台账状态：done / wip / wip(uncertain) / blocked / ''（未填） */
  status: string
  commit: string
  /** 门控列原文（spec·quality·test 三段），PASS / FAIL(原因) / SKIP(原因) */
  gates: string
  /** 返工轮次（>0 时面板显示） */
  rounds: string
}

/** 门控列三态里的 verdict 词（白名单原样） */
export type GateVerdict = 'PASS' | 'CONDITIONAL_PASS' | 'FAIL' | 'block' | 'SKIP'

/**
 * TASKS.md 表（唯一进度源）→ 行数组。列索引按表头关键字定位（单元/名称/状态/提交/门控），
 * 不数固定列位——列序漂移不炸。解析不出表头或数据行 → null。
 */
export function parseTasks(text: string | null): UnitRow[] | null {
  if (text === null) return null
  let cols: { unit: number; name: number; status: number; commit: number; gates: number; rounds: number } | null = null
  const rows: UnitRow[] = []
  for (const raw of linesOf(text)) {
    const line = raw.trim()
    if (!line.startsWith('|')) continue
    const cells = line
      .replace(/^\|/, '')
      .replace(/\|$/, '')
      .split('|')
      .map(c => c.trim())
    if (cols === null) {
      const at = (keyword: string): number => cells.findIndex(c => c.includes(keyword))
      const unit = at('单元')
      const status = at('状态')
      if (unit < 0 || status < 0) continue
      cols = { unit, name: at('名称'), status, commit: at('提交'), gates: at('门控'), rounds: at('轮次') }
      continue
    }
    if (/^[:\s—-]*$/.test(cells[0] ?? '')) continue
    const at = (index: number): string => (index >= 0 ? (cells[index] ?? '') : '')
    const unit = at(cols.unit)
    if (unit === '') continue
    rows.push({
      unit,
      name: cols.name >= 0 ? at(cols.name) : '',
      status: at(cols.status).toLowerCase(),
      commit: at(cols.commit),
      gates: at(cols.gates),
      rounds: cols.rounds >= 0 ? at(cols.rounds) : '',
    })
  }
  return rows.length > 0 ? rows : null
}

/** 门控 verdict 词白名单（SUMMARY 与 TASKS 门控列共用）；不认的词返回 null 不猜 */
export function verdictWordOf(text: string): GateVerdict | null {
  const m = /(CONDITIONAL_PASS|PASS|FAIL|block|SKIP)\b/.exec(text)
  if (m === null) return null
  const word = m[1] ?? ''
  return word === 'PASS' || word === 'CONDITIONAL_PASS' || word === 'FAIL' || word === 'block' || word === 'SKIP' ? word : null
}

export type GateLine = { gate: string; verdict: GateVerdict }

/**
 * SUMMARY.md → 各门 verdict 行。只认「门关键词 + 白名单 verdict 词」同行的形状；
 * 提取不到的如实缺失——面板不猜门的结论。
 */
export function parseSummaryVerdicts(text: string | null): GateLine[] {
  if (text === null) return []
  const out: GateLine[] = []
  for (const raw of linesOf(text)) {
    const line = raw.trim()
    const m = /(产品|合规|代码|质量|QA|安全|UX|部署|验收|测试设计|评审)[^|\n]{0,16}?(CONDITIONAL_PASS|PASS|FAIL|block|SKIP)\b/.exec(line)
    if (m === null) continue
    const gate = (m[1] ?? '').trim()
    const verdict = verdictWordOf(m[2] ?? '')
    if (gate === '' || verdict === null) continue
    out.push({ gate, verdict })
  }
  return out
}

export type Stage = { label: string; isDone: boolean; detail?: string }

export type DeliverySnapshot = {
  id: string
  intent: IntentMeta
  stages: Stage[]
  tasks: UnitRow[]
  verdicts: GateLine[]
  /** 下一步精确命令；null = 已完成（面板只陈述状态不代答） */
  next: { text: string; reason: string } | null
}

/** 总览行：一交付一行（面板「全部交付」区数据源） */
export type DeliveryRow = { id: string; title: string; statusWord: string; done: number; total: number }

/** 全部交付的总览（每卡读 INTENT + TASKS，mtime 缓存；上限 30 张，更早的以 more 表示） */
export async function listDeliveryRows(fs: HostFs, cache: SnapshotCache, ids: readonly string[]): Promise<{ rows: DeliveryRow[]; more: number }> {
  const CAP = 30
  const recent = [...ids].slice(-CAP) // 时间戳字典序=时间序，取最近的
  const rows: DeliveryRow[] = []
  for (const id of recent) {
    const base = `${DELIVERY_DIR}/${id}`
    const [intentText, tasksText] = await Promise.all([cachedTextOf(fs, cache, `${base}/INTENT.md`), cachedTextOf(fs, cache, `${base}/TASKS.md`)])
    const intent = parseIntents(intentText)
    const tasks = parseTasks(tasksText) ?? []
    const done = tasks.filter(row => row.status === 'done').length
    rows.push({
      id,
      title: intent.title ?? id,
      statusWord: intent.status !== null ? (STATUS_WORDS[intent.status] ?? intent.status) : '状态未记',
      done,
      total: tasks.length,
    })
  }
  return { rows, more: Math.max(0, ids.length - recent.length) }
}

/** 列出 .claude/delivery/ 下的交付 id（目录，时间戳字典序=时间序）；目录不存在 → 空数组 */
export async function discoverDeliveries(fs: HostFs): Promise<string[]> {
  try {
    const entries = await fs.list(DELIVERY_DIR)
    return entries
      .filter(entry => entry.kind === 'dir')
      .map(entry => entry.name)
      .sort()
  } catch {
    return []
  }
}

/** 读一个交付的快照；目录不存在 → null */
export async function readDelivery(fs: HostFs, cache: SnapshotCache, id: string): Promise<DeliverySnapshot | null> {
  const base = `${DELIVERY_DIR}/${id}`
  if (!(await existsOf(fs, base))) return null

  const [intentText, planIn, tasksText, summaryText] = await Promise.all([
    cachedTextOf(fs, cache, `${base}/INTENT.md`),
    existsOf(fs, `${base}/PLAN.md`),
    cachedTextOf(fs, cache, `${base}/TASKS.md`),
    cachedTextOf(fs, cache, `${base}/SUMMARY.md`),
  ])

  const intent = parseIntents(intentText)
  const tasks = parseTasks(tasksText) ?? []
  const verdicts = parseSummaryVerdicts(summaryText)
  const doneN = tasks.filter(row => row.status === 'done').length

  const stages: Stage[] = [
    { label: '意图', isDone: intentText !== null },
    { label: '方案', isDone: planIn },
    { label: '执行', isDone: tasks.length > 0 && doneN === tasks.length, detail: `${doneN}/${tasks.length}` },
    { label: '汇总', isDone: summaryText !== null },
  ]

  return { id, intent, stages, tasks, verdicts, next: nextOf(intent.status, tasks, verdicts, id) }
}

/** 下一步精确命令（诚实口径：FAIL/block → 续跑返工；执行中 → 续跑；已完成 → null 不代答） */
function nextOf(
  status: IntentMeta['status'],
  tasks: UnitRow[],
  verdicts: GateLine[],
  id: string,
): { text: string; reason: string } | null {
  if (status === 'done') return null
  const bad = verdicts.filter(v => v.verdict === 'FAIL' || v.verdict === 'block')
  if (bad.length > 0) {
    return { text: `/agile-dev:director 继续 ${id}`, reason: `${bad.length} 道门未过（${bad.map(v => v.gate).join('、')}）——续跑返工` }
  }
  const doneN = tasks.filter(row => row.status === 'done').length
  if (tasks.length > 0 && doneN < tasks.length) {
    return { text: `/agile-dev:director 继续 ${id}`, reason: `执行中——${doneN}/${tasks.length} 单元完成，从首个未完成单元续接` }
  }
  if (status !== null) return null
  return { text: `/agile-dev:director 继续 ${id}`, reason: '交付状态未记（INTENT status 留白）——续跑收尾' }
}

/** 单元呈现判定词（人话）：从门控列取第一个白名单词；没有 → null */
export function unitVerdictOf(row: UnitRow): GateVerdict | null {
  return verdictWordOf(row.gates)
}
