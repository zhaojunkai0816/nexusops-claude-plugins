import type { Engine, On, PluginOptions } from 'claude-code'

import { register as registerObservation, resultNotRun } from './register'

// —— 会话要点引擎（context-lifeguard F0；hooks.json 单模块装载的宿主入口）——
//
// 官方 hooks.json 的 modules 每插件至多一个模块（claude plugin validate 硬约束，本仓库
// CLI 实测拒绝第二项）——本文件即该唯一入口：register 先原样装配既有观测采集
// （./register，零改动复用），再装配 lifeguard 自身；两套 hook 同链各自行使，
// observe 语义互不影响。要点状态以本模块为唯一实例，消费面 import 本文件读取。
//
// 逐轮增量采集「本会话发生了什么值得记的事」，产出统一要点条目流（设计依据：
// docs/requirements/epic-context-lifeguard/ 的 design.md §2 F0 + feature-session-highlights
// 两 story）。只采集不呈现——条目流由后续消费面（临终托管 / 收束卡 / 后续件）经本模块
// 导出的查询 API 读取：同插件的 hooks 模块在同一进程加载，ES module 导入 './lifeguard.ts'
// 拿到的是同一模块实例，模块级条目数组天然跨文件共享（hooks.json 并列加载不隔离子模块）。
//
// 两半：
//   确定性采集（零模型成本）——tool.call 后置（await next 成功才记；deny 的调用没执行，
//   不产生任何条目）：
//     · 改动：Edit/Write/MultiEdit/NotebookEdit，按文件去重（同文件多轮只计一次）
//     · 测试状态：Bash 命中测试类命令形态；结果只认结构化 exitCode，判不了如实记
//       「结果未知」——绝不从输出文本猜（结果/归属如实是硬规则，不编造）
//     · 里程碑：TodoWrite 全部 completed（每会话一次闩锁，重复「全完成」不堆积）
//     · 决定（用户拍板）：AskUserQuestion 应答——确定性信号，不走语义
//   语义打标（可关、低成本）——turn.complete 频控触发 $.model.complete 单提示：
//     输入是自上次打标以来的增量线索（确定性信号行 + 近几轮回答摘要），不是全对话；
//     输出行「类别|归属|内容」防御解析，解析不了 / 调用失败 / 超时 → 该批语义条目
//     缺失不补（story-semantic AC4 静默），绝不编造。
//
// 条目字段：轮次号 / 类别 / 一句话内容 / 归属者（claude|user）/ 推断来源
// （deterministic|semantic，消费方与用户据此分辨可信度）。模块内只增不删；
// 条目只活本会话进程（v1 不落全局台账——epic §6「同源不双采」）。
// 重载容忍：模块状态即内存，mod 重载窗口丢标的轮次如实缺失、不补采（design §6-6，
// 内存态天然满足，无需任何补偿逻辑）。
//
// 红线同 register.ts：observe 型 next(e) 直通 + .catch fail-open + 全程 try/catch，
// 零阻塞零 stderr；$ 只传模块顶层函数；总开关关 → 零采集零模型调用。

/** 要点类别 */
export type HighlightCategory = '改动' | '测试状态' | '里程碑' | '决定' | '结论'

/** 归属者：claude=Claude 代做 / user=用户拍板（如实标注，不冒充） */
export type HighlightAttribution = 'claude' | 'user'

/** 推断来源：deterministic=确定性工具信号 / semantic=语义判定 */
export type HighlightSource = 'deterministic' | 'semantic'

/** 一条会话要点（F0 数据契约，消费方按此读） */
export type Highlight = {
  /** 轮次号：本会话第几个主循环轮（1 起；子代理轮不计数） */
  turn: number
  category: HighlightCategory
  /** 一句话内容 */
  text: string
  attribution: HighlightAttribution
  source: HighlightSource
}

/** 语义打标解析出的一条（入流前中间形态） */
export type SemanticItem = {
  category: '决定' | '结论'
  attribution: HighlightAttribution
  text: string
}

// —— 频控参数（模块常量，可调；ainmm-observation 报告反馈过频/过疏时改这里）——

/** 每多少个主循环轮至多做 1 次语义打标（5 = 100 轮长会话至多 20 次调用，成本有界） */
export const SEMANTIC_EVERY_N_TURNS = 5

/** 每会话语义打标调用上限（防极端长会话成本失控） */
export const SEMANTIC_MAX_PER_SESSION = 20

