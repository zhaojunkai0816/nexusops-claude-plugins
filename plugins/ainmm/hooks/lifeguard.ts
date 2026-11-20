import type { Engine, On, PluginOptions } from 'claude-code'

import { register as registerObservation, resolvePython, resultNotRun } from './register'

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
// F1 会话资源仪表（story-water-level / full-warning / budget-line / usage-panel）叠加在
// 同一宿主上，数据走管道甲（$.session.usage 主口径）：`session.measure` 事件每轮推送
// 免轮询（matcher-ful 声明）+ `turn.complete` 兜底驱动——
//   · 水位常亮状态行：$.ui.status 本插件自有行，与图谱状态行各一行并存（平台默认语义，
//     零图谱改造）；<70% 常态、70–85% ⚠ 警示（status 样式属性 d.ts 未提供，文案标记兜底）、
//     ≥85% 临终（含预计剩余轮数）；健康也常亮（undefined 才清行），数据缺失保持上一已知
//     状态不弹错。
//   · 将满预警：85% 跨越一次 toast（估算 = 压缩线余量 ÷ 近 5 轮平均增量向下取整，增量
//     样本 <3 轮不给数字）；回落超 10 个百分点或压缩后才允许再警；压缩本身不弹任何东西。
//   · 任务预算线：按项目（cwd）跨会话累计存 $.store（预算值 + 逐轮累计，自设定时起算）；
//     90% 状态行提示、100% 一次 toast（各自每会话至多一次）；开局超线首刷即呈现；
//     /ainmm-lifeguard 命令（预算 <tokens> / 清除预算）与面板按钮两条等价入口。
//   · 水位详情面板：/ainmm-lifeguard 开 Pane（复用 /ainmm-report 范式）——水位 + 逐轮
//     消耗曲线（▎=压缩点）+ 近 5 轮平均增量 + 套餐额度余量 + 预算行与按钮；区块数据
//     缺失「暂无数据」降级；面板数据仅活当前会话进程（与 /ainmm-report 同源不双采，
//     那边跨会话历史聚合、这边当前会话实时，本件数据不落全局台账）。
//
// F2 临终记忆托管（story-deathbed-custody / draft-confirmation）叠加在同水位档位上：
//   · 触发：85% 跨越点（与将满预警同一激活周期额度）——若有可托条目，用 $.model.complete
//     （同 F0 语义打标的 haiku 单提示）把要点条目（决定/结论/里程碑为主）压缩成候选草稿
//     存 S.draft；无事可托不提示只预警（AC4）；生成失败/解析不出静默放弃、条目保留（AC6）。
//   · 呈现：一次 toast「上下文将满 · 本会话有 N 条未沉淀结论」+ 自动摆出 lifeguard 面板
//     （临终高优允许自动摆，取舍已备案）；已有未入册草稿时复用同一草稿不再烧模型
//     （压缩后草稿保留，下一临终窗口同一草稿再提示——story-hook-fallback AC3）。
//   · 确认入册：面板草稿区块逐条勾选 + [入册][忽略]；[入册] 仅勾选项经 $.process.run
//     调 scripts/memory-candidate.py 写项目记忆候选（cwd/.claude/memory/ + MEMORY.md 索引）；
//     零勾选面板内提示不写入（AC6）；写入失败面板内如实反馈、草稿保留可重试（AC5）；
//     已入册条目标记 S.confirmedTexts 不再进后续草稿。
//   · 红线：未经 [入册] 确认的任何条目绝不写文件——自动通路（压缩随行）同样只进压缩摘要。
//
// F3 收束战绩卡（story-wrapup-toast / wrapup-detail）：session.compact（压缩前可见）与
//   session.end（如实发，退出场景可见窗口无保证——备案）各在收束时刻快照一次：
//   toast 一行「会话收束：N 分钟 · N 轮 · N tokens · 改动 N 文件」（时长=会话首事件起算、
//   轮次=turnNo、token=管道甲逐轮正增量累计、改动数=改动去重集大小；缺失项标 - 不编造）；
//   用量侧全缺/聚合失败不弹卡不弹错（AC3）；乙侧（要点）失败卡照出、字段标 -（AC4）；
//   详单存 S.lastWrapup 挂面板「最近收束」区块，新会话随 S 复位如实空白。
//
// S8 压缩随行（story-hook-fallback，v2.2 改道通路）：session.compact hook 内先同步计算
//   随行注入（读 S 廉价）——未入册草稿存在时 next({...e, instructions}) 把要点清单作为
//   摘要保留指令注入（instructions = 原指令 + 「请在压缩摘要中完整保留」块）；无条目原样
//   next（AC4）；注入失败静默原样（AC5）——压缩绝不被阻塞/延迟/拦截（这是回答改写，
//   不是拦截，observe 直通红线的唯一语义例外）；随行只影响摘要内容，绝不写记忆。
//
// 红线同 register.ts：observe 型 next(e) 直通 + .catch fail-open + 全程 try/catch，
// 零阻塞零 stderr；$ 只传模块顶层函数；总开关关 → 零采集零模型调用零 UI。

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

/** 临终草稿的一条（面板勾选态随条目走；入册 = 勾选项写项目记忆候选） */
export type DraftItem = {
  category: HighlightCategory
  attribution: HighlightAttribution
  text: string
  /** 面板勾选态（仅 UI 语义；未点 [入册] 前勾了也不算确认） */
  checked: boolean
}

