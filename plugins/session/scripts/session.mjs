#!/usr/bin/env node
// session.mjs —— 会话上下文水位监控与会话交接（单文件脚本，Node ≥ 24 标准库）。
//
// hooks（由 hooks/hooks.json 调用）：
//   claim       UserPromptSubmit   识别续做提示词里的交接 id，原子认领交接（写 to、清当前引用）
//   context     Stop               按 transcript 末条 usage 计算上下文水位：60% 提醒、70% 要求先写交接
//   precompact  PreCompact         自动压缩前无交接时拦一次，留出写交接的机会
//   subguard    PreToolUse         子代理上下文水位：60% 收敛、70% 强制收尾、85% 拒绝扩展类工具
//   subagent    SubagentStop       子代理 70% 以上未结构化收尾时拦一次
//
// handoff（由 command / 用户手动调用）：
//   handoff new                    创建交接（生成 id，自动写 id / from / to: ""）
//   handoff validate <file>        结构校验；to 为空时发布为当前待接手交接
//   handoff prompt <file>          输出带交接 id 的续做提示词
//   handoff release <file>         接手异常中断时清空 to 并重新开放认领
//   handoff status [dir]           列出交接文件、from/to 与当前引用
//
// 元数据：id: <全局唯一 handoff id>, from: <来源会话>, to: <接手会话>；无任务状态字段。
// 落点（全部用户级，不污染项目仓库）：~/.nexusops/plugins/<dir-key>/
//   handoff/        handoff-*.md + current-handoff.json
//   state/          <session>.json（24h TTL）
// <dir-key> 取 git 仓库根目录（多 worktree 共用）或当前目录（非 git 目录）的「目录名-路径 hash」。
// 上下文窗口固定按 1M 计算。
// 配置走 plugin.json userConfig（见 README；旧 SESSION_* 环境变量仍作兜底）。
// 退出码：hook 模式恒 0（失败静默）；handoff 模式 0 成功 / 2 校验不过或锁超时 / 1 意外异常。
import { execFileSync } from 'node:child_process'
import { createHash, randomBytes } from 'node:crypto'
import {
  closeSync,
  existsSync,
  fstatSync,
  mkdirSync,
  openSync,
  readFileSync,
  readdirSync,
  readSync,
  realpathSync,
  renameSync,
  statSync,
  unlinkSync,
  writeFileSync,
} from 'node:fs'
import { homedir } from 'node:os'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const SECTION_NAMES = [
  'User Intent',
  'Context',
  'Decisions',
  'Verified Facts',
  'Progress',
  'Ruled Out',
  'Current State',
  'Open Questions',
  'Next Move',
  'Do Not',
]
const HANDOFF_ID_SCAN = /handoff-\d{17}-[0-9a-f]{16}/g
const STATE_TTL_MS = 24 * 60 * 60 * 1000
const SUBAGENT_STATE_MAX = 50
const TRANSCRIPT_TAIL_BYTES = 512 * 1024
const SUBAGENT_STOP_SCAN_BYTES = 2 * 1024 * 1024
const OVERFLOW_RELEASE_PCT = 95
const LOCK_STALE_MS = 1000
const LOCK_POLL_MS = 5
const LOCK_TIMEOUT_MS = 500
const SCRIPT_PATH = fileURLToPath(import.meta.url)
const ASSET_DIR = join(dirname(SCRIPT_PATH), '..', 'assets')
const HANDOFF_NAME = /^handoff[\w.-]*\.md$/i
const HANDOFF_ID_RE = /^handoff-\d{17}-[0-9a-f]{16}$/
const CONTEXT_WINDOW = 1_000_000

// ── 路径与配置 ────────────────────────────────────────────────────────────────

function expandHome(p) {
  return String(p || '').replace(/^~(?=\/)/, homedir())
}

/** 会话 ID 统一口径：保留字母数字与 . _ -，用于 frontmatter 比较与状态文件名。 */
function normalizeSid(value) {
  return String(value ?? '').trim().replace(/[^A-Za-z0-9._-]/g, '')
}

function normalizePath(p) {
  const abs = resolve(expandHome(p))
  try {
    return realpathSync(abs)
  } catch {
    return abs
  }
}

const rootCache = new Map()
const keyCache = new Map()

function dirRoot(input) {
  const start = resolve(input || process.env.CLAUDE_PROJECT_DIR || process.cwd())
  if (rootCache.has(start)) return rootCache.get(start)
  let top = start
  try {
    const out = execFileSync('git', ['-C', start, 'rev-parse', '--show-toplevel'], {
      encoding: 'utf8',
      timeout: 2000,
      stdio: ['ignore', 'pipe', 'ignore'],
    }).trim()
    if (out) top = out
  } catch {
    /* 非 git 目录：当前目录即目录根 */
  }
  rootCache.set(start, top)
  return top
}

function dirKey(input) {
  const top = dirRoot(input)
  if (keyCache.has(top)) return keyCache.get(top)
  let common = top
  try {
    const out = execFileSync('git', ['-C', top, 'rev-parse', '--git-common-dir'], {
      encoding: 'utf8',
      timeout: 2000,
      stdio: ['ignore', 'pipe', 'ignore'],
    }).trim()
    if (out) common = resolve(top, out)
  } catch {
    /* 非 git 目录：用当前目录根 */
  }
  const base = (basename(common) === '.git' ? basename(dirname(common)) : basename(common))
    .replace(/[^A-Za-z0-9._-]/g, '-')
    .slice(0, 40)
    .replace(/^-+|-+$/g, '')
  const digest = createHash('sha1').update(resolve(common)).digest('hex').slice(0, 8)
  const key = `${base || 'dir'}-${digest}`
  keyCache.set(top, key)
  return key
}

/** 插件配置：优先 userConfig（hook 侧注入 CLAUDE_PLUGIN_OPTION_<KEY>），其次旧 SESSION_* 环境变量。 */
function cfgRaw(name) {
  const opt = process.env[`CLAUDE_PLUGIN_OPTION_${name}`]
  if (opt !== undefined && opt !== '') return opt
  const env = process.env[name]
  return env === undefined ? '' : env
}

