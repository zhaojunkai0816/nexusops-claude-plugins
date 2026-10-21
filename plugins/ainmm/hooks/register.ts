import type { Engine, On, PluginOptions } from 'claude-code'

// —— 观测采集升级（ainmm 的 mod 组件，与 settings hook 快照并存）——
//
// settings hook（obs-capture.py stdin 模式）只能看到工具调用快照，三类信号它拿不到，
// mod 在进程内补采（纯 observe：next(e) 直通 + .catch fail-open，全程静默）：
//   1. skill.prompt —— skill 真实展开（Skill 工具调用、自动加载、命令展开都经过这里），
//      附来源与插件名（src=/plugin= 字段需 Claude Code v2.1.299+，旧版运行时读不到记 -）。
//   2. agent.spawn —— 子代理真实启动（next 解析即已启动，deny 不记），附解析后模型；
//      agent.offer —— 某类型被提供给模型（死 agent 的分母信号；会话内同类型去重防刷新噪音）。
//   3. turn.complete —— 每 turn 的 token 用量（in/out/cache 读/写 + 模型 + 时长），
//      子代理 turn 带 agentId，用 agent-spawn 建的 agentId→类型映射归到 subagent 类型。
//      取 turn.complete 而非 turn.step：e.usage 已是逐响应求和 + 最后模型 + agentId，
//      同字段一行/turn，且不占流式热路径。无 usage 的 turn（零响应即中断/报错）不落行。
//
// 台账写入口不变：$.fs.write 是整文件替换（非 append 且有 4MiB 上限）——一律
// $.process.run 起 obs-capture.py --append（python 侧统一做轮转/权限/开关，单写入口）。
// 双记去重放报告侧：同会话有 skill-prompt/agent-spawn 时 obs-report.py 只认 mod 行
// （「mod 事件优先、快照兜底」，见 obs-report.py 口径备忘）。

/** 单条台账 append 的进程超时（ms）：python 只做一次写，给足冷启动余量 */
export const APPEND_TIMEOUT_MS = 10_000

/** agentId→类型映射条数上限（长会话/多子代理防无限增长，超出丢最旧） */
const AGENT_MAP_CAP = 512

/** agent-offer 会话内去重表上限（sid → 已记类型集合；超出丢最旧会话） */
const OFFER_CAP = 128

/** userConfig 的 AINMM_OBS_ENABLED（/config 面板）总开关；缺省 = 默认开 */
export function isEnabled(options: PluginOptions | undefined): boolean {
  return (options?.AINMM_OBS_ENABLED ?? true) !== false
}

/** skill 名归一：裸名 + 有插件名 → `插件:skill`（对齐 Skill 工具/台账的命名空间口径） */
export function skillNameOf(skill: string, pluginName?: string): string {
  return pluginName !== undefined && pluginName !== '' && !skill.includes(':')
    ? `${pluginName}:${skill}`
    : skill
}

/** skill.prompt 的来源字段（v2.1.299+ 才有；旧版类型/运行时没有 → undefined，落台账记 -） */
export function skillSourceOf(e: { skill: string }): { source?: string; pluginName?: string } {
  const x = e as unknown as { source?: unknown; pluginName?: unknown }
  return {
    source: typeof x.source === 'string' ? x.source : undefined,
    pluginName: typeof x.pluginName === 'string' ? x.pluginName : undefined,
  }
}

/** turn.complete 的 usage 形状（四项 token 计数 + 最后应答的模型） */
export type TurnUsageLike = {
  input_tokens: number
  output_tokens: number
  cache_read_input_tokens: number
  cache_creation_input_tokens: number
  model: string
}

/** turn.complete → 台账 turn 行载荷（纯函数） */
export function turnPartsOf(durationMs: number, usage: TurnUsageLike, agent: string): string[] {
  return [
    `dur=${Math.max(0, Math.round(durationMs))}`,
    `in=${usage.input_tokens}`,
    `out=${usage.output_tokens}`,
    `cache_r=${usage.cache_read_input_tokens}`,
    `cache_w=${usage.cache_creation_input_tokens}`,
    `model=${usage.model}`,
    `agent=${agent}`,
  ]
}

/** turn 的归属：主循环（无 agentId）记 '-'，子代理查映射，查不到（mod 重载丢状态）记 '?' */
export function agentTypeOf(
  types: ReadonlyMap<string, string>,
  agentId: string | undefined,
): string {
  if (agentId === undefined) return '-'
  return types.get(agentId) ?? '?'
}

/** agent-offer 会话内同类型去重：首次记 true，重复 false（容量超限丢最旧会话） */
export function offerFirstTime(
  offered: Map<string, Set<string>>,
  sid: string,
  type: string,
): boolean {
  let set = offered.get(sid)
  if (set === undefined) {
    if (offered.size >= OFFER_CAP) {
      const oldest = offered.keys().next().value
      if (oldest !== undefined) offered.delete(oldest)
    }
    set = new Set()
    offered.set(sid, set)
  }
  if (set.has(type)) return false
  set.add(type)
  return true
}