/** 单次打标至多采几条语义要点（防轰炸） */
export const SEMANTIC_MAX_ENTRIES_PER_TAG = 5

/** 语义打标用的小模型（alias，引擎按 small fast model 解析） */
export const SEMANTIC_MODEL = 'haiku'

/** 语义打标回复 token 上限（几行要点给足余量即可） */
export const SEMANTIC_MAX_TOKENS = 512

/** 语义提示的线索行上限（超出丢最旧——提示长度有界） */
const MAX_CUE_LINES = 40

/** 参与单次打标的最近回答摘要条数 */
const MAX_ANSWER_SNIPPETS = 3

/** 单条回答摘要截断长度（字符） */
const ANSWER_SNIPPET_CHARS = 200

/** 会话要点文本的命令/问答截断长度（字符） */
const TEXT_CLIP_CHARS = 80

// —— userConfig 开关（/config 面板；mod 在进程内，沿 register.ts 同款 options 读取——
//    userConfig 值由引擎填好传入，与 obs-capture.py 的 CLAUDE_PLUGIN_OPTION_* 环境变量
//    是同一官方载体的两种送达形态，进程内取 options 即一致选择）——

/** AINMM_LIFEGUARD_ENABLED 总开关；缺省 = 默认开，false 时整个模块静默不采 */
export function isEnabled(options: PluginOptions | undefined): boolean {
  return (options?.AINMM_LIFEGUARD_ENABLED ?? true) !== false
}

/** AINMM_LIFEGUARD_SEMANTIC 语义打标开关；缺省 = 默认开，关则只出确定性条目（降级不失效） */
export function isSemanticEnabled(options: PluginOptions | undefined): boolean {
  return (options?.AINMM_LIFEGUARD_SEMANTIC ?? true) !== false
}

// —— 纯函数（确定性判定，不摸模块状态；导出供测试与复用）——

/** 改动类工具（确定性「改动」信号的采集面） */
export function isEditTool(tool: string): boolean {
  return tool === 'Edit' || tool === 'Write' || tool === 'MultiEdit' || tool === 'NotebookEdit'
}

/** tool.call 的工具名：e 顶层 tool（真机形状）；非串返回空串 */
function toolNameOf(e: unknown): string {
  const t = (e as { tool?: unknown }).tool
  return typeof t === 'string' ? t : ''
}

/** tool.call 的目标文件：file_path / notebook_path（NotebookEdit），嵌套形状防御式兜底 */
export function filePathOf(e: unknown): string | undefined {
  const x = e as {
    file_path?: unknown
    notebook_path?: unknown
    input?: { file_path?: unknown; notebook_path?: unknown }
    tool_input?: { file_path?: unknown; notebook_path?: unknown }
  }
  const pick = (...vs: readonly unknown[]): string | undefined =>
    vs.find((v): v is string => typeof v === 'string' && v !== '')
  return pick(
    x.file_path,
    x.notebook_path,
    x.input?.file_path,
    x.input?.notebook_path,
    x.tool_input?.file_path,
    x.tool_input?.notebook_path,
  )
}

/** tool.call 的 Bash 命令串：e 顶层 command（真机形状），input.command/tool_input.command 防御式兜底 */
export function commandOf(e: unknown): string | undefined {
  const x = e as {
    command?: unknown
    input?: { command?: unknown }
    tool_input?: { command?: unknown }
  }
  if (typeof x.command === 'string') return x.command
  if (typeof x.input?.command === 'string') return x.input.command
  if (typeof x.tool_input?.command === 'string') return x.tool_input.command
  return undefined
}

/** 测试类命令形态（compound 命令整串匹配，mvn/gradle 的 test 目标用 [^&|;]* 约束在同段内） */
const TEST_COMMAND_PATTERNS: readonly RegExp[] = [
  /\bpytest\b(?!\.\w)/, // pytest / python3 -m pytest（不误匹配 pytest.ini）
  /\b(go|cargo)\stest\b/,
  /\b(npm|yarn|pnpm)(\srun)?\stest\b/,
  /\b(npx|yarn|pnpm)\s(jest|vitest)\b/,
  /\b(jest|vitest)\b(?!\.\w)/, // 直接二进制（不误匹配 jest.config.js）
  /\bmvn\b[^&|;]*\stest\b/,
  /\bgradlew?\b[^&|;]*\stest\b/,
  /\bmake\stest\b/,
]