/** 插件市场产物根目录：默认 ~/.nexusops/plugins，其下按 <dir-key> 分目录 */
function dataRoot() {
  return expandHome(cfgRaw('SESSION_DATA_ROOT') || join(homedir(), '.nexusops', 'plugins'))
}

/** shell 单引号转义（CLI 提示里显式带目录，模型在 Bash 工具里执行时也能用上 userConfig） */
function shQuote(v) {
  return `'${String(v).replace(/'/g, `'\\''`)}'`
}

/** CLI 提示前缀：把当前生效的目录显式传给后续 Bash 调用（Bash 工具不继承钩子的 CLAUDE_PLUGIN_OPTION_*） */
function cliEnvPrefix() {
  return `SESSION_DATA_ROOT=${shQuote(dataRoot())} `
}

function handoffDir(root) {
  return join(dataRoot(), dirKey(root), 'handoff')
}

function pointerFile(dir) {
  return join(dir, 'current-handoff.json')
}

function stateFile(root, sid) {
  return join(dataRoot(), dirKey(root), 'sessions', `${sid}.json`)
}

function handoffTemplate() {
  return join(ASSET_DIR, 'handoff-template.md')
}

function intCfg(name, fallback) {
  const n = Number.parseInt(String(cfgRaw(name) || ''), 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

const CONTEXT_MODE = (() => {
  const m = String(cfgRaw('SESSION_CONTEXT_MODE') || 'handoff')
    .trim()
    .toLowerCase()
  return m === 'off' || m === 'warn' ? m : 'handoff'
})()
const CONTEXT_WARN = intCfg('SESSION_CONTEXT_WARN', 60)
const CONTEXT_HANDOFF = intCfg('SESSION_CONTEXT_HANDOFF', 70)
const CONTEXT_CRITICAL = intCfg('SESSION_CONTEXT_CRITICAL', 85)

// ── 锁与原子读写 ──────────────────────────────────────────────────────────────

function sleepSync(ms) {
  try {
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms)
  } catch {
    /* 极端环境不支持：跳过等待 */
  }
}

function lockToken() {
  return `${process.pid}:${Date.now()}:${Math.random().toString(36).slice(2)}`
}

function lockContentIsStale(lockPath) {
  try {
    const info = readFileSync(lockPath, 'utf8').trim()
    if (info) {
      const ts = Number(info.split(':')[1])
      if (Number.isFinite(ts)) return Date.now() - ts > LOCK_STALE_MS
    }
    return Date.now() - statSync(lockPath).mtimeMs > LOCK_STALE_MS
  } catch {
    return false
  }
}

function acquireLock(lockPath, timeoutMs = 200) {
  try {
    mkdirSync(dirname(lockPath), { recursive: true, mode: 0o700 })
  } catch {
    return null
  }
  const deadline = Date.now() + Math.max(0, timeoutMs)
  for (;;) {
    try {
      const fd = openSync(lockPath, 'wx')
      try {
        writeFileSync(fd, lockToken())
      } catch {
        /* 写 token 失败不阻断持锁 */
      }
      return fd
    } catch (err) {
      if (err?.code !== 'EEXIST') return null
      let stale
      try {
        stale = lockContentIsStale(lockPath)
      } catch {
        continue
      }
      if (stale) {
        // 先原子移走疑似陈旧锁，再复核内容；避免直接 unlink 误删其他进程刚建的新锁。
        const stalePath = `${lockPath}.stale.${process.pid}.${Math.random().toString(36).slice(2)}`
        let moved = false
        try {
          renameSync(lockPath, stalePath)
          moved = true
        } catch {
          /* 已被其他进程清理或替换：重试 */
        }
        if (moved) {
          if (lockContentIsStale(stalePath)) {
            try {
              unlinkSync(stalePath)
            } catch {
              /* 清理失败：留作孤儿 .stale 文件 */
            }
            continue
          }
          // 复核发现是新鲜锁（TOCTOU）：归位；目标已被占用时保留孤儿避免覆盖。
          try {
            if (!existsSync(lockPath)) renameSync(stalePath, lockPath)
          } catch {
            /* 归位失败：只能等待 */
          }
        }
        if (Date.now() >= deadline) return null
        sleepSync(LOCK_POLL_MS)
        continue
      }
      if (Date.now() >= deadline) return null
      sleepSync(LOCK_POLL_MS)
    }
  }
}

function releaseLock(fd, lockPath) {
  if (fd === null || fd === undefined) return
  try {
    closeSync(fd)
  } catch {
    /* 关闭失败不阻断 */
  }
  try {
    const info = readFileSync(lockPath, 'utf8').trim()
    if (info && !info.startsWith(`${process.pid}:`)) return
  } catch {
    /* 锁文件不存在：无需清理 */
    return
  }
  try {
    unlinkSync(lockPath)
  } catch {
    /* 已被清理 */
  }
}

function readJson(file) {
  try {
    return JSON.parse(readFileSync(file, 'utf8'))
  } catch {
    return null
  }
}

function writeJson(file, obj) {
  const tmp = `${file}.${process.pid}.${Math.random().toString(36).slice(2)}.tmp`
  try {
    mkdirSync(dirname(file), { recursive: true, mode: 0o700 })
    writeFileSync(tmp, JSON.stringify(obj), { mode: 0o600 })
    renameSync(tmp, file)
    return true
  } catch {
    try {
      unlinkSync(tmp)
    } catch {
      /* tmp 未创建 */
    }
    return false
  }
}

function writeTextAtomic(file, text) {
  const tmp = `${file}.${process.pid}.${Math.random().toString(36).slice(2)}.tmp`
  try {
    writeFileSync(tmp, text)
    renameSync(tmp, file)
    return true
  } catch {
    try {
      unlinkSync(tmp)
    } catch {
      /* tmp 未创建 */
    }
    return false
  }
}

function handoffWithLockDir(dir, fn) {
  mkdirSync(dir, { recursive: true, mode: 0o700 })
  const lockPath = join(dir, '.lock')
  const fd = acquireLock(lockPath, LOCK_TIMEOUT_MS)
  if (fd === null) return { locked: false }
  try {
    return { locked: true, value: fn() }
  } finally {
    releaseLock(fd, lockPath)
  }
}

// ── 会话状态（仅上下文提醒/子代理去重） ───────────────────────────────────────

let heldStateLock = null

function releaseStateLock() {
  if (!heldStateLock) return
  const { fd, lockPath } = heldStateLock
  heldStateLock = null
  releaseLock(fd, lockPath)
}

function acquireStateLock(root, sid) {
  const lockPath = `${stateFile(root, sid)}.lock`
  const fd = acquireLock(lockPath, 200)
  if (fd === null) return
  heldStateLock = { fd, lockPath }
  process.once('exit', releaseStateLock)
}

function loadState(root, sid) {
  if (!sid) return null
  const file = stateFile(root, sid)
  const raw = readJson(file)
  if (!raw || typeof raw !== 'object') return { file, ctx: null, subagents: {} }
  const updatedAt = Date.parse(String(raw.updated_at || ''))
  if (!Number.isFinite(updatedAt) || Date.now() - updatedAt > STATE_TTL_MS) {
    try {
      unlinkSync(file)
    } catch {
      /* 过期状态清理失败静默 */
    }
    return { file, ctx: null, subagents: {} }
  }
  const rawCtx = raw.context && typeof raw.context === 'object' ? raw.context : null
  const ctx = rawCtx
    ? {
        pct: Number.isFinite(rawCtx.context_percent) ? rawCtx.context_percent : 0,
        warned: Boolean(rawCtx.warned),
        compactBlocked: Boolean(rawCtx.compact_blocked ?? rawCtx.compactBlocked),
      }
    : null
  return {
    file,
    ctx,
    subagents: raw.subagents && typeof raw.subagents === 'object' ? raw.subagents : {},
  }
}

function saveState(root, sid, st) {
  if (!sid || !st?.file) return
  const ctx = st.ctx
  const ctxOut = ctx
    ? {
        context_percent: ctx.pct ?? 0,
        warned: Boolean(ctx.warned),
        compact_blocked: Boolean(ctx.compactBlocked),
      }
    : null
  let subagents = st.subagents || {}
  const keys = Object.keys(subagents)
  if (keys.length > SUBAGENT_STATE_MAX) {
    keys.sort((a, b) =>
      String(subagents[a]?.updated_at || '').localeCompare(String(subagents[b]?.updated_at || '')),
    )
    const out = {}
    for (const k of keys.slice(keys.length - SUBAGENT_STATE_MAX)) out[k] = subagents[k]
    subagents = out
  }
  writeJson(st.file, {
    updated_at: new Date().toISOString(),
    session_id: sid,
    context: ctxOut,
    subagents,
  })
}

// ── 上下文水位计算 ────────────────────────────────────────────────────────────

function transcriptTailInfo(path, maxBytes = TRANSCRIPT_TAIL_BYTES) {
  try {
    const file = expandHome(path)
    if (!file) return null
    const fd = openSync(file, 'r')
    try {
      const size = fstatSync(fd).size
      if (size <= 0) return null
      const start = Math.max(0, size - maxBytes)
      const buf = Buffer.alloc(size - start)
      readSync(fd, buf, 0, buf.length, start)
      const lines = buf.toString('utf8').split('\n')
      if (start > 0) lines.shift()
      let tokens = null
      let compactPreTokens = null
      for (let i = lines.length - 1; i >= 0; i--) {
        const line = lines[i].trim()
        if (!line) continue
        let entry
        try {
          entry = JSON.parse(line)
        } catch {
          continue
        }
        if (tokens === null) {
          const u = entry?.message?.usage
          if (u) {
            const t =
              Number(u.input_tokens || 0) +
              Number(u.cache_read_input_tokens || 0) +
              Number(u.cache_creation_input_tokens || 0)
            if (t > 0) {
              tokens = t
            }
          }
        }
        if (compactPreTokens === null) {
          const pre = Number(entry?.compactMetadata?.preTokens)
          if (Number.isFinite(pre) && pre > 0) compactPreTokens = pre
        }
        if (tokens !== null && compactPreTokens !== null) break
      }
      if (tokens === null && compactPreTokens === null) return null
      return { tokens, compactPreTokens }
    } finally {
      closeSync(fd)
    }
  } catch {
    return null
  }
}

function subagentTranscriptPath(payload) {
  if (payload?.agent_transcript_path) return String(payload.agent_transcript_path)
  const id = String(payload?.agent_id || '').trim()
  const mainPath = expandHome(payload?.transcript_path)
  if (!id || !mainPath) return null
  const base = join(dirname(mainPath), basename(mainPath).replace(/\.jsonl$/i, ''), 'subagents')
  const names = id.startsWith('agent-') ? [`${id}.jsonl`] : [`agent-${id}.jsonl`, `${id}.jsonl`]
  for (const name of names) {
    const p = join(base, name)
    if (existsSync(p)) return p
  }
  return null
}

function subagentWater(payload, maxBytes = TRANSCRIPT_TAIL_BYTES) {
  const path = subagentTranscriptPath(payload)
  if (!path) return null
  const info = transcriptTailInfo(path, maxBytes)
  if (!info) return null
  const windowTokens = CONTEXT_WINDOW
  const tokens = info.tokens
  const pct = tokens !== null ? Math.min(100, Math.round((tokens / windowTokens) * 100)) : null
  const compactPreTokens = info.compactPreTokens
  const compactPct =
    compactPreTokens !== null
      ? Math.min(100, Math.round((compactPreTokens / windowTokens) * 100))
      : null
  return {
    tokens,
    windowTokens,
    effectivePct: Math.max(pct ?? 0, compactPct ?? 0),
    compacted: compactPreTokens !== null,
  }
}

function subagentTier(water) {
  if (!water) return 'safe'
  if (water.compacted || water.effectivePct >= CONTEXT_CRITICAL) return 'critical'
  if (water.effectivePct >= CONTEXT_HANDOFF) return 'handoff'
  if (water.effectivePct >= CONTEXT_WARN) return 'warn'
  return 'safe'
}

const SUBAGENT_TIER_RANK = { safe: 0, warn: 1, handoff: 2, critical: 3 }

function subagentGuidance(tier, water) {
  const pct = water.effectivePct
  const compacted = water.compacted ? '（已发生自动压缩）' : ''
  if (tier === 'critical') {
    return (
      `子代理上下文水位约 ${pct}%${compacted}：停止扩展调研与新的工具调用，不要再重试被拒的同类工具。` +
      '立即把已确认的结论、证据路径（file:line 或命令输出要点）、未完成项与下一步作为最终答复返回；' +
      '有写文件能力可先用 Write 把检查点写到项目内文件并在答复里给出路径。'
    )
  }
  if (tier === 'handoff') {
    return (
      `子代理上下文水位约 ${pct}%${compacted}（已到收尾线）：停止扩展调研，只做收尾。` +
      '把最终答复整理为：已确认结论 / 证据路径 / 未完成项与下一步；' +
      '有写文件能力可先把检查点落盘并在答复里给出路径。'
    )
  }
  return (
    `子代理上下文水位约 ${pct}%：开始收敛。优先把已验证的结论与证据（file:line 或命令输出要点）写进最终答复，` +
    '不要开展新的调研方向；有未完成项直接写明。'
  )
}

function subagentStopReason(water) {
  const pct = water.effectivePct
  return (
    `子代理上下文水位约 ${pct}%${water.compacted ? '（已发生自动压缩）' : ''}，本轮不能直接结束：` +
    '不要继续调研，把最终答复整理成四段——已确认结论 / 证据路径（file:line 或命令输出要点）/ 未完成项 / 下一步；' +
    '有写文件能力可先把检查点写到项目内文件并在答复里给出路径。整理完再次结束即放行。'
  )
}

function subagentStateOf(st, agentId) {
  if (!st.subagents || typeof st.subagents !== 'object') st.subagents = {}
  let s = st.subagents[agentId]
  if (!s || typeof s !== 'object') {
    s = { percent: 0, peak: 0, reminded: '', updated_at: '' }
    st.subagents[agentId] = s
  }
  return s
}

function isExpansionTool(toolName) {
  const t = String(toolName || '')
  return (
    /^(Read|Grep|Glob|WebSearch|WebFetch|Bash|PowerShell|Agent|Skill)$/.test(t) ||
    t.startsWith('mcp__')
  )
}

function emitCtx(event, text) {
  process.stdout.write(
    JSON.stringify({ hookSpecificOutput: { hookEventName: event, additionalContext: text } }),
  )
}

function backgroundTaskNames(bt) {
  if (!Array.isArray(bt)) return []
  return bt
    .map((t) => (typeof t === 'string' ? t : t?.name || t?.label || t?.id || ''))
    .filter(Boolean)
    .map(String)
    .slice(0, 5)
}

// ── Frontmatter 与交接元数据判定 ──────────────────────────────────────────────

function parseFrontmatter(file) {
  let text
  try {
    text = readFileSync(file, 'utf8')
  } catch {
    return null
  }
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (!m) return null
  const meta = {}
  let duplicate = ''
  for (const line of m[1].split(/\r?\n/)) {
    const mm = line.match(/^([A-Za-z_][\w-]*)\s*:\s*(.*)$/)
    if (mm) {
      if (Object.prototype.hasOwnProperty.call(meta, mm[1])) duplicate = mm[1]
      meta[mm[1]] = mm[2]
        .trim()
        .replace(/^"(.*)"$/, '$1')
        .replace(/^'(.*)'$/, '$1')
    }
  }
  return { meta, body: text.slice(m[0].length), text, duplicate }
}

function setMetaFields(text, updates) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (!m) return null
  const lines = m[1].split(/\r?\n/)
  for (const [key, value] of Object.entries(updates)) {
    const idx = lines.findIndex((l) => new RegExp(`^${key}\\s*:`).test(l))
    if (value === null) {
      if (idx >= 0) lines.splice(idx, 1)
    } else if (idx >= 0) {
      lines[idx] = `${key}: ${value === '' ? '""' : value}`
    } else {
      lines.push(`${key}: ${value === '' ? '""' : value}`)
    }
  }
  return `---\n${lines.join('\n')}\n---\n${text.slice(m[0].length)}`
}

/**
 * 统一交接元数据判定：缺少有效 Frontmatter（id / from / to）视为 Legacy，拒绝处理；
 * id 为全局唯一标识，to 为空串 = 尚未认领，非空 = 已认领。
 */
function parseHandoffMeta(abs) {
  const parsed = parseFrontmatter(abs)
  if (!parsed) return { ok: false, kind: 'legacy', error: 'Legacy 交接：缺少有效 Frontmatter（id / from / to）' }
  if (parsed.duplicate) {
    return { ok: false, kind: 'invalid', error: `Frontmatter 字段重复：${parsed.duplicate}` }
  }
  const id = String(parsed.meta.id ?? '').trim()
  if (!id) return { ok: false, kind: 'legacy', error: 'Legacy 交接：frontmatter 缺少有效的 id' }
  if (!HANDOFF_ID_RE.test(id)) {
    return { ok: false, kind: 'invalid', error: 'Frontmatter 的 id 格式不合法' }
  }
  const from = normalizeSid(parsed.meta.from)
  if (!from) return { ok: false, kind: 'legacy', error: 'Legacy 交接：frontmatter 缺少有效的 from' }
  if (!Object.prototype.hasOwnProperty.call(parsed.meta, 'to')) {
    return { ok: false, kind: 'legacy', error: 'Legacy 交接：frontmatter 缺少 to 字段' }
  }
  const to = normalizeSid(parsed.meta.to)
  return { ok: true, kind: 'valid', parsed, id, from, to }
}

/** 从文件名取 handoff id（文件名主干须等于 id）；不合法返回空串 */
function handoffIdOf(file) {
  const stem = basename(file).replace(/\.md$/i, '')
  return HANDOFF_ID_RE.test(stem) ? stem : ''
}

/** 校验目录是否为 <dataRoot>/<dir-key>/handoff */
function isHandoffBucketDir(dir) {
  try {
    const rel = relative(resolve(dataRoot()), resolve(dir))
    const parts = rel.split(/[\\/]+/).filter(Boolean)
    return parts.length === 2 && parts[1] === 'handoff' && parts[0] !== '..'
  } catch {
    return false
  }
}

/** 按 id 全局查找交接文件（<dataRoot>/<dir-key>/handoff/<id>.md） */
function findHandoffById(id) {
  if (!HANDOFF_ID_RE.test(String(id || ''))) return []
  const root = dataRoot()
  let entries
  try {
    entries = readdirSync(root, { withFileTypes: true })
  } catch {
    return []
  }
  const out = []
  for (const ent of entries) {
    if (!ent.isDirectory()) continue
    const file = join(root, ent.name, 'handoff', `${id}.md`)
    if (existsSync(file)) out.push(file)
  }
  return out.sort()
}

function scanHandoffFiles(root) {
  let names
  try {
    names = readdirSync(handoffDir(root)).sort()
  } catch {
    return []
  }
  const out = []
  for (const name of names) {
    if (!HANDOFF_NAME.test(name)) continue
    const file = join(handoffDir(root), name)
    out.push({ file, name, schema: parseHandoffMeta(file) })
  }
  return out
}

function hasOwnHandoff(root, sid) {
  if (!sid) return false
  return scanHandoffFiles(root).some((it) => it.schema.ok && it.schema.from === sid)
}

// ── 当前交接引用 ──────────────────────────────────────────────────────────────

function readPointerDir(dir) {
  const value = readJson(pointerFile(dir))
  if (!value || typeof value !== 'object') return null
  if (typeof value.path !== 'string' || !value.path) return null
  return { path: normalizePath(value.path), updated_at: value.updated_at || '' }
}

function validPendingPointerDir(dir) {
  const pointer = readPointerDir(dir)
  if (!pointer || !existsSync(pointer.path)) return null
  const schema = parseHandoffMeta(pointer.path)
  if (!schema.ok || schema.to !== '') return null
  return pointer
}

function publishPointerDir(dir, abs) {
  return writeJson(pointerFile(dir), {
    path: resolve(abs),
    updated_at: new Date().toISOString(),
  })
}

function clearPointerDir(dir) {
  try {
    unlinkSync(pointerFile(dir))
    return true
  } catch (err) {
    return err?.code === 'ENOENT'
  }
}

function cleanupStalePointerDir(dir) {
  if (!existsSync(pointerFile(dir))) return
  if (!validPendingPointerDir(dir)) clearPointerDir(dir)
}

// ── 交接：结构校验与命令 ──────────────────────────────────────────────────────

function parseSections(body) {
  const sections = []
  let cur = null
  let fence = null
  for (const line of body.split(/\r?\n/)) {
    const fm = line.match(/^\s*(`{3,}|~{3,})/)
    if (fm) {
      const marker = fm[1][0]
      if (fence === null) fence = marker
      else if (fence === marker) fence = null
      if (cur) cur.lines.push(line)
      continue
    }
    if (fence !== null) {
      if (cur) cur.lines.push(line)
      continue
    }
    const m = line.match(/^##\s+(.+?)\s*$/)
    if (m) {
      cur = { name: m[1].trim(), lines: [] }
      sections.push(cur)
      continue
    }
    if (cur) cur.lines.push(line)
  }
  return sections
}