// —— 模块级状态（跨事件共享；validate 要求 $ 只传给模块顶层函数）——

/** agentId → subagent 类型（agent.spawn 的 next 结果带回 agentId，turn.complete 归型用） */
const agentTypes = new Map<string, string>()

/** agent-offer 的会话内去重表（sid → 已记类型集合） */
const offered = new Map<string, Set<string>>()

/** 登记 agentId→类型映射（容量超限丢最旧） */
function rememberAgent(types: Map<string, string>, agentId: string | undefined, type: string): void {
  if (agentId === undefined || agentId === '') return
  if (types.size >= AGENT_MAP_CAP && !types.has(agentId)) {
    const oldest = types.keys().next().value
    if (oldest !== undefined) types.delete(oldest)
  }
  types.set(agentId, type)
}

/**
 * 注册 mod 的 hook：四类事件全部纯 observe——记账 fire-and-forget（不占事件链延迟），
 * 失败静默；.catch fail-open 保证 mod 挂了不阻塞任何事件。
 */
export function register(on: On, options: PluginOptions | undefined) {
  const enabled = isEnabled(options)

  // skill 真实展开（含来源/插件名——v2.1.299+；旧版记 -）
  on('skill.prompt', ($, e, next) => {
    if (enabled) {
      const src = skillSourceOf(e)
      void recordSkill($, e.skill, src.source, src.pluginName)
    }
    return next(e)
  }).catch(async (_$, _e, next) => next(_e))

  // agent 类型被提供给模型（死 agent 分母信号；会话内同类型去重）
  on('agent.offer', ($, e, next) => {
    if (enabled) void recordOffer($, e.agent, e.source)
    return next(e)
  }).catch(async (_$, _e, next) => next(_e))

  // 子代理真实启动（deny 不记）；next 结果带回 agentId，登记归型映射
  on('agent.spawn', async ($, e, next) => {
    const result = await next(e)
    if (enabled && result !== undefined && !('deny' in result)) {
      rememberAgent(agentTypes, result.agentId, e.subagentType)
      void recordSpawn($, e.subagentType, result.model)
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))

  // 每 turn 的 token 用量（含子代理 turn）；无 usage（零响应）不记
  on('turn.complete', async ($, e, next) => {
    const result = await next(e)
    if (enabled && e.usage !== undefined) {
      void recordTurn($, e.durationMs, e.usage, e.agentId)
    }
    return result
  }).catch(async (_$, _e, next) => next(_e))
}

// —— 台账写入（$ 只出现在模块顶层函数里——validate 硬约束）——

/** 追加一行台账（fire-and-forget；失败静默，绝不阻塞事件链） */
function append($: Engine, etype: string, sid: string, cwd: string, parts: readonly string[]): void {
  void $.process
    .run(['python3', `${$.plugin.root}/scripts/obs-capture.py`, '--append', etype, sid, cwd, ...parts], {
      timeoutMs: APPEND_TIMEOUT_MS,
    })
    .catch(() => {}) // 静默红线：写失败不弹错
}

/** 取会话标识 [sid, cwd]；失败按空串记（python 侧照样成行） */
async function contextOf($: Engine): Promise<[string, string]> {
  const sid = await $.session.id().catch(() => '')
  const cwd = await $.session.cwd().catch(() => '')
  return [sid, cwd]
}

/** skill.prompt 记账 */
async function recordSkill(
  $: Engine,
  skill: string,
  source: string | undefined,
  pluginName: string | undefined,
): Promise<void> {
  try {
    const [sid, cwd] = await contextOf($)
    append($, 'skill-prompt', sid, cwd, [
      skillNameOf(skill, pluginName),
      `src=${source ?? '-'}`,
      `plugin=${pluginName ?? '-'}`,
    ])
  } catch {
    // 静默红线
  }
}

/** agent.spawn 记账 */
async function recordSpawn($: Engine, subagentType: string, model: string): Promise<void> {
  try {
    const [sid, cwd] = await contextOf($)
    append($, 'agent-spawn', sid, cwd, [subagentType, `model=${model}`])
  } catch {
    // 静默红线
  }
}

/** agent.offer 记账（会话内同类型只记一次） */
async function recordOffer($: Engine, type: string, source: string | undefined): Promise<void> {
  try {
    const [sid, cwd] = await contextOf($)
    if (sid !== '' && !offerFirstTime(offered, sid, type)) return
    append($, 'agent-offer', sid, cwd, [type, `src=${source ?? '-'}`])
  } catch {
    // 静默红线
  }
}

/** turn.complete 记账 */
async function recordTurn(
  $: Engine,
  durationMs: number,
  usage: TurnUsageLike,
  agentId: string | undefined,
): Promise<void> {
  try {
    const [sid, cwd] = await contextOf($)
    append($, 'turn', sid, cwd, turnPartsOf(durationMs, usage, agentTypeOf(agentTypes, agentId)))
  } catch {
    // 静默红线
  }
}