/** 命中任一测试类命令形态即算测试命令 */
export function isTestCommand(command: string): boolean {
  return TEST_COMMAND_PATTERNS.some(p => p.test(command))
}

/**
 * 测试结果判定：只认结构化退出码（顶层 exitCode/exit_code，或 result 键下一层），
 * 0 = 过、非 0 = 败；判不了返回 undefined（调用方如实记「结果未知」）——
 * 绝不从 stdout/stderr 文本猜结果。
 */
export function testVerdictOf(nextResult: unknown): 'passed' | 'failed' | undefined {
  const exitCodeOf = (x: unknown): number | undefined => {
    if (x === null || typeof x !== 'object') return undefined
    const rec = x as Record<string, unknown>
    for (const k of ['exitCode', 'exit_code']) {
      const v = rec[k]
      if (typeof v === 'number') return v
    }
    return undefined
  }
  const top = exitCodeOf(nextResult)
  if (top !== undefined) return top === 0 ? 'passed' : 'failed'
  if (nextResult !== null && typeof nextResult === 'object') {
    const inner = exitCodeOf((nextResult as Record<string, unknown>).result)
    if (inner !== undefined) return inner === 0 ? 'passed' : 'failed'
  }
  return undefined
}

/** TodoWrite 全部完成时返回项数；部分完成/空清单/畸形一律 0（不误报里程碑）。
 *  todos 取值带 input/tool_input 兜底——引擎事件把工具参数包在 input 里（真机形状，
 *  顶层直挂只是测试驱动 convenience；Edit/Bash 取路径同款兜底）。 */
export function completedTodoCount(e: unknown): number {
  const x = e as {
    todos?: unknown
    input?: { todos?: unknown }
    tool_input?: { todos?: unknown }
  }
  const todos =
    x.todos ??
    (x.input !== null && typeof x.input === 'object' ? x.input.todos : undefined) ??
    (x.tool_input !== null && typeof x.tool_input === 'object' ? x.tool_input.todos : undefined)
  if (!Array.isArray(todos) || todos.length === 0) return 0
  let done = 0
  for (const t of todos) {
    const status = t !== null && typeof t === 'object' ? (t as { status?: unknown }).status : undefined
    if (status !== 'completed') return 0
    done += 1
  }
  return done
}

/** 语义频控门：距上次打标满 N 轮且本会话调用未超上限 */
export function semanticFrequencyAllows(turnsSinceLastTag: number, callsThisSession: number): boolean {
  return turnsSinceLastTag >= SEMANTIC_EVERY_N_TURNS && callsThisSession < SEMANTIC_MAX_PER_SESSION
}

/**
 * 解析语义打标回复：每行「类别|归属|内容」，归属 用户→user / Claude→claude；
 * 「无」、无归属或归属不明的行跳过——解析不了就不记（归属如实硬规则，绝不改写归属）。
 * 容错：全角｜归一、markdown 列表符剥离、内容里再出现 | 并回内容。
 */
export function parseSemanticReply(reply: string): SemanticItem[] {
  const out: SemanticItem[] = []
  for (const line of reply.replace(/｜/g, '|').split('\n')) {
    const s = line.trim().replace(/^[-*•]\s*/, '')
    if (s === '' || s === '无') continue
    const cut = s.indexOf('|')
    if (cut <= 0) continue
    const category = s.slice(0, cut).trim()
    if (category !== '决定' && category !== '结论') continue
    const rest = s.slice(cut + 1)
    const cut2 = rest.indexOf('|')
    if (cut2 < 0) continue
    const rawWho = rest.slice(0, cut2).trim()
    const attribution: HighlightAttribution | undefined =
      rawWho === '用户' ? 'user' : rawWho.toLowerCase() === 'claude' ? 'claude' : undefined
    if (attribution === undefined) continue
    const text = rest.slice(cut2 + 1).trim()
    if (text === '') continue
    out.push({ category, attribution, text })
  }
  return out
}

/** $.model.complete 的回复文本：本地 d.ts 是 string、测试文档形态是 { isAnswered, text }——双形态防御窄化 */
function replyTextOf(raw: unknown): string | undefined {
  if (typeof raw === 'string') return raw
  if (raw !== null && typeof raw === 'object') {
    const x = raw as { isAnswered?: unknown; text?: unknown }
    if (x.isAnswered === false) return undefined
    if (typeof x.text === 'string' && x.text !== '') return x.text
  }
  return undefined
}