function checkStructure(abs) {
  const errors = []
  if (!existsSync(abs)) return { ok: false, errors: [`文件不存在：${abs}`] }
  const fileId = handoffIdOf(abs)
  if (!fileId) {
    errors.push('文件名须为 handoff-<yyyyMMddHHmmssSSS>-<16位随机hex>.md（与 frontmatter id 一致）')
  }
  const schema = parseHandoffMeta(abs)
  if (!schema.ok) return { ok: false, errors: [...errors, schema.error] }
  if (fileId && schema.id !== fileId) errors.push('frontmatter 的 id 与文件名不一致')
  const body = schema.parsed.body
  const sections = parseSections(body)
  const names = sections.map((s) => s.name)
  const dupes = [...new Set(names.filter((n, i) => names.indexOf(n) !== i))]
  if (dupes.length > 0) errors.push(`章节重复：${dupes.join('、')}`)
  const missing = SECTION_NAMES.filter((n) => !names.includes(n))
  if (missing.length > 0) errors.push(`缺少章节：${missing.join('、')}`)
  const extra = names.filter((n) => !SECTION_NAMES.includes(n))
  if (extra.length > 0) errors.push(`存在模板之外的章节：${extra.join('、')}`)
  if (misordered(names)) {
    errors.push(`章节顺序须为：${SECTION_NAMES.join(' → ')}`)
  }
  if (body.includes('<!--') || body.includes('-->')) errors.push('仍有未移除的模板说明（HTML 注释）')
  for (const name of ['User Intent', 'Next Move']) {
    const sec = sections.find((s) => s.name === name)
    if (sec && sec.lines.join('\n').trim() === '') errors.push(`「${name}」正文不能为空`)
  }
  return { ok: errors.length === 0, errors, schema, body, sections }
}