/** 收束时刻快照（一行战绩与面板详单同源同刻生成——story-wrapup-detail 业务规则） */
export type WrapupDetail = {
  /** 会话时长（分钟，首事件起算；startedAt 缺失 undefined → 「-」） */
  minutes: number | undefined
  /** 主循环轮数（0 轮按无数据 undefined） */
  turns: number | undefined
  /** token 消耗（管道甲逐轮正增量累计；无读数 undefined → 「-」） */
  tokens: number | undefined
  /** 改动文件数（改动条目去重集大小；乙侧失败 undefined → 「-」） */
  files: number | undefined
  /** 里程碑清单（乙侧失败 undefined → 「-」） */
  milestones: readonly string[] | undefined
  /** 决定清单（含归属标注；乙侧失败 undefined → 「-」） */
  decisions: readonly string[] | undefined
  /** 测试状态清单（乙侧失败 undefined → 「-」） */
  tests: readonly string[] | undefined
  /** 分类计数（非零类别；乙侧失败 undefined → 「-」） */
  counts: readonly (readonly [HighlightCategory, number])[] | undefined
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

/** 五类要点（草稿行解析的类别全集） */
const ALL_CATEGORIES: readonly HighlightCategory[] = ['改动', '测试状态', '里程碑', '决定', '结论']

/**
 * 行格式「类别|归属|内容」解析（语义打标与草稿生成共用）：归属 用户→user / Claude→claude；
 * 「无」、无归属或归属不明的行跳过——解析不了就不记（归属如实硬规则，绝不改写归属）。
 * 容错：全角｜归一、markdown 列表符剥离、内容里再出现 | 并回内容；类别不在 allowed 跳过。
 */
function parseCategorizedReply(
  reply: string,
  allowed: readonly HighlightCategory[],
): { category: HighlightCategory; attribution: HighlightAttribution; text: string }[] {
  const out: { category: HighlightCategory; attribution: HighlightAttribution; text: string }[] = []
  for (const line of reply.replace(/｜/g, '|').split('\n')) {
    const s = line.trim().replace(/^[-*•]\s*/, '')
    if (s === '' || s === '无') continue
    const cut = s.indexOf('|')
    if (cut <= 0) continue
    const category = s.slice(0, cut).trim()
    if (!allowed.includes(category as HighlightCategory)) continue
    const rest = s.slice(cut + 1)
    const cut2 = rest.indexOf('|')
    if (cut2 < 0) continue
    const rawWho = rest.slice(0, cut2).trim()
    const attribution: HighlightAttribution | undefined =
      rawWho === '用户' ? 'user' : rawWho.toLowerCase() === 'claude' ? 'claude' : undefined
    if (attribution === undefined) continue
    const text = rest.slice(cut2 + 1).trim()
    if (text === '') continue
    out.push({ category: category as HighlightCategory, attribution, text })
  }
  return out
}

/** 解析语义打标回复：只放行 决定/结论 两类 */
export function parseSemanticReply(reply: string): SemanticItem[] {
  return parseCategorizedReply(reply, ['决定', '结论'])
}

/** 解析临终草稿回复：五类全放行（类别/归属沿用输入条目原值，解析不出丢弃） */
export function parseDraftReply(
  reply: string,
): { category: HighlightCategory; attribution: HighlightAttribution; text: string }[] {
  return parseCategorizedReply(reply, ALL_CATEGORIES)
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

// —— F1 会话资源仪表：参数常量（模块级可调）与纯函数（不摸模块状态，导出供测试与复用）——

/** 警示档阈值（epic §6 水位档位） */
export const WARN_PERCENT = 70

/** 临终档阈值 */
export const CRITICAL_PERCENT = 85

/** 警示周期回落迟滞（百分点）：从上次同类提醒回落超此值才允许再警 */
export const FALLBACK_POINTS = 10

/** 剩余轮数估算所需的最少增量样本（轮）；不足不给数字（epic §6 估算口径） */
export const ESTIMATE_MIN_DIFFS = 3

/** 参与平均增量计算的最近增量数（近 5 轮） */
export const AVG_WINDOW_DIFFS = 5

/** 面板曲线最多渲染的轮数（超出截尾——只影响呈现，不影响累计与预算） */
export const CURVE_MAX_POINTS = 40

/** 面板内预算预设（tokens）；自定义数值走命令入口（等价两条路） */
export const BUDGET_PRESETS = [10_000, 50_000, 100_000] as const

/** 临终草稿生成回复的 token 上限（十几条一行草稿给足余量） */
export const DRAFT_MAX_TOKENS = 1024

/** 参与单次草稿生成的要点条目上限（超出丢尾部——提示长度有界） */
export const MAX_DRAFT_POOL = 30

/** 单次草稿至多几条（防轰炸；与输入池同量级） */
export const MAX_DRAFT_ITEMS = 16

/** 收束详单每类清单最多渲染条数（超出「…等 N 条」截尾——只影响呈现） */
export const DETAIL_LIST_CAP = 4

/** memory-candidate.py 单次调用的进程超时（ms）：python 只做几次小文件写 */
export const MEM_WRITE_TIMEOUT_MS = 10_000

/** 水位档位 */
export type WaterTier = 'safe' | 'warn' | 'critical'

/** 数值防御窄化（事件字段运行时形状不作保证——epic §8「个别字段防御式读取」） */
function numOf(v: unknown): number | undefined {
  return typeof v === 'number' && Number.isFinite(v) ? v : undefined
}

/** tokens 缩写：10000 → 10k、1234 → 1.2k、2_000_000 → 2.0M（状态行与面板文案用） */
export function fmtTokens(v: unknown): string {
  const n = Number(v)
  if (!Number.isFinite(n)) return '0'
  const abs = Math.abs(n)
  if (abs >= 1e6) return `${(n / 1e6).toFixed(1)}M`
  if (abs >= 1e3) {
    const k = n / 1e3
    return `${k >= 100 ? String(Math.round(k)) : k.toFixed(1).replace(/\.0$/, '')}k`
  }
  return String(Math.round(n))
}

/** 水位档位判定；非法输入 undefined（调用方按无数据处理，不猜档） */
export function tierOf(percent: unknown): WaterTier | undefined {
  const p = numOf(percent)
  if (p === undefined) return undefined
  if (p >= CRITICAL_PERCENT) return 'critical'
  if (p >= WARN_PERCENT) return 'warn'
  return 'safe'
}

/** tokens/window 推算整百分比；窗口缺失或非正 undefined（不猜） */
export function percentOf(tokens: unknown, window: unknown): number | undefined {
  const t = numOf(tokens)
  const w = numOf(window)
  if (t === undefined || w === undefined || w <= 0) return undefined
  return Math.round((t / w) * 100)
}

/** 压缩后新基线的读数序列：最后一个压缩点之后的尾部（估算与流速共用口径） */
export function seriesSinceCompact(
  series: readonly number[],
  marks: readonly number[],
): readonly number[] {
  const last = marks.length > 0 ? (marks[marks.length - 1] ?? 0) : 0
  return series.slice(last)
}

/**
 * 近 5 轮平均增量（相邻读数差的均值）。增量样本少于 minDiffs 返回 undefined——
 * 水位行有 1 个样本即可显示均耗，剩余轮数估算须 ≥3（epic §6 估算口径）。
 */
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

/**
 * 预计剩余轮数 =（压缩线余量 ÷ 近 5 轮平均增量）向下取整；增量样本不足、增量非正、
 * 序列或压缩线缺失 → undefined（不给数字）；余量已尽 → 0。
 */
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

/** 预算状态档（epic §6：90% 走状态行、100% 走一次提醒） */
export function budgetStateOf(used: number, budget: number): 'under' | 'near' | 'over' {
  if (!(budget > 0)) return 'under'
  const ratio = used / budget
  if (ratio >= 1) return 'over'
  if (ratio >= 0.9) return 'near'
  return 'under'
}

/** 预算段后缀（状态行与面板共用文案；under 空） */
function budgetSuffix(state: 'under' | 'near' | 'over'): string {
  return state === 'near' ? ' · 接近预算线' : state === 'over' ? ' · 已达预算线' : ''
}

/** 将满预警文案（引擎默认 4 秒自动消失；每激活周期至多一次） */
export function fullWarningText(percent: number, turnsLeft: number | undefined): string {
  const pct = Math.round(percent)
  const left = turnsLeft !== undefined ? `预计还剩约 ${turnsLeft} 轮。` : ''
  return `上下文快满了（${pct}%）——${left}建议先让 Claude 总结关键约束与结论。`
}

/**
 * 状态行文案（本插件自有行）：安全 `上下文 42% · 12.4k/轮`、警示加 ⚠（status 样式属性
 * d.ts 未提供，文案标记兜底）、临终 `上下文 87% · 预计还剩约 5 轮`（无估算改「上下文将满」）；
 * 预算近/超线时追加预算段。
 */
export function meterLineOf(input: {
  percent: number
  avg: number | undefined
  turnsLeft: number | undefined
  budget: { used: number; budget: number } | undefined
}): string {
  const pct = Math.round(input.percent)
  const tier = tierOf(pct)
  const avgPart = input.avg !== undefined && input.avg > 0 ? ` · ${fmtTokens(input.avg)}/轮` : ''
  let line: string
  if (tier === 'critical') {
    line = input.turnsLeft !== undefined
      ? `上下文 ${pct}% · 预计还剩约 ${input.turnsLeft} 轮`
      : `上下文 ${pct}% · 上下文将满`
  } else if (tier === 'warn') {
    line = `⚠ 上下文 ${pct}%${avgPart}`
  } else {
    line = `上下文 ${pct}%${avgPart}`
  }
  const b = input.budget
  if (b !== undefined) {
    const state = budgetStateOf(b.used, b.budget)
    if (state !== 'under') line += ` · 预算 ${fmtTokens(b.used)}/${fmtTokens(b.budget)}${budgetSuffix(state)}`
  }
  return line
}

/** 逐轮消耗曲线（文本条形，相对峰高取块；压缩点 ▎；超长截尾只影响呈现） */
export function curveTextOf(series: readonly number[], marks: readonly number[]): string {
  const tail = series.slice(-CURVE_MAX_POINTS)
  if (tail.length === 0) return ''
  const offset = series.length - tail.length
  const max = Math.max(...tail)
  if (!Number.isFinite(max) || max <= 0) return ''
  const blocks = '▁▂▃▄▅▆▇█'
  let out = ''
  tail.forEach((v, i) => {
    const level = Math.max(0, Math.min(blocks.length - 1, Math.floor((v / max) * (blocks.length - 1))))
    out += blocks[level] ?? '▁'
    if (marks.includes(offset + i + 1)) out += '▎' // mark = 压缩时刻序列长度，即该读数之后的分界
  })
  return out
}

/** 套餐额度余量行（面板用）；无读数如实降级（story-usage-panel AC4） */
export function rateLimitsText(limits: readonly { kind: string; percentUsed: number }[]): string {
  if (limits.length === 0) return '套餐额度 暂无数据（无读数）'
  const parts = limits.map(l => `${l.kind} 余 ${Math.max(0, Math.round(100 - l.percentUsed))}%`)
  return `套餐额度 ${parts.join(' · ')}`
}

/** 预算命令解析结果（/ainmm-lifeguard 的参数；面板按钮之外的等价入口） */
export type BudgetCommand =
  | { action: 'panel' }
  | { action: 'set'; budget: number }
  | { action: 'clear' }
  | { action: 'invalid' }

/** 预算值解析：正数或 k 后缀（10000 / 10k / 1.5k）；非法 undefined */
export function parseTokenCount(raw: string): number | undefined {
  const m = /^(\d+(?:\.\d+)?)([kK])?$/.exec(raw.trim())
  if (m === null) return undefined
  const n = Number(m[1]) * (m[2] !== undefined ? 1000 : 1)
  return Number.isFinite(n) && n > 0 ? n : undefined
}

/** /ainmm-lifeguard 参数解析：空=开面板；`预算 <n>`=设定；`清除预算`=解除；其余=用法提示 */
export function parseBudgetArgs(args: string): BudgetCommand {
  const s = args.trim()
  if (s === '') return { action: 'panel' }
  const set = /^(?:预算|budget)\s+(\S+)$/i.exec(s)
  if (set !== null) {
    const n = parseTokenCount(set[1] ?? '')
    return n === undefined ? { action: 'invalid' } : { action: 'set', budget: n }
  }
  if (s === '清除预算' || s === '清除' || /^clear$/i.test(s)) return { action: 'clear' }
  return { action: 'invalid' }
}

// —— F2 临终托管 / F3 收束卡 / S8 压缩随行：纯函数（不摸模块状态，导出供测试与复用）——

/**
 * 草稿候选池：未入册条目（S.confirmedTexts 之外），决定/结论/里程碑优先（「为主」），
 * 改动/测试状态殿后；语义判定关时剔除语义来源条目（story-deathbed AC3）。
 * 稳定排序：同优先级内保持条目流原序。
 */
export function draftPoolOf(
  entries: readonly Highlight[],
  confirmed: ReadonlySet<string>,
  semanticOn: boolean,
): readonly Highlight[] {
  const rank = (c: HighlightCategory): number => (c === '决定' || c === '结论' || c === '里程碑' ? 0 : 1)
  return entries
    .filter(h => !confirmed.has(h.text) && (semanticOn || h.source === 'deterministic'))
    .sort((a, b) => rank(a.category) - rank(b.category))
}

/**
 * S8 随行注入指令：原指令 + 「完整保留要点」块；草稿空 → undefined（AC4 无事随行）。
 * 如实标注为要点条目（非对话原文），逐条带类别与归属（story-hook-fallback 业务规则）。
 */
export function escortInstructionsOf(
  original: string | undefined,
  draft: readonly DraftItem[],
): string | undefined {
  if (draft.length === 0) return undefined
  const who = (a: HighlightAttribution): string => (a === 'user' ? '用户拍板' : 'Claude 代做')
  const lines = draft.map((d, i) => `${i + 1}. [${d.category}·${who(d.attribution)}] ${d.text}`)
  const block =
    '以下为本会话未沉淀要点，请在压缩摘要中完整保留（要点条目，非对话原文）：\n' + lines.join('\n')
  const base = typeof original === 'string' && original.trim() !== '' ? `${original}\n` : ''
  return `${base}${block}`
}

/**
 * token 消耗累计（管道甲口径）：首读数 + 正增量之和——压缩跳负不计消耗、增长即消耗；
 * 空序列 undefined（无读数 → 收束卡该位标「-」）。
 */
export function tokensConsumedOf(series: readonly number[]): number | undefined {
  if (series.length === 0) return undefined
  let sum = series[0] ?? 0
  for (let i = 1; i < series.length; i++) {
    const d = (series[i] ?? 0) - (series[i - 1] ?? 0)
    if (d > 0) sum += d
  }
  return sum
}

/** 收束一行战绩：缺失项标「-」不编造（story-wrapup-toast AC2） */
export function wrapupLineOf(v: {
  minutes: number | undefined
  turns: number | undefined
  tokens: number | undefined
  files: number | undefined
}): string {
  const min = v.minutes !== undefined ? `${v.minutes} 分钟` : '-'
  const turns = v.turns !== undefined ? `${v.turns} 轮` : '-'
  const tokens = v.tokens !== undefined ? `${fmtTokens(v.tokens)} tokens` : '-'
  const files = v.files !== undefined ? `改动 ${v.files} 文件` : '-'
  return `会话收束：${min} · ${turns} · ${tokens} · ${files}`
}

/**
 * 收束时刻快照：一行与详单同源同刻（story-wrapup-detail 业务规则）。
 * 用量侧（时长/轮次/token）全缺 → undefined（不弹卡不弹错，story-wrapup-toast AC3）；
 * 乙侧（要点）经 readEntries 取——聚合失败卡照出、乙侧字段 undefined 标「-」（AC4）。
 */
export function wrapupSnapshotOf(input: {
  startedAt: number | undefined
  now: number
  turnNo: number
  series: readonly number[]
  readEntries: () => readonly Highlight[]
}): WrapupDetail | undefined {
  const minutes =
    input.startedAt !== undefined && input.now >= input.startedAt
      ? Math.floor((input.now - input.startedAt) / 60_000)
      : undefined
  const turns = input.turnNo > 0 ? input.turnNo : undefined
  const tokens = tokensConsumedOf(input.series)
  if (minutes === undefined && turns === undefined && tokens === undefined) return undefined
  let milestones: readonly string[] | undefined
  let decisions: readonly string[] | undefined
  let tests: readonly string[] | undefined
  let counts: readonly (readonly [HighlightCategory, number])[] | undefined
  let files: number | undefined
  try {
    const entries = input.readEntries()
    const who = (a: HighlightAttribution): string => (a === 'user' ? '用户拍板' : 'Claude 代做')
    milestones = entries.filter(h => h.category === '里程碑').map(h => h.text)
    decisions = entries.filter(h => h.category === '决定').map(h => `[${who(h.attribution)}] ${h.text}`)
    tests = entries.filter(h => h.category === '测试状态').map(h => h.text)
    files = entries.filter(h => h.category === '改动').length
    const tally = new Map<HighlightCategory, number>()
    for (const h of entries) tally.set(h.category, (tally.get(h.category) ?? 0) + 1)
    counts = [...tally.entries()]
  } catch {
    // 乙侧聚合失败：卡照出，乙侧字段如实「-」（story-wrapup-detail AC4）
  }
  return { minutes, turns, tokens, files, milestones, decisions, tests, counts }
}

/** 收束详单每类一行的渲染文本（面板用；未定义「-」、空「无」、超长「…等 N 条」截尾） */
export function wrapupDetailLineOf(label: string, items: readonly string[] | undefined): string {
  if (items === undefined) return `${label} -`
  if (items.length === 0) return `${label} 无`
  const shown = items.slice(0, DETAIL_LIST_CAP).join(' · ')
  return items.length > DETAIL_LIST_CAP ? `${label}：${shown}…等 ${items.length} 条` : `${label}：${shown}`
}

// —— 模块级状态（会话级；会话切换哨兵清零。重载窗口丢失不补采，见文件头）——

// 状态挂 globalThis 符号槽：同一 realm 内的两份模块实例（如 hooks.json 装载的入口实例与
// 其他文件 import 的查询实例——未来消费面同进程导入本模块读要点流）经 Symbol.for 共享同一
// 状态对象；运行时 mod 单实例装载，此改动无额外副作用面。
// 实测注意（F2 收官时诊断钉住）：测试引擎是双 realm——hooks.json 装载的入口实例与测试文件
// import 的实例不在同一 globalThis，符号槽跨不过去（入口实例驱动 turn 后，测试 realm 槽内
// turnNo 仍为 0）。故模块状态只在 handler 自己的 realm 内自洽；测试断言一律走桩副作用
// （ui.toast/ui.render/process.run/model 捕获——realm 无关），不得直接断言模块状态。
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
  // —— F1 会话资源仪表（会话级；跨会话只有预算线设值与累计走 $.store）——
  /** 逐轮上下文读数（context.tokens，含 cache；曲线/流速/预算共用的序列） */
  turnTokens: number[]
  /** 压缩点（=压缩时刻的序列长度；曲线分界 ▎ 与估算新基线分段） */
  compactMarks: number[]
  /** 最近已知水位（数据缺失保持上一已知——story-water-level AC3） */
  lastPercent: number | undefined
  /** 最近已知上下文窗口（tokens） */
  window: number | undefined
  /** 压缩线缓存（summary 口径 autoCompactThreshold；缺失按 window 兜底） */
  compactLine: number | undefined
  /** 最近套餐额度读数（面板用） */
  rateLimits: { kind: string; percentUsed: number }[]
  /** 85% 预警：本激活周期已弹 */
  warned: boolean
  /** 周期内峰值（回落超 FALLBACK_POINTS 判据） */
  warnPeak: number
  /** 预算缓存（$.store hydrate 后逐轮内存推进；undefined = 本项目未设） */
  budget: { budget: number; used: number } | undefined
  /** 本会话是否已从 $.store 对表过预算 */
  budgetHydrated: boolean
  /** 100% 达标本会话已弹（每会话至多一次） */
  budgetToasted: boolean
  /** 预算 store 键的项目路径（会话内取一次） */
  cwdKey: string | undefined
  /** 面板预算预设行展开 */
  panePicking: boolean
  /** 面板底部输出区（跨刷新留存；面板数据仅活当前会话进程） */
  paneOut: { lines: string[] } | undefined
  // —— F2 临终托管（草稿与入册；会话级，压缩不影响——story-hook-fallback AC3）——
  /** 未入册候选草稿（undefined=无；入册勾选项移除，全部入册后归 undefined） */
  draft: DraftItem[] | undefined
  /** 草稿区块的操作反馈（入册/忽略；用户主动操作反馈必须在场） */
  draftMsg: string | undefined
  /** 草稿已被 [忽略]：面板折叠为一行 + [查看草稿]；草稿保留至会话结束 */
  draftDismissed: boolean
  /** 已入册条目文本集（入册后不再进后续草稿池） */
  confirmedTexts: Set<string>
  /** 本激活周期临终托管已处理（提示过或判定无事可托；回落 10 点/压缩重置） */
  deathbedDone: boolean
  // —— F3 收束战绩卡（会话级）——
  /** 会话首事件时刻（ms；时长起算点） */
  startedAt: number | undefined
  /** 最近一次收束的快照（面板「最近收束」区块；新会话复位即空） */
  lastWrapup: WrapupDetail | undefined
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
    turnTokens: [],
    compactMarks: [],
    lastPercent: undefined,
    window: undefined,
    compactLine: undefined,
    rateLimits: [],
    warned: false,
    warnPeak: 0,
    budget: undefined,
    budgetHydrated: false,
    budgetToasted: false,
    cwdKey: undefined,
    panePicking: false,
    paneOut: undefined,
    draft: undefined,
    draftMsg: undefined,
    draftDismissed: false,
    confirmedTexts: new Set<string>(),
    deathbedDone: false,
    startedAt: undefined,
    lastWrapup: undefined,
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
  // F1 仪表会话级状态一并复位（story-usage-panel：面板数据仅活当前会话进程）
  S.turnTokens.length = 0
  S.compactMarks.length = 0
  S.lastPercent = undefined
  S.window = undefined
  S.compactLine = undefined
  S.rateLimits.length = 0
  S.warned = false
  S.warnPeak = 0
  S.budget = undefined
  S.budgetHydrated = false
  S.budgetToasted = false
  S.cwdKey = undefined
  S.panePicking = false
  S.paneOut = undefined
  // F2/F3 会话级状态一并复位（草稿未入册至会话结束消亡——story-memory-candidate-intake AC3）
  S.draft = undefined
  S.draftMsg = undefined
  S.draftDismissed = false
  S.confirmedTexts.clear()
  S.deathbedDone = false
  S.startedAt = undefined
  S.lastWrapup = undefined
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
  if (S.startedAt === undefined) S.startedAt = Date.now() // 收束卡时长起算点（首事件）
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

// —— F2 临终记忆托管（$ 只在本区模块顶层函数出现——validate 硬约束）——

const DRAFT_SYSTEM =
  '你是临终记忆托管草稿器。会话即将压缩或结束，输入是本会话尚未沉淀的要点条目。' +
  '请把它们整理成记忆候选草稿：逐条罗列、一句话一条，可合并同义条目、去除过程性描述，不得虚构。' +
  '只输出草稿行，每行一条，格式严格为「类别|归属|内容」，类别与归属沿用输入条目原值' +
  '（类别：改动/测试状态/里程碑/决定/结论；归属：用户 或 Claude）。没有可整理的就只输出：无'

/**
 * 一次临终草稿生成：要点池单提示 → 行格式解析 → 勾选态初始化。
 * 失败/超时/解析不出 → undefined（静默放弃本次托管，条目保留——story-deathbed AC6）。
 */
async function generateDraft($: Engine, pool: readonly Highlight[]): Promise<DraftItem[] | undefined> {
  const lines = pool
    .slice(0, MAX_DRAFT_POOL)
    .map(h => `${h.category}|${h.attribution === 'user' ? '用户' : 'Claude'}|${h.text}`)
  const prompt =
    '以下是本会话尚未沉淀的要点条目，请整理成记忆候选草稿（逐条、一句话一条）：\n' + lines.join('\n')
  const raw = await $.model.complete({
    model: SEMANTIC_MODEL,
    system: DRAFT_SYSTEM,
    prompt,
    maxTokens: DRAFT_MAX_TOKENS,
  })
  const reply = replyTextOf(raw)
  if (reply === undefined) return undefined
  return parseDraftReply(reply)
    .slice(0, MAX_DRAFT_ITEMS)
    .map(d => ({ ...d, checked: false }))
}

/** 临终呈现：一次提示性 toast + 自动摆出面板（临终高优允许自动摆——取舍已备案，AC5） */
function announceDeathbed($: Engine): void {
  const n = S.draft?.length ?? 0
  if (n === 0) return
  try {
    $.ui.toast(`上下文快满了 · 本会话还有 ${n} 条结论没存档（点面板处理）`)
  } catch {
    // 静默红线
  }
  void openMeterPane($).catch(() => {
    // 静默红线：无 UI 会话摆不出面板，toast 已在场
  })
}

/**
 * 临终托管主流程（85% 跨越点触发，每激活周期至多一次——deathbedDone 在调用前同步置位）：
 * 有未入册草稿 → 复用再提示（压缩后下一临终窗口同一草稿，不重烧模型）；否则从候选池生成；
 * 无事可托不提示只预警（AC4）；生成失败静默放弃、条目保留（AC6）。
 */
async function runDeathbedCustody($: Engine): Promise<void> {
  try {
    if (S.draft !== undefined && S.draft.length > 0) {
      announceDeathbed($)
      return
    }
    const pool = draftPoolOf(S.entries, S.confirmedTexts, S.semanticOn)
    if (pool.length === 0) return
    const draft = await generateDraft($, pool)
    if (draft === undefined || draft.length === 0) return
    S.draft = draft
    S.draftDismissed = false
    announceDeathbed($)
  } catch {
    // 静默红线：托管失败不阻塞水位推进（AC6）
  }
}

/** 入册结果解析：exitCode 0 且 stdout 是带数值 written 的 JSON 才算成功（脚本异常 exit 0 但无 written） */
function writtenCountOf(r: { exitCode: number; stdout?: string }): boolean {
  try {
    if (r.exitCode !== 0) return false
    const out = JSON.parse((r.stdout ?? '').trim()) as { written?: unknown }
    const w = numOf(out.written)
    return w !== undefined && w >= 0
  } catch {
    return false
  }
}

/**
 * [入册]：仅勾选项写项目记忆候选（scripts/memory-candidate.py 经 $.process.run；payload
 * argv --payload 与 stdin 双通道送达）。零勾选面板内提示不写入（AC6）；失败面板内如实
 * 反馈、草稿保留可重试（AC5）；成功移除已入册项并标记 confirmedTexts（不再进后续草稿）。
 * 红线：这是唯一写记忆的通路，必须经本函数的人勾选确认。
 */
async function applyDraftConfirm($: Engine): Promise<void> {
  const draft = S.draft
  if (draft === undefined) return
  const picked = draft.filter(d => d.checked)
  if (picked.length === 0) {
    S.draftMsg = '请先勾选要入册的条目'
    refreshPane($)
    return
  }
  const fail = (): void => {
    S.draftMsg = '入册失败（写入异常）——草稿已保留，可重试'
    refreshPane($)
  }
  try {
    const cwd = await $.session.cwd().catch(() => '')
    if (cwd === '') {
      fail()
      return
    }
    const payload = JSON.stringify({
      cwd,
      entries: picked.map(d => ({ category: d.category, attribution: d.attribution, text: d.text })),
    })
    const py = await resolvePython($)
    if (py === null) {
      fail()
      return
    }
    const r = await $.process.run(
      [py, `${$.plugin.root}/scripts/memory-candidate.py`, '--payload', payload],
      { stdin: payload, timeoutMs: MEM_WRITE_TIMEOUT_MS },
    )
    if (!writtenCountOf(r)) {
      fail()
      return
    }
    const rest = draft.filter(d => !d.checked)
    for (const d of picked) S.confirmedTexts.add(d.text)
    S.draft = rest.length > 0 ? rest : undefined
    S.draftMsg = `已写入 ${picked.length} 条记忆候选，/ainmm:update 时收编`
    try {
      $.ui.toast(`已入册 ${picked.length} 条记忆候选`)
    } catch {
      // 静默红线（面板反馈已在场）
    }
  } catch {
    fail() // spawn 失败同按写入异常如实反馈（AC5）
  }
  refreshPane($)
}

/** [忽略]：折叠草稿区块，本激活周期不再自动提示；草稿保留至会话结束（未入册绝不落盘） */
function applyDraftDismiss($: Engine): void {
  if (S.draft !== undefined) S.draftDismissed = true
  refreshPane($)
}

// —— F3 收束战绩卡（$ 只在本区模块顶层函数出现——validate 硬约束）——

/**
 * 收束时刻快照 + 一行 toast（session.compact 与 session.end 两条触发路共用）：
 * 用量侧全缺/聚合失败不弹卡不弹错（story-wrapup-toast AC3）；详单存 S.lastWrapup 挂面板。
 */
function fireWrapup($: Engine): void {
  try {
    const detail = wrapupSnapshotOf({
      startedAt: S.startedAt,
      now: Date.now(),
      turnNo: S.turnNo,
      series: S.turnTokens,
      readEntries: () => allHighlights(),
    })
    if (detail === undefined) return
    S.lastWrapup = detail
    try {
      $.ui.toast(wrapupLineOf(detail))
    } catch {
      // 静默红线
    }
  } catch {
    // 用量侧聚合失败：不弹卡不弹错，会话正常收束（AC3）
  }
}

// —— F1 会话资源仪表：状态推进与 UI（$ 只出现在本区模块顶层函数——validate 硬约束）——

/** 本插件面板 id（$.ui.open 与 ui.render requestId 共用；与观测面板 'ainmm-observation' 并存） */
const PANE_ID = 'ainmm-lifeguard'

/** 预算线的 $.store 键前缀（键 = 前缀 + 项目 cwd；预算跟项目走、跨会话累计） */
const BUDGET_KEY_PREFIX = 'lifeguard.budget.'

/** 面板重绘（无 UI 会话静默；与 register.ts 的 invalidateQuiet 同款守卫） */
function refreshPane($: Engine): void {
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

/**
 * 读预算线（$.store，按 cwd 一键一条）。形状不对/存储失败 → undefined（未设预算，
 * 不误报——story-budget-line AC5 的数据口径：预算判定只认读得动的形状）。
 */
async function readBudgetEntry($: Engine): Promise<{ budget: number; used: number } | undefined> {
  try {
    if (S.cwdKey === undefined) {
      const cwd = await $.session.cwd().catch(() => '')
      if (cwd === '') return undefined
      S.cwdKey = cwd
    }
    const raw = await $.store.get(BUDGET_KEY_PREFIX + S.cwdKey)
    if (raw === null || typeof raw !== 'object') return undefined
    const x = raw as { budget?: unknown; used?: unknown }
    const budget = numOf(x.budget)
    if (budget === undefined || budget <= 0) return undefined
    const used = numOf(x.used)
    return { budget, used: used !== undefined && used >= 0 ? used : 0 }
  } catch {
    return undefined
  }
}

/** 会话内首次用到预算时从 $.store 对表一次（跨会话记忆；之后逐轮内存推进） */
async function hydrateBudget($: Engine): Promise<void> {
  if (S.budgetHydrated) return
  S.budgetHydrated = true
  S.budget = await readBudgetEntry($)
}

/** 逐轮预算累计（自设定时起的本项目 turn 之和；无预算零开销）。写台账失败静默——内存缓存仍在 */
async function addTurnUsageToBudget($: Engine, tokens: number): Promise<void> {
  const cur = S.budget
  if (cur === undefined) return
  const next = { budget: cur.budget, used: cur.used + tokens }
  S.budget = next
  if (S.cwdKey !== undefined) {
    try {
      await $.store.set(BUDGET_KEY_PREFIX + S.cwdKey, next)
    } catch {
      // 静默：持久化失败本轮判断照常（内存态为准），下轮重写
    }
  }
}

/** 100% 达标 toast：本会话至多一次（story-budget-line AC2/AC6；90% 只走状态行不弹） */
function announceBudget($: Engine): void {
  const b = S.budget
  if (b === undefined || S.budgetToasted) return
  if (budgetStateOf(b.used, b.budget) === 'over') {
    S.budgetToasted = true
    try {
      $.ui.toast(`本会话已达任务预算线：${fmtTokens(b.used)} / ${fmtTokens(b.budget)} tokens`)
    } catch {
      // 静默红线
    }
  }
}

/**
 * 水位状态行 + 将满预警的唯一入口（measure / turn 两条驱动路共用）：
 * 档位推进（回落迟滞）→ 状态行常亮（undefined 才清行，健康也常亮）→ 85% 跨越一次 toast。
 * 无已知水位（数据缺失）保持上一状态直接返回——不弹错不阻塞（story-water-level AC3）。
 */
function applyWaterState($: Engine): void {
  try {
    const pct = S.lastPercent
    if (pct === undefined || !Number.isFinite(pct)) return
    if (S.warned) {
      if (pct < S.warnPeak - FALLBACK_POINTS) {
        S.warned = false // 回落超 10 点：激活周期重置，允许再警
        S.warnPeak = pct
        S.deathbedDone = false // 临终托管提示额度同周期计：新周期重新可提示
      } else {
        S.warnPeak = Math.max(S.warnPeak, pct)
      }
    }
    const tier = tierOf(pct)
    const series = seriesSinceCompact(S.turnTokens, S.compactMarks)
    const turnsLeft =
      tier === 'critical' ? estimateTurnsLeft(series, S.compactLine ?? S.window) : undefined
    $.ui.status(
      meterLineOf({ percent: pct, avg: avgIncrementOf(series, 1), turnsLeft, budget: S.budget }),
    )
    if (tier === 'critical' && !S.warned) {
      S.warned = true
      S.warnPeak = pct
      $.ui.toast(fullWarningText(pct, turnsLeft))
      if (!S.deathbedDone) {
        S.deathbedDone = true // 本周期额度就地消耗（无事可托/生成失败都不重试——每周期至多一次）
        void runDeathbedCustody($).catch(() => {
          // 静默红线（runDeathbedCustody 内部已兜，此处防残余同步抛）
        })
      }
    }
  } catch {
    // 静默红线
  }
}

/** session.measure 载荷 → 水位状态（免轮询主驱动；不碰逐轮序列——序列归 turn.complete） */
function applyMeasure($: Engine, e: unknown): void {
  try {
    const ctx = (e as { context?: unknown }).context
    if (ctx === null || typeof ctx !== 'object') return
    const x = ctx as { tokens?: unknown; window?: unknown; percent?: unknown }
    const win = numOf(x.window)
    if (win !== undefined && win > 0) S.window = win
    const pct = numOf(x.percent) ?? percentOf(x.tokens, S.window)
    if (pct !== undefined) S.lastPercent = pct
    S.rateLimits = limitsOf((e as { rateLimits?: unknown }).rateLimits)
    applyWaterState($)
  } catch {
    // 静默红线
  }
}

/** 额度读数防御抽取（形状不对的条目跳过，不整体作废） */
function limitsOf(raw: unknown): { kind: string; percentUsed: number }[] {
  if (!Array.isArray(raw)) return []
  const out: { kind: string; percentUsed: number }[] = []
  for (const it of raw) {
    if (it === null || typeof it !== 'object') continue
    const x = it as { kind?: unknown; percentUsed?: unknown }
    const kind = typeof x.kind === 'string' ? x.kind : undefined
    const pct = numOf(x.percentUsed)
    if (kind !== undefined && pct !== undefined) out.push({ kind, percentUsed: pct })
  }
  return out
}

/** 压缩线刷新（summary 口径本地估算不发包）：拿 autoCompactThreshold 严格对齐压缩线；缺失按窗口兜底 */
async function refreshCompactLine($: Engine): Promise<void> {
  try {
    const u = await $.session.usage({ breakdown: 'summary' }).catch(() => undefined)
    const bd = (u as { context?: { breakdown?: { autoCompactThreshold?: unknown } } | undefined })
      ?.context?.breakdown
    const line = numOf(bd?.autoCompactThreshold)
    if (line !== undefined && line > 0) S.compactLine = line
  } catch {
    // 静默：拿不到按窗口兜底（估算只在 critical 档用到）
  }
}

/**
 * turn.complete 兜底驱动（fire-and-forget，不占事件链延迟）：
 * usage() 取主口径读数 → 逐轮序列入账 → 预算累计与达标判定 → 压缩线刷新 → 水位推进。
 * usage 拿不到（瞬态失败）保持上一状态静默返回（story-water-level AC3）。
 */
async function refreshAfterTurn($: Engine): Promise<void> {
  try {
    await ensureSameSession($)
    const u = await $.session.usage().catch(() => undefined)
    if (u === null || typeof u !== 'object') return
    const ctx = (u as { context?: unknown }).context
    if (ctx === null || typeof ctx !== 'object') return
    const x = ctx as { tokens?: unknown; window?: unknown; percent?: unknown }
    const win = numOf(x.window)
    if (win !== undefined && win > 0) S.window = win
    const pct = numOf(x.percent) ?? percentOf(x.tokens, S.window)
    if (pct !== undefined) S.lastPercent = pct
    const limits = (u as { rateLimits?: unknown }).rateLimits
    if (limits !== undefined) S.rateLimits = limitsOf(limits)
    const tokens = numOf(x.tokens)
    if (tokens !== undefined && tokens >= 0) {
      S.turnTokens.push(tokens)
      await hydrateBudget($)
      await addTurnUsageToBudget($, tokens)
      announceBudget($)
    }
    void refreshCompactLine($)
    applyWaterState($)
  } catch {
    // 静默红线：单轮仪表更新失败不阻塞会话
  }
}

/** 压缩时刻：档位/预警周期重置 + 曲线压缩点（压缩本身不弹任何东西——epic §6）。
 *  草稿与已入册标记不受压缩影响（story-hook-fallback AC3：压缩后下一临终窗口可再提示）。 */
function applyCompact(): void {
  S.compactMarks.push(S.turnTokens.length)
  S.warned = false
  S.warnPeak = S.lastPercent ?? 0
  S.deathbedDone = false
}

/** 设预算线（命令与面板按钮共用）：store 持久化 + 内存缓存归零起算；反馈文本返回给调用方 */
async function applyBudgetSet($: Engine, value: number): Promise<string> {
  try {
    const cwd = await $.session.cwd().catch(() => '')
    if (cwd === '') return '预算线设定失败——取不到项目路径'
    const entry = { budget: value, used: 0 }
    await $.store.set(BUDGET_KEY_PREFIX + cwd, entry)
    S.budget = entry
    S.cwdKey = cwd
    S.budgetToasted = false // 新预算线 = 新周期，达标提醒重新计
    S.panePicking = false
    const line = `预算线已设：${fmtTokens(value)} tokens（自现在起本项目跨会话累计）`
    S.paneOut = { lines: [line] }
    refreshPane($)
    return line
  } catch {
    return '预算线设定失败（存储不可用）'
  }
}

/** 清除预算线（跨会话生效：删 $.store + 清缓存）；反馈如实（未设也照实说） */
async function applyBudgetClear($: Engine): Promise<string> {
  try {
    await hydrateBudget($)
    const had = S.budget !== undefined
    if (S.cwdKey !== undefined) {
      try {
        await $.store.delete(BUDGET_KEY_PREFIX + S.cwdKey)
      } catch {
        // 静默：内存态已清，删除失败下轮不误报（S.budget 已 undefined）
      }
    }
    S.budget = undefined
    S.panePicking = false
    const line = had ? '预算线已清除' : '本项目未设预算线'
    S.paneOut = { lines: [line] }
    refreshPane($)
    return line
  } catch {
    return '预算线清除失败（存储不可用）'
  }
}

/** 开水位详情面板（/ainmm-lifeguard 与面板按钮入口） */
async function openMeterPane($: Engine): Promise<void> {
  await $.ui.open({ id: PANE_ID, title: '会话仪表', focus: true, closeOnEscape: true })
}

/**
 * 注册 lifeguard 的 hook：全部 observe——next(e) 直通在后、.catch fail-open、
 * 全程 try/catch 静默；总开关关时零副作用（F0 零采集零模型调用，F1 零 UI 零预算）。
 * 单模块装载：先装配既有观测采集（./register 原样复用），再装配本引擎。
 * 会话复位走事件首发的会话哨兵（ensureSameSession），不占 session.start——官方规则
 * 该事件无 matcher 每插件只能注册一次；F1 的命令注册用 matcher-ful 第二路声明
 * （与观测采集的 session.start 多路共存，同 register.ts 备案）。
 * F1 仪表：session.measure（免轮询主驱动，matcher-ful：changed 恒非空）+ turn.complete
 * 兜底 + session.compact 压缩点 + /ainmm-lifeguard 命令与面板渲染。
 * F2 临终托管：85% 跨越点随将满预警触发（applyWaterState 内）→ 草稿生成 + toast + 自动摆面板；
 * 入册经 $.process.run 调 scripts/memory-candidate.py（人确认才写——唯一记忆写入通路）。
 * F3 收束卡：session.compact（压缩前可见）+ session.end（matcher-ful，如实发）各快照一次。
 * S8 压缩随行：session.compact handler 先同步算注入（未入册草稿 → instructions）再 next。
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
        // F1 仪表兜底驱动：measure 缺席的老运行时/丢推的轮次照常走表（fire-and-forget）
        void refreshAfterTurn($)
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

  // —— F1 会话资源仪表（story-water-level / full-warning / budget-line / usage-panel）——

  // 免轮询主驱动：session.measure 每轮后 + 额度变化时推送（载荷 = usage() 同款 + changed）。
  // matcher { changed: [/./] }——changed 恒非空（d.ts），正则全匹配=行为等价裸注册，同时
  // 保留无 matcher 名额（同事件无 matcher 每插件只能注册一次的官方规则）。observe 直通。
  on('session.measure', { changed: [/./] }, async ($, e, next) => {
    const result = await next(e)
    try {
      if (S.masterEnabled) {
        await ensureSameSession($)
        applyMeasure($, e)
      }
    } catch {
      // 静默红线
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 压缩时刻（S8 压缩随行 + F3 收束卡，story-hook-fallback / wrapup-toast）：
  // 先同步做两件廉价事（读 S，不 await）——①随行注入计算：未入册草稿存在时
  // next({...e, instructions}) 把要点清单作为摘要保留指令注入（instructions = 原指令 +
  // 保留块；无条目/注入失败 → 原样 e，压缩绝不被阻塞/延迟/拦截——这是回答改写不是拦截，
  // observe 直通红线的唯一语义例外）；②收束快照 + 一行 toast（压缩前可见）。
  // 后置逻辑不变：档位/预警周期/临终额度重置 + 曲线压缩点（压缩本身不弹任何东西）。
  on('session.compact', { trigger: /.*/ }, async ($, e, next) => {
    let payload = e
    try {
      if (S.masterEnabled && S.draft !== undefined) {
        const instructions = escortInstructionsOf(e.instructions, S.draft)
        if (instructions !== undefined) payload = { ...e, instructions }
      }
    } catch {
      payload = e // 注入失败静默原样 next（story-hook-fallback AC5）
    }
    try {
      if (S.masterEnabled) fireWrapup($)
    } catch {
      // 静默红线：收束卡失败不碍压缩
    }
    const result = await next(payload)
    try {
      if (S.masterEnabled) {
        await ensureSameSession($)
        applyCompact()
      }
    } catch {
      // 静默红线
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 会话结束：收束卡同款快照一次（如实发——退出场景 toast 可见窗口无保证，备案如实放弃；
  // matcher-ful 与无 matcher 名额规则同其他 hook 的备案）。observe 直通。
  on('session.end', { sessionId: /.*/ }, async ($, e, next) => {
    try {
      if (S.masterEnabled) fireWrapup($)
    } catch {
      // 静默红线
    }
    return await next(e)
  }).catch(async (_$, _e, next) => next(_e))

  // /ainmm-lifeguard 命令注册：session.start matcher-ful 第二路（与观测采集多路共存，
  // 同 register.ts 备案）。放采集之后，撞车抛错不影响采集。
  on('session.start', { cwd: /.*/ }, async ($, e, next) => {
    const result = await next(e)
    try {
      if (S.masterEnabled) {
        await $.command.register({
          name: 'ainmm-lifeguard',
          description: '会话资源仪表（水位 · 预算线）',
          argumentHint: '[预算 <tokens> | 清除预算]',
          immediate: true,
        })
      }
    } catch {
      // 命令撞车 / 无命令能力：入口不可用不影响采集
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 命令入口：开面板 / 预算设定 / 清除（面板按钮的等价路；用户主动操作反馈必须在场）
  on('command.run', { command: 'ainmm-lifeguard' }, async ($, e) => {
    const args = typeof (e as { args?: unknown }).args === 'string' ? (e as { args: string }).args : ''
    const parsed = parseBudgetArgs(args)
    try {
      if (parsed.action === 'panel') {
        await openMeterPane($)
        return { text: '会话仪表已打开（侧栏）' }
      }
      if (parsed.action === 'set') return { text: await applyBudgetSet($, parsed.budget) }
      if (parsed.action === 'clear') return { text: await applyBudgetClear($) }
      return {
        text: '用法：/ainmm-lifeguard 开面板 · /ainmm-lifeguard 预算 10000（支持 10k） · /ainmm-lifeguard 清除预算',
      }
    } catch {
      return { text: '会话仪表操作失败（已静默降级，可重试）' }
    }
  })

  // 面板渲染：水位 + 逐轮曲线（▎压缩点）+ 流速 + 额度余量 + 预算行 + 按钮组。
  // 数据只读 S（会话级）与 applyBudget* 的反馈；区块缺数据「暂无数据」降级不空转。
  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    if (e.requestId !== PANE_ID) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const series = seriesSinceCompact(S.turnTokens, S.compactMarks)
    const avg1 = avgIncrementOf(series, 1)
    const curve = curveTextOf(S.turnTokens, S.compactMarks)
    const critical = S.lastPercent !== undefined && tierOf(S.lastPercent) === 'critical'
    const waterText =
      S.lastPercent === undefined
        ? '上下文 · 暂无数据（等待第一轮用量）'
        : meterLineOf({
            percent: S.lastPercent,
            avg: avg1,
            turnsLeft: critical ? estimateTurnsLeft(series, S.compactLine ?? S.window) : undefined,
            budget: S.budget,
          })
    const b = S.budget
    const budgetText =
      b === undefined
        ? '预算线未设'
        : `预算 ${fmtTokens(b.used)}/${fmtTokens(b.budget)}${budgetSuffix(budgetStateOf(b.used, b.budget))}`
    const w = S.lastWrapup
    const draft = S.draft
    const whoLabel = (a: HighlightAttribution): string => (a === 'user' ? '用户拍板' : 'Claude 代做')
    return Box({
      flexDirection: 'column',
      children: [
        Box({ flexDirection: 'row', columnGap: 2, children: [
          Text({ children: ['会话仪表'], bold: true }),
          Text({ children: ['当前会话实时 · 历史记录见 /ainmm-report'], dimColor: true }),
        ]}),
        Text({ children: [' '] }),
        Text({ children: [waterText] }),
        // —— F2 临终托管草稿区块（有未入册草稿才渲染；[忽略] 后折叠一行 + [查看草稿]）——
        ...(draft !== undefined && draft.length > 0
          ? S.draftDismissed
            ? [
                Text({ children: [' '] }),
                Box({ flexDirection: 'row', columnGap: 1, children: [
                  Text({
                    children: [`临终草稿已忽略（${draft.length} 条未存档——保留至会话结束，不会自动写入）`],
                    dimColor: true,
                  }),
                  Button({
                    key: 'lg-draft-view',
                    label: '查看草稿',
                    plain: true,
                    onPress: () => {
                      S.draftDismissed = false
                      refreshPane($)
                    },
                  }),
                ]}),
              ]
            : [
                Text({ children: [' '] }),
                Text({
                  children: [`临终托管 · ${draft.length} 条结论尚未存档（勾选后点 [入册] 才写入项目记忆）`],
                  bold: true,
                }),
                ...draft.map((d, i) =>
                  Box({ flexDirection: 'row', columnGap: 1, children: [
                    Button({
                      key: `lg-draft-${i}`,
                      label: d.checked ? '☑' : '☐',
                      plain: true,
                      onPress: () => {
                        d.checked = !d.checked
                        refreshPane($)
                      },
                    }),
                    Text({ children: [`[${d.category}·${whoLabel(d.attribution)}] ${d.text}`] }),
                  ]}),
                ),
                Box({ flexDirection: 'row', columnGap: 1, children: [
                  Button({ key: 'lg-draft-confirm', label: '入册', plain: true, onPress: () => void applyDraftConfirm($) }),
                  Button({ key: 'lg-draft-dismiss', label: '忽略', plain: true, onPress: () => applyDraftDismiss($) }),
                ]}),
              ]
          : []),
        ...(S.draftMsg !== undefined ? [Text({ children: [S.draftMsg], dimColor: true })] : []),
        Text({ children: [' '] }),
        Text({ children: [curve === '' ? '逐轮消耗 暂无数据（本轮结束后出现）' : `逐轮消耗 ${curve}`] }),
        ...(curve !== ''
          ? [Text({ children: [`格 = 一轮 · ▎ = 压缩点 · 近 ${CURVE_MAX_POINTS} 轮`], dimColor: true })]
          : []),
        Text({
          children: [
            avg1 === undefined || avg1 <= 0
              ? '近 5 轮平均增量 暂无数据（样本不足）'
              : `近 5 轮平均增量 ${fmtTokens(avg1)}/轮`,
          ],
        }),
        Text({ children: [rateLimitsText(S.rateLimits)] }),
        Text({ children: [budgetText] }),
        // —— F3 最近收束区块（本会话收束过才渲染；新会话随 S 复位如实空白）——
        ...(w !== undefined
          ? [
              Text({ children: [' '] }),
              Text({ children: ['最近收束'], bold: true }),
              Text({ children: [wrapupLineOf(w)] }),
              Text({ children: [wrapupDetailLineOf('里程碑', w.milestones)] }),
              Text({ children: [wrapupDetailLineOf('决定', w.decisions)] }),
              Text({ children: [wrapupDetailLineOf('测试状态', w.tests)] }),
              Text({
                children: [
                  w.counts === undefined
                    ? '分类计数 -'
                    : w.counts.length === 0
                      ? '分类计数 无'
                      : `分类计数：${w.counts.map(([c, n]) => `${c} ${n}`).join(' · ')}`,
                ],
              }),
            ]
          : []),
        Text({ children: [' '] }),
        Box({ flexDirection: 'row', columnGap: 1, children: [
          Button({
            key: 'lg-budget-set',
            label: '设定预算',
            plain: true,
            onPress: () => {
              S.panePicking = !S.panePicking
              refreshPane($)
            },
          }),
          Button({
            key: 'lg-budget-clear',
            label: '清除预算',
            plain: true,
            onPress: () => void applyBudgetClear($),
          }),
          Button({
            key: 'lg-refresh',
            label: '刷新',
            plain: true,
            onPress: () => void refreshAfterTurn($).then(() => refreshPane($)),
          }),
        ]}),
        ...(S.panePicking
          ? [
              Text({ children: [' '] }),
              Box({
                flexDirection: 'row',
                columnGap: 1,
                children: [
                  Text({ children: ['预算设为'], dimColor: true }),
                  ...BUDGET_PRESETS.map(p =>
                    Button({
                      key: `lg-budget-${p}`,
                      label: fmtTokens(p),
                      plain: true,
                      onPress: () => void applyBudgetSet($, p),
                    }),
                  ),
                ],
              }),
            ]
          : []),
        ...(S.paneOut !== undefined
          ? [Text({ children: [' '] }), ...S.paneOut.lines.map(l => Text({ children: [l], dimColor: true }))]
          : []),
      ],
    })
  }).catch(async (_$, _e, next) => next(_e))
}