function clip(s: string, max: number): string {
  return s.length <= max ? s : `${s.slice(0, max)}…`
}

// —— 模块级状态（会话级；会话切换哨兵清零。重载窗口丢失不补采，见文件头）——

// 状态挂 globalThis 符号槽：测试引擎对「插件入口（hooks.json 装载）」与「测试文件的
// import」各编译一份模块实例，模块作用域状态会分裂成两份（handler 写 A、断言读 B，
// 永远对不上）。挂 Symbol.for 全局槽后两份实例共享同一状态对象；运行时 mod 本就
// 单实例装载，此改动无额外副作用面。
type LifeguardStore = {
  entries: Highlight[]
  editedFiles: Set<string>
  cueLines: string[]
  answerSnippets: string[]
  turnNo: number
  turnsSinceTag: number
  semanticCalls: number
  milestoneLatched: boolean
  masterEnabled: boolean
  semanticOn: boolean
  /** 已对表的会话 id（undefined = 尚未见过事件；变化即会话切换信号） */
  knownSid: string | undefined
  dbg: string[]
}

const LIFEGUARD_STORE = Symbol.for('ainmm.lifeguard.store')

const S = ((globalThis as { [LIFEGUARD_STORE]?: LifeguardStore })[LIFEGUARD_STORE] ??=
  ((globalThis as { [LIFEGUARD_STORE]?: LifeguardStore })[LIFEGUARD_STORE] = {
    entries: [],
    editedFiles: new Set<string>(),
    cueLines: [],
    answerSnippets: [],
    turnNo: 0,
    turnsSinceTag: 0,
    semanticCalls: 0,
    milestoneLatched: false,
    masterEnabled: true,
    semanticOn: true,
    knownSid: undefined,
    dbg: [],
  }) as LifeguardStore)

/** 应用 userConfig 开关到模块状态（register 入口调用；导出给测试作同款切换入口） */
export function applyOptions(options: PluginOptions | undefined): void {
  S.masterEnabled = isEnabled(options)
  S.semanticOn = isSemanticEnabled(options)
}

function resetSessionState(): void {
  S.entries.length = 0
  S.editedFiles.clear()
  S.cueLines.length = 0
  S.answerSnippets.length = 0
  S.turnNo = 0
  S.turnsSinceTag = 0
  S.semanticCalls = 0
  S.milestoneLatched = false
}

/**
 * 会话切换哨兵：对表 $.session.id()，与已知不同（新会话 / /clear）→ 先清零会话级状态。
 * 替代 session.start hook——官方规则每插件的 session.start 无 matcher 只能注册一次
 * （已被观测采集占用，events.md「放在一个 hook 中」），事件首发对表语义等价且测试可驱动。
 * sid 拿不到（空串，瞬态失败）按同会话处理——宁可不清不可误清（静默红线）。
 */
async function ensureSameSession($: Engine): Promise<void> {
  const sid = await $.session.id().catch(() => '')
  if (sid === '') return
  if (S.knownSid !== undefined && sid !== S.knownSid) resetSessionState()
  S.knownSid = sid
}

// —— 查询 API（消费面入口：临终托管 / 收束卡等后续件 import 本模块读同一实例状态）——

/** 当前会话全部要点（只增流；返回副本，消费方改不动内部状态） */
export function allHighlights(): readonly Highlight[] {
  return [...S.entries]
}

/** 按类别筛要点 */
export function highlightsOf(category: HighlightCategory): readonly Highlight[] {
  return S.entries.filter(h => h.category === category)
}

/** 最近 N 条要点（n ≤ 0 给空） */
export function recentHighlights(n: number): readonly Highlight[] {
  return n <= 0 ? [] : S.entries.slice(-n)
}

// —— 条目与线索落账（纯状态操作，无 $）——

function addHighlight(
  category: HighlightCategory,
  text: string,
  attribution: HighlightAttribution,
  source: HighlightSource,
): void {
  S.entries.push({ turn: S.turnNo + 1, category, text, attribution, source })
}

function pushCue(line: string): void {
  S.cueLines.push(line)
  if (S.cueLines.length > MAX_CUE_LINES) S.cueLines.shift()
}