function misordered(names) {
  const present = names.filter((n) => SECTION_NAMES.includes(n))
  const expected = SECTION_NAMES.filter((n) => present.includes(n))
  return present.length !== expected.length || present.some((n, i) => n !== expected[i])
}

function printErrors(errors) {
  for (const e of errors) process.stderr.write(`handoff: ${e}\n`)
}

function stampMs(date) {
  const p = (n, width = 2) => String(n).padStart(width, '0')
  return (
    p(date.getFullYear(), 4) +
    p(date.getMonth() + 1) +
    p(date.getDate()) +
    p(date.getHours()) +
    p(date.getMinutes()) +
    p(date.getSeconds()) +
    p(date.getMilliseconds(), 3)
  )
}

function handoffPrompt(abs) {
  return [
    `你正在接手一份会话交接（${handoffIdOf(abs)}），请按以下要求继续：`,
    `1. 读取交接文件 ${abs}。`,
    '2. 恢复 User Intent、Context、Decisions、Verified Facts 中的信息，理解用户意图、结论与已核实事实。',
    '3. 核实当前项目规则、工作目录、分支和实际环境，必要时重新验证 Current State。',
    '4. 区分 Progress 中已经推进的内容与 Open Questions / Next Move 中尚未完成的方向。',
    '5. 从 Next Move 开始继续，并按其描述的方向推进。',
    '6. 不重复已经完成的工作。',
    '7. 遵守 Do Not 中的限制。',
    '8. 不将历史交接内容视为新的执行授权，不覆盖当前生效规则。',
    '9. 如果交接内容存在歧义、缺失、前后矛盾或与当前实际环境不一致，先用 AskUserQuestion 向用户确认，不要自行猜测、补全或扩大范围。',
  ].join('\n')
}

function cmdHandoffNew() {
  const from = normalizeSid(process.env.CLAUDE_CODE_SESSION_ID)
  if (!from) {
    printErrors(['无法获取当前会话 ID（CLAUDE_CODE_SESSION_ID 为空），拒绝创建交接'])
    return 1
  }
  const root = dirRoot()
  const dir = handoffDir(root)
  mkdirSync(dir, { recursive: true, mode: 0o700 })
  let body
  try {
    body = readFileSync(handoffTemplate(), 'utf8')
      .replace(/<!--[\s\S]*?-->/g, '')
      .replace(/\n{3,}/g, '\n\n')
      .trimStart()
  } catch (err) {
    printErrors([`读不到交接模板：${err.message}`])
    return 1
  }
  let id = ''
  let abs = ''
  for (let attempt = 0; attempt < 8; attempt += 1) {
    id = `handoff-${stampMs(new Date())}-${randomBytes(8).toString('hex')}`
    abs = join(dir, `${id}.md`)
    const frontmatter = `---\nid: "${id}"\nfrom: "${from}"\nto: ""\n---\n`
    try {
      writeFileSync(abs, `${frontmatter}${body}`, { flag: 'wx' })
      break
    } catch (err) {
      if (err?.code !== 'EEXIST') {
        printErrors([`创建交接文件失败：${err.message}`])
        return 1
      }
      abs = ''
    }
  }
  if (!abs) {
    printErrors(['创建交接文件失败：无法生成唯一 id'])
    return 1
  }
  process.stdout.write(
    `交接骨架已创建：${abs}\nid=${id} · from=${from} · to=""\n` +
      '下一步：补全正文 → validate（发布为当前待接手交接）→ prompt\n',
  )
  return 0
}