function pushAnswerSnippet(answer: string): void {
  const s = answer.trim()
  if (s === '') return
  S.answerSnippets.push(clip(s, ANSWER_SNIPPET_CHARS))
  if (S.answerSnippets.length > MAX_ANSWER_SNIPPETS) S.answerSnippets.shift()
}

/** AskUserQuestion 应答 → 决定条目（归属=用户拍板、来源=确定性，不走语义） */
function recordUserDecisions(e: unknown, nextResult: unknown): void {
  const questions = questionsOf(e)
  if (questions.length === 0) return
  const answers = answersOf(nextResult)
  for (const q of questions) {
    const a = answers[q]
    if (typeof a === 'string' && a !== '') {
      const text = `${clip(q, TEXT_CLIP_CHARS)} → ${clip(a, TEXT_CLIP_CHARS)}`
      addHighlight('决定', text, 'user', 'deterministic')
      pushCue(`用户拍板：${text}`)
    }
  }
}

/** AskUserQuestion 事件上的问题列表（元素可 questioning 对象或字符串，防御式取；
 *  questions 带 input/tool_input 兜底——同 completedTodoCount 的引擎包装形状） */
function questionsOf(e: unknown): string[] {
  const x = e as {
    questions?: unknown
    input?: { questions?: unknown }
    tool_input?: { questions?: unknown }
  }
  const qs =
    x.questions ??
    (x.input !== null && typeof x.input === 'object' ? x.input.questions : undefined) ??
    (x.tool_input !== null && typeof x.tool_input === 'object' ? x.tool_input.questions : undefined)
  if (!Array.isArray(qs)) return []
  const out: string[] = []
  for (const q of qs) {
    if (typeof q === 'string') {
      if (q !== '') out.push(q)
    } else if (q !== null && typeof q === 'object') {
      const t = (q as { question?: unknown }).question
      if (typeof t === 'string' && t !== '') out.push(t)
    }
  }
  return out
}

/** 应答表：next 结果顶层 answers，或 result 键下一层（引擎/桩形态不一，防御式取） */
function answersOf(nextResult: unknown): Record<string, unknown> {
  const dig = (x: unknown): Record<string, unknown> | undefined => {
    if (x === null || typeof x !== 'object') return undefined
    const rec = x as Record<string, unknown>
    if (rec.answers !== null && typeof rec.answers === 'object') {
      return rec.answers as Record<string, unknown>
    }
    return undefined
  }
  const inner = nextResult !== null && typeof nextResult === 'object'
    ? (nextResult as Record<string, unknown>).result
    : undefined
  return dig(nextResult) ?? dig(inner) ?? {}
}

/** 确定性信号采集（调用方已滤 deny 与总开关；单信号解析失败静默零条目） */
function recordToolCall(e: unknown, nextResult: unknown): void {
  const tool = toolNameOf(e)
  if (tool === 'AskUserQuestion') {
    recordUserDecisions(e, nextResult)
    return
  }
  if (isEditTool(tool)) {
    const file = filePathOf(e)
    if (file !== undefined && !S.editedFiles.has(file)) {
      S.editedFiles.add(file) // 同文件多轮反复改动只计一次（story-deterministic AC1）
      const text = `改动 ${file}`
      addHighlight('改动', text, 'claude', 'deterministic')
      pushCue(text)
    }
    return
  }
  if (tool === 'Bash') {
    const cmd = commandOf(e)
    if (cmd !== undefined && isTestCommand(cmd)) {
      const verdict = testVerdictOf(nextResult)
      const tail = verdict === 'passed' ? '通过' : verdict === 'failed' ? '失败' : '结果未知'
      const text = `跑测试命令「${clip(cmd, TEXT_CLIP_CHARS)}」——${tail}`
      addHighlight('测试状态', text, 'claude', 'deterministic')
      pushCue(text)
    }
    return
  }
  if (tool === 'TodoWrite') {
    const count = completedTodoCount(e)
    if (count > 0 && !S.milestoneLatched) {
      S.milestoneLatched = true // 每会话一个完成里程碑，重复「全完成」更新不堆积
      const text = `任务清单全部完成（${count} 项）——里程碑`
      addHighlight('里程碑', text, 'claude', 'deterministic')
      pushCue(text)
    }
  }
}

// —— 语义打标（$ 只在此顶层函数出现——validate 硬约束）——