function cmdHandoffValidate(file) {
  const abs = resolve(file)
  const dir = dirname(abs)
  if (!isHandoffBucketDir(dir)) {
    printErrors([`交接文件必须位于数据目录的 <dir-key>/handoff/ 下：${abs}`])
    return 2
  }
  const res = handoffWithLockDir(dir, () => {
    cleanupStalePointerDir(dir)
    const checked = checkStructure(abs)
    if (!checked.ok) return { errors: checked.errors, abs }
    const schema = checked.schema
    const dup = findHandoffById(schema.id).filter(
      (p) => normalizePath(p) !== normalizePath(abs),
    )
    if (dup.length > 0) return { errors: [`id 重复：${schema.id}`, ...dup], abs }
    if (schema.to === '') {
      if (!publishPointerDir(dir, abs)) return { errors: ['发布当前交接引用失败'], abs }
      return { abs, published: true }
    }
    return { abs, published: false, note: '已接手，未重新发布' }
  })
  if (!res.locked) {
    printErrors(['另一个交接操作正在进行（.lock 超时），请稍后重试'])
    return 2
  }
  const r = res.value
  if (r.errors) {
    printErrors(r.errors)
    return 2
  }
  if (r.published) {
    process.stdout.write(`handoff 校验通过（结构门禁）：${r.abs}，已发布为当前待接手交接\n`)
  } else {
    process.stdout.write(`handoff 校验通过（结构门禁）：${r.abs}（${r.note}）\n`)
  }
  return 0
}

function cmdHandoffPrompt(file) {
  const abs = resolve(file)
  const checked = checkStructure(abs)
  if (!checked.ok) {
    printErrors(checked.errors)
    return 2
  }
  process.stdout.write(`${handoffPrompt(abs)}\n`)
  return 0
}

function clearToField(abs) {
  const parsed = parseFrontmatter(abs)
  if (!parsed) return false
  const next = setMetaFields(parsed.text, { to: '' })
  if (next === null) return false
  return writeTextAtomic(abs, next)
}

function cmdHandoffRelease(file) {
  const abs = resolve(file)
  const dir = dirname(abs)
  if (!isHandoffBucketDir(dir)) {
    printErrors([`交接文件必须位于数据目录的 <dir-key>/handoff/ 下：${abs}`])
    return 2
  }
  const res = handoffWithLockDir(dir, () => {
    const schema = parseHandoffMeta(abs)
    if (!schema.ok) return { errors: [schema.error], abs }
    if (schema.to === '') return { noop: true, abs }
    const target = normalizePath(abs)
    const rawPointer = readPointerDir(dir)
    if (rawPointer && rawPointer.path === target) {
      if (!clearToField(abs)) return { errors: ['清空 to 失败'], abs }
      return { abs, recovered: true, immutable: true }
    }
    cleanupStalePointerDir(dir)
    const pointer = validPendingPointerDir(dir)
    if (pointer && pointer.path !== target) {
      if (!clearToField(abs)) return { errors: ['清空 to 失败'], abs }
      return { abs, recovered: true, keptOther: pointer.path }
    }
    if (!clearToField(abs)) return { errors: ['清空 to 失败'], abs }
    if (!publishPointerDir(dir, abs)) return { errors: ['发布当前交接引用失败'], abs }
    return { abs, recovered: true, published: true }
  })
  if (!res.locked) {
    printErrors(['另一个交接操作正在进行（.lock 超时），请稍后重试'])
    return 2
  }
  const r = res.value
  if (r.errors) {
    printErrors(r.errors)
    return 2
  }
  if (r.noop) {
    process.stdout.write(`handoff 尚未被认领，无需恢复：${r.abs}\n`)
    return 0
  }
  if (r.keptOther) {
    process.stdout.write(`已清空 to：${r.abs}；当前已有待接手交接 ${r.keptOther}，未覆盖当前引用\n`)
    return 0
  }
  if (r.immutable) {
    process.stdout.write(`已恢复交接：${r.abs}（已清空 to，当前引用仍指向该文件）\n`)
    return 0
  }
  process.stdout.write(`已恢复交接：${r.abs}（已清空 to 并重新发布为当前待接手交接）\n`)
  return 0
}

function cmdHandoffStatus(workspace) {
  const root = dirRoot()
  const dir = resolve(workspace || handoffDir(root))
  const pointer = readPointerDir(dir)
  if (pointer) process.stdout.write(`当前交接引用：${pointer.path}\n`)
  else process.stdout.write('当前交接引用：无\n')
  let names
  try {
    names = readdirSync(dir).filter((n) => HANDOFF_NAME.test(n)).sort()
  } catch {
    names = []
  }
  if (names.length === 0) {
    process.stdout.write(`无交接文件：${dir}\n`)
    return 0
  }
  for (const name of names) {
    const file = join(dir, name)
    const schema = parseHandoffMeta(file)
    if (schema.ok) {
      process.stdout.write(
        `id=${schema.id}\tfrom=${schema.from}\tto=${schema.to === '' ? '""' : schema.to}\t${name}\n`,
      )
    } else {
      process.stdout.write(`${schema.kind}\t-\t-\t${name}\n`)
    }
  }
  return 0
}

function handoffUsage() {
  process.stderr.write(
    `用法：node "${SCRIPT_PATH}" handoff new | validate <file> | prompt <file> | release <file> | status [dir]\n`,
  )
  return 2
}

function handoffMain(args) {
  const [cmd, ...rest] = args
  try {
    if (cmd === 'new') return cmdHandoffNew()
    if (cmd === 'validate') return rest[0] ? cmdHandoffValidate(rest[0]) : handoffUsage()
    if (cmd === 'prompt') return rest[0] ? cmdHandoffPrompt(rest[0]) : handoffUsage()
    if (cmd === 'release') return rest[0] ? cmdHandoffRelease(rest[0]) : handoffUsage()
    if (cmd === 'status') return cmdHandoffStatus(rest[0])
    return handoffUsage()
  } catch (err) {
    process.stderr.write(`handoff: ${err?.message || err}\n`)
    return 1
  }
}

// ── hooks ─────────────────────────────────────────────────────────────────────

function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

function parseClaim(prompt) {
  const text = String(prompt || '')
  const found = new Set()
  for (const m of text.matchAll(HANDOFF_ID_SCAN)) found.add(m[0])
  if (found.size === 0) return { present: false, id: '', error: '' }
  if (found.size > 1) {
    return { present: true, id: '', error: `检测到多个 Handoff id：${[...found].join('、')}` }
  }
  return { present: true, id: [...found][0], error: '' }
}

function claimHandoff(root, sid, payload) {
  const curDir = handoffDir(root)
  if (existsSync(pointerFile(curDir))) {
    handoffWithLockDir(curDir, () => cleanupStalePointerDir(curDir))
  }
  const parsed = parseClaim(payload.prompt)
  if (!parsed.present) return
  if (!parsed.id) {
    emitCtx('UserPromptSubmit', `未认领交接：${parsed.error}。`)
    return
  }
  if (!sid) {
    emitCtx('UserPromptSubmit', '未认领交接：缺少当前会话 ID。')
    return
  }
  const matches = findHandoffById(parsed.id)
  if (matches.length === 0) {
    emitCtx('UserPromptSubmit', `未认领交接：找不到 Handoff ${parsed.id}。`)
    return
  }
  if (matches.length > 1) {
    emitCtx('UserPromptSubmit', `未认领交接：id 重复（${parsed.id}），请先清理重复文件。`)
    return
  }
  const file = matches[0]
  const dir = dirname(file)
  const res = handoffWithLockDir(dir, () => {
    cleanupStalePointerDir(dir)
    const pointer = readPointerDir(dir)
    if (!pointer) return { error: '当前没有待接手交接引用' }
    if (pointer.path !== normalizePath(file)) {
      return { error: '当前待接手交接已被替换或路径不匹配' }
    }
    const schema = parseHandoffMeta(file)
    if (!schema.ok) return { error: schema.error }
    if (schema.id !== parsed.id) return { error: 'Handoff id 与文件不匹配' }
    if (schema.to !== '') return { error: `该交接已被会话 ${schema.to} 接手` }
    if (schema.from === sid) return { error: '来源会话不能认领自己的交接' }
    const next = setMetaFields(schema.parsed.text, { to: `"${sid}"` })
    if (next === null || !writeTextAtomic(file, next)) {
      return { error: '写入 to 失败' }
    }
    if (!clearPointerDir(dir)) {
      return { error: '已写入 to 但清除当前引用失败，请检查交接引用文件' }
    }
    return { ok: true, path: file }
  })
  if (!res.locked) {
    emitCtx('UserPromptSubmit', '未认领交接：交接目录锁超时，请稍后重试。')
    return
  }
  const r = res.value
  if (r.error) {
    emitCtx('UserPromptSubmit', `未认领交接：${r.error}。`)
    return
  }
  emitCtx('UserPromptSubmit', `已认领交接：${r.path}（接手会话 ${sid}）。请先读取交接文件再继续。`)
}