const SEMANTIC_SYSTEM =
  '你是会话要点提取器。从给出的会话活动线索中提取「决定」或「结论」类要点。' +
  '只输出要点行，每行一条，格式严格为「类别|归属|内容」：类别只能是 决定 或 结论；' +
  '归属只能是 用户（用户拍板的决定）或 Claude（Claude 代做的决定或分析得出的结论）；' +
  '内容一句话，不超过 60 字。最多 5 条，按重要性取舍。没有值得记的就只输出：无'

/**
 * 一次语义打标：增量线索单提示 → 行格式解析入流。
 * fire-and-forget：失败/超时/解析不出 → 该批条目缺失不补，静默返回（AC4）。
 */
async function tagSemantically($: Engine, atTurn: number, cues: readonly string[]): Promise<void> {
  try {
    if (cues.length === 0) return
    const prompt = `以下是本会话自上次提取以来的活动线索（增量，非全对话）。请提取决定/结论要点：\n${cues.join('\n')}`
    const raw = await $.model.complete({
      model: SEMANTIC_MODEL,
      system: SEMANTIC_SYSTEM,
      prompt,
      maxTokens: SEMANTIC_MAX_TOKENS,
    })
    const reply = replyTextOf(raw)
    if (reply === undefined) return
    const picked = parseSemanticReply(reply).slice(0, SEMANTIC_MAX_ENTRIES_PER_TAG)
    for (const item of picked) {
      S.entries.push({
        turn: atTurn,
        category: item.category,
        text: item.text,
        attribution: item.attribution,
        source: 'semantic',
      })
    }
  } catch {
    // 静默红线：语义调用失败该批缺失不补（story-semantic AC4），不报错不阻塞
  }
}

/**
 * 注册 lifeguard 的 hook：两个事件全部纯 observe——next(e) 直通在后、.catch fail-open、
 * 全程 try/catch 静默；不注册命令、不碰 UI、不起进程，总开关关时零副作用。
 * 单模块装载：先装配既有观测采集（./register 原样复用），再装配本引擎。
 * 会话复位走事件首发的会话哨兵（ensureSameSession），不占 session.start——官方规则
 * 该事件无 matcher 每插件只能注册一次，已归既有观测采集。
 */
export function register(on: On, options: PluginOptions | undefined) {
  registerObservation(on, options)
  applyOptions(options)

  // 确定性采集：next 直通在后；deny 的调用没执行不记；单轮采集失败该轮条目如实缺失
  // matcher-ful 全匹配（{tool:/.*/}）：与观测采集的 {tool:'Bash'} 多路共存——
  // register.ts session.start 备案同款结论（matcher-ful 声明保证多路 hook 合法共存）。
  on('tool.call', { tool: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      if (S.masterEnabled && !resultNotRun(result)) {
        await ensureSameSession($)
        recordToolCall(e, result)
      }
    } catch {
      // 静默红线：不阻塞工具调用
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 轮次收尾：主循环轮计数 + 频控触发语义打标（fire-and-forget，不占事件链延迟）。
  // 子代理轮（带 agentId）不计数不打标——「轮次」按主循环会话轮口径。
  // matcher { turnId: /.*/ } 覆盖全部轮：官方规则同一事件无 matcher 只能注册一次
  // （已被观测采集占用），以可区分 matcher 声明本引擎的第二路消费。
  on('turn.complete', { turnId: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      if (S.masterEnabled && e.agentId === undefined) {
        await ensureSameSession($)
        if (!e.isAborted && typeof e.answer === 'string') pushAnswerSnippet(e.answer)
        S.turnNo += 1
        S.turnsSinceTag += 1
        if (
          S.semanticOn &&
          semanticFrequencyAllows(S.turnsSinceTag, S.semanticCalls) &&
          (S.cueLines.length > 0 || S.answerSnippets.length > 0)
        ) {
          S.semanticCalls += 1
          S.turnsSinceTag = 0
          const atTurn = S.turnNo // 刚完成的这一轮（条目轮次与线索批次对齐）
          const cues = [...S.cueLines, ...S.answerSnippets.map(s => `答：${s}`)]
          S.cueLines.length = 0 // 线索随批次消费：打标后清零，下批只含增量（失败不回补，见 tagSemantically）
          S.answerSnippets.length = 0
          void tagSemantically($, atTurn, cues)
        }
      }
    } catch {
      // 静默红线
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))
}