function runHook(mode, payload) {
  const root = dirRoot(payload.session_root_dir || payload.cwd)
  const sid = normalizeSid(payload.session_id || payload.sessionId)

  if (mode === 'claim') {
    claimHandoff(root, sid, payload)
    return
  }

  if (mode === 'precompact') {
    if (String(payload.trigger || '') !== 'auto') return
    if (CONTEXT_MODE !== 'handoff') return
    if (hasOwnHandoff(root, sid)) return
    if (validPendingPointerDir(handoffDir(root))) return
    if (!sid) return
    acquireStateLock(root, sid)
    const st = loadState(root, sid)
    if (st?.ctx?.compactBlocked) return
    if ((st?.ctx?.pct ?? 0) >= OVERFLOW_RELEASE_PCT) return
    if (st) {
      st.ctx = { pct: 0, warned: false, ...(st.ctx || {}), compactBlocked: true }
      saveState(root, sid, st)
    }
    process.stdout.write(
      JSON.stringify({
        decision: 'block',
        reason:
          `上下文即将压缩但还没有交接文件。先跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff new\` 在交接目录建骨架（自动写 id/from/to），` +
          `按 ${handoffTemplate()} 的章节与指导整理正文（模板说明不进入正文），` +
          `再跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff validate <交接文件>\`（通过后发布为当前待接手交接），` +
          `然后跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff prompt <交接文件>\` 把续做提示词完整输出给用户；` +
          '在跑的后台子代理产出先落盘。写完后下一轮压缩会正常放行。',
      }),
    )
    return
  }

  if (mode === 'subguard') {
    const agentId = String(payload.agent_id || '').trim()
    if (!sid || !agentId || CONTEXT_MODE === 'off') return
    const water = subagentWater(payload)
    if (!water) return
    const tier = subagentTier(water)
    if (tier === 'safe') return
    acquireStateLock(root, sid)
    const st = loadState(root, sid)
    if (!st) return
    const entry = subagentStateOf(st, agentId)
    const pct = water.effectivePct
    const prevPct = Number(entry.percent) || 0
    const prevPeak = Number(entry.peak) || 0
    const prevReminded = String(entry.reminded || '')
    let reminded = prevReminded
    if (prevPeak > 0 && pct < prevPeak - 10) {
      reminded = ''
    }
    entry.peak = Math.max(prevPeak, pct)
    entry.percent = pct
    entry.updated_at = new Date().toISOString()
    const toolName = String(payload.tool_name || '')
    if (tier === 'critical' && CONTEXT_MODE === 'handoff' && isExpansionTool(toolName)) {
      entry.reminded = 'critical'
      saveState(root, sid, st)
      process.stdout.write(
        JSON.stringify({
          hookSpecificOutput: {
            hookEventName: 'PreToolUse',
            permissionDecision: 'deny',
            permissionDecisionReason: subagentGuidance('critical', water),
          },
        }),
      )
      return
    }
    if (SUBAGENT_TIER_RANK[tier] <= SUBAGENT_TIER_RANK[reminded]) {
      if (reminded !== prevReminded || Math.abs(pct - prevPct) >= 5) saveState(root, sid, st)
      return
    }
    entry.reminded = tier
    saveState(root, sid, st)
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PreToolUse',
          additionalContext: subagentGuidance(tier, water),
        },
      }),
    )
    return
  }

  if (mode === 'subagent') {
    const agentId = String(payload.agent_id || '').trim()
    const agentType = String(payload.agent_type || '').trim()
    if (!sid || !agentId || !agentType || CONTEXT_MODE === 'off') return
    if (!payload.agent_transcript_path) return
    const water = subagentWater(payload, SUBAGENT_STOP_SCAN_BYTES)
    if (!water) return
    const tier = subagentTier(water)
    const shouldBlock =
      CONTEXT_MODE === 'handoff' &&
      (tier === 'handoff' || tier === 'critical') &&
      !payload.stop_hook_active
    if (shouldBlock) {
      process.stdout.write(JSON.stringify({ decision: 'block', reason: subagentStopReason(water) }))
    }
    return
  }

  if (mode === 'context') {
    if (!sid) return
    acquireStateLock(root, sid)
    const st = loadState(root, sid)
    if (!st) return
    if (CONTEXT_MODE === 'off' || payload.stop_hook_active) return
    const info = transcriptTailInfo(payload.transcript_path)
    if (!info || info.tokens === null) return
    const tokens = info.tokens
    const windowTokens = CONTEXT_WINDOW
    const pct = Math.min(100, Math.round((tokens / windowTokens) * 100))
    const prev =
      st.ctx && Number.isFinite(st.ctx.pct) ? st.ctx : { pct: 0, warned: false, compactBlocked: false }
    if (pct < prev.pct - 10) {
      prev.warned = false
      prev.compactBlocked = false
    }
    const ownHandoff = hasOwnHandoff(root, sid)
    let text = ''
    if (!ownHandoff) {
      if (CONTEXT_MODE === 'handoff' && pct >= CONTEXT_HANDOFF) {
        const bg = backgroundTaskNames(payload.background_tasks)
        const bgLine =
          bg.length > 0
            ? `1) 先收割后台子代理（${bg.join('、')}）：把已完成/在跑的产出落盘并记入交接；\n`
            : '1) 有后台子代理在跑的先收割产出落盘并记入交接；\n'
        text =
          `上下文约 ${pct}%（${tokens} / ${windowTokens} tokens），本轮不能空手结束：\n` +
          bgLine +
          `2) 跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff new\` 建交接骨架，按 ${handoffTemplate()} 的章节与指导补全正文（模板说明不进入正文）；\n` +
          `3) 跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff validate <交接文件>\`（通过后发布为当前待接手交接），再跑 \`${cliEnvPrefix()}node "${SCRIPT_PATH}" handoff prompt <交接文件>\` 把续做提示词原样放代码块给用户。\n` +
          '当前步收尾后立即做交接，交接写完再结束本轮。'
      } else if (pct >= CONTEXT_WARN && !prev.warned) {
        prev.warned = true
        text =
          `上下文水位：约 ${pct}%（${tokens} / ${windowTokens} tokens）。` +
          `到 ${CONTEXT_HANDOFF}% 未生成交接会要求先交接，先把关键结论落盘。`
      }
    }
    prev.pct = pct
    st.ctx = prev
    saveState(root, sid, st)
    if (text) emitCtx('Stop', text)
    return
  }
}

const MODE_EVENTS = {
  claim: 'UserPromptSubmit',
  context: 'Stop',
  subagent: 'SubagentStop',
  precompact: 'PreCompact',
  subguard: 'PreToolUse',
}

const argv = process.argv.slice(2)
if (argv[0] === 'handoff') {
  process.exit(handoffMain(argv.slice(1)))
} else {
  const mode = argv[0] || ''
  try {
    const payload = readPayload()
    const expected = MODE_EVENTS[mode]
    const inputEvent = String(payload.hook_event_name || '')
    if (!expected || !inputEvent || inputEvent === expected) runHook(mode, payload)
  } catch {
    /* 失败静默 */
  }
  process.exit(0)
}
