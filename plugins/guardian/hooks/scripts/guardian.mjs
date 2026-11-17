#!/usr/bin/env node
// guardian.mjs —— guardian 过程守卫引擎（Claude Code / ZCode 共用）。
//
// 两个哨兵 + 会话状态管理，判定只做确定性计数，语义判断归模型（W 提醒给信号不替模型决策）：
//   budget  (PreToolUse Edit|Write)   文件预算：项目根内 distinct 文件超 GUARDIAN_MAX_FILES → deny
//                                     （确定性计数 B 档；GUARDIAN_BUDGET_MODE=remind 降提醒档）
//   postok  (PostToolUse Bash 成功)   同命令签名成功 → 清该签名失败计数（修好了就清零）
//   failure (PostToolUseFailure Bash) 失败签名归一化 → 连败计数 ≥ GUARDIAN_LOOP_THRESHOLD → W 提醒
//                                     （签名归一化是启发式 → 只提醒不拦，known-bad-patterns 反模式九）
//   prompt  (UserPromptSubmit)        人介入 → 失败计数全清 + 预算文件表清空（= 对范围的重新授权）
//   session (SessionStart)            source=compact 注入状态摘要（压缩前计数/预算保留）；顺手清理过期产物
//
// 状态与日志落 <项目根>/.claude/logs/hook/（gitignore；GUARDIAN_LOG_DIR 可重定向；GUARDIAN_LOG=off 全关）。
// 红线：引擎自身任何异常静默 exit 0（失败静默）；命中规则的提醒/拦截是 hook 在正常工作。
// 用法：node guardian.mjs budget|postok|failure|prompt|session（由 hooks 启动器调用）。
import { existsSync, readFileSync, readdirSync, rmSync, statSync, unlinkSync } from 'node:fs'
import { basename, join, resolve, sep } from 'node:path'
import { tmpdir } from 'node:os'
import {
  logError,
  logEvent,
  mask,
  readJsonAtomic,
  rootDirOf,
  writeJsonAtomic,
} from '../lib/hook-log.mjs'

const STATE_TTL_MS = 24 * 60 * 60 * 1000
const PRUNE_STATE_MS = 24 * 60 * 60 * 1000
const PRUNE_LOG_MS = 14 * 24 * 60 * 60 * 1000
const SIG_RING = 8 // 失败签名环形容量（超容淘汰最旧签名）

/** 读 stdin 全文 JSON（解析失败按空对象，静默放行）。 */
function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

const payload = readPayload()
const sid = String(payload.session_id || payload.sessionId || '').replace(/[^A-Za-z0-9-]/g, '')
const root = rootDirOf(payload)

/** project.local.yaml 机器私有配置（启动器已通过 nexusops-rules env 注入；此处只读默认值兜底）。 */
function intEnv(name, fallback) {
  const n = Number.parseInt(String(process.env[name] || ''), 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}
const LOOP_THRESHOLD = intEnv('GUARDIAN_LOOP_THRESHOLD', 3)
const MAX_FILES = intEnv('GUARDIAN_MAX_FILES', 20)
const BUDGET_MODE =
  String(process.env.GUARDIAN_BUDGET_MODE || 'deny')
    .trim()
    .toLowerCase() === 'remind'
    ? 'remind'
    : 'deny'

/** 会话状态文件路径；无 sid 返回 null（无键不守卫，静默放行）。 */
function stateFile() {
  if (!sid) return null
  const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
  const dir = override ? join(override, 'state') : join(root, '.claude', 'logs', 'hook', 'state')
  return join(dir, `guardian-${sid}.json`)
}

function loadState() {
  const file = stateFile()
  if (!file) return null
  const st = readJsonAtomic(file) || {}
  if (!st.updatedAt || Date.now() - Date.parse(st.updatedAt) > STATE_TTL_MS) {
    return { file, sigs: {}, files: [] } // 超 TTL 视为新会话（隔天续跑不继承旧计数）
  }
  return { file, sigs: st.sigs || {}, files: st.files || [] }
}

function saveState(st) {
  if (!st?.file) return
  writeJsonAtomic(st.file, { updatedAt: new Date().toISOString(), sigs: st.sigs, files: st.files })
}

// ── 失败签名条目：cmd + err 双掩码键（cmd 相同的换皮重试折叠为同一条；err 变化视为新指纹）──────
function failureEntry(st, cmdSig, errSig) {
  const key = `${cmdSig}|${errSig}`
  const now = new Date().toISOString()
  let entry = st.sigs[key]
  if (!entry) {
    entry = { cmd: cmdSig, err: errSig, count: 0, warned: 0, lastTs: now }
    st.sigs[key] = entry
  }
  entry.count += 1
  entry.lastTs = now
  // 环形淘汰：超过 SIG_RING 条时删最旧
  const keys = Object.keys(st.sigs)
  if (keys.length > SIG_RING) {
    keys.sort((a, b) => String(st.sigs[a].lastTs).localeCompare(String(st.sigs[b].lastTs)))
    for (const k of keys.slice(0, keys.length - SIG_RING)) delete st.sigs[k]
  }
  return entry
}

/** 输出 additionalContext（PostToolUseFailure / SessionStart(compact) 两边协议同形，exit 0 交付）。 */
function ctx(event, text) {
  process.stdout.write(
    JSON.stringify({ hookSpecificOutput: { hookEventName: event, additionalContext: text } }),
  )
  process.exit(0)
}

// ── mode 分发 ────────────────────────────────────────────────────────────────
const mode = process.argv[2] || ''

try {
  if (mode === 'failure') {
    if (!sid || payload.is_interrupt) process.exit(0) // 用户中断不算失败
    const errText = String(payload.error || '')
    if (!errText.trim()) process.exit(0)
    const st = loadState()
    if (!st) process.exit(0)
    const cmdSig = mask(payload.tool_input?.command || '', 300)
    const errSig = mask(errText, 300)
    const entry = failureEntry(st, cmdSig, errSig)
    // 提醒节流：阈值命中一次、2× 阈值再提一次，单签名最多 2 次（先落盘再输出，ctx 内部会 exit）
    const shouldWarn =
      (entry.count === LOOP_THRESHOLD || entry.count === LOOP_THRESHOLD * 2) && entry.warned < 2
    if (shouldWarn) entry.warned += 1
    logEvent(root, {
      plugin: 'guardian',
      hook: 'loop-sentinel',
      event: 'PostToolUseFailure',
      sig: mask(`${cmdSig} → ${errSig}`, 120),
      count: entry.count,
      action: shouldWarn ? 'warn' : 'count',
    })
    saveState(st)
    if (shouldWarn) {
      const sigShow = mask(`${cmdSig} → ${errSig}`, 160)
      ctx(
        'PostToolUseFailure',
        `guardian 失败循环提醒（W，非阻塞）：同一失败已连续 ${entry.count} 次。\n` +
          `签名：${sigShow}\n` +
          `建议停止同向重试：先用一两句写下「已验证什么 / 已排除什么」，再给出与上次不同的下一步具体动作；` +
          `若判断继续无收益，把发现汇总交回用户。光停不交接等于把问题原样丢给下一个人。`,
      )
    }
    process.exit(0)
  }

  if (mode === 'postok') {
    if (!sid) process.exit(0)
    const st = loadState()
    if (!st) process.exit(0)
    const cmdSig = mask(payload.tool_input?.command || '', 300)
    if (!cmdSig) process.exit(0)
    let cleared = 0
    for (const [key, entry] of Object.entries(st.sigs)) {
      if (entry.cmd === cmdSig) {
        delete st.sigs[key]
        cleared += 1
      }
    }
    if (cleared > 0) {
      logEvent(root, {
        plugin: 'guardian',
        hook: 'loop-sentinel',
        event: 'PostToolUse',
        cleared,
        action: 'clear',
      })
      saveState(st)
    }
    process.exit(0)
  }

  if (mode === 'budget') {
    if (!sid) process.exit(0)
    const file = String(
      payload.tool_input?.file_path || payload.tool_input?.path || payload.tool_input?.file || '',
    )
    if (!file) process.exit(0)
    // scratch 豁免：临时文件是工作材料，不是改动范围（stop-line 线上 Bug 2 的修复语义）
    const SCRATCH_PREFIXES = [
      '/tmp/',
      '/private/tmp/',
      '/var/tmp/',
      '/var/folders/',
      '/private/var/folders/',
      `${(process.env.TMPDIR || tmpdir()).replace(/\/+$/, '')}/`,
      join(root, '.claude', 'logs') + sep,
    ]
    const abs = resolve(file)
    const rootAbs = resolve(root)
    const norm = (p) => p.replaceAll('\\', '/')
    const scratch = SCRATCH_PREFIXES.some(
      (p) => norm(abs).startsWith(norm(p)) || norm(file).startsWith(norm(p)),
    )
    const underRoot = norm(abs).startsWith(norm(rootAbs) + sep) // 根外文件不计数（多仓工作不受扰）
    const handoff = /^handoff[\w.-]*\.md$/i.test(basename(abs))
    if (scratch || handoff || !underRoot) process.exit(0)
    const st = loadState()
    if (!st) process.exit(0)
    const rel = norm(abs).slice(norm(rootAbs).length + 1)
    if (!st.files.includes(rel)) st.files.push(rel)
    const count = st.files.length
    if (count <= MAX_FILES) {
      logEvent(root, {
        plugin: 'guardian',
        hook: 'file-budget',
        event: 'PreToolUse',
        file: mask(rel, 120),
        count,
        action: 'count',
      })
      saveState(st)
      process.exit(0)
    }
    const list = st.files
      .slice(-15)
      .map((f) => `- ${f}`)
      .join('\n')
    const head = `guardian 文件预算（${count}/${MAX_FILES}）：本次改动将超出单会话项目内文件范围。\n最近改动：\n${list}\n`
    const ways =
      `出路（任选其一）：① 回一条用户消息即视为对范围的重新授权，预算自动清零；` +
      `② project.local.yaml 调大 GUARDIAN_MAX_FILES；③ GUARDIAN_BUDGET_MODE=remind 降为提醒档。\n` +
      `若确属同一任务的连续交付，先分批提交已改文件再继续。`
    if (BUDGET_MODE === 'remind') {
      logEvent(root, {
        plugin: 'guardian',
        hook: 'file-budget',
        event: 'PreToolUse',
        file: mask(rel, 120),
        count,
        action: 'remind',
      })
      saveState(st)
      ctx('PreToolUse', `${head}${ways}`)
    }
    logEvent(root, {
      plugin: 'guardian',
      hook: 'file-budget',
      event: 'PreToolUse',
      file: mask(rel, 120),
      count,
      action: 'deny',
    })
    saveState(st)
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PreToolUse',
          permissionDecision: 'deny',
          permissionDecisionReason: `${head}${ways}`,
        },
      }),
    )
    process.exit(0)
  }

  if (mode === 'prompt') {
    const st = loadState()
    if (!st) process.exit(0)
    const dirty = Object.keys(st.sigs).length > 0 || st.files.length > 0
    if (dirty) {
      logEvent(root, {
        plugin: 'guardian',
        hook: 'guardian',
        event: 'UserPromptSubmit',
        sigs: Object.keys(st.sigs).length,
        files: st.files.length,
        action: 'reset',
      })
      st.sigs = {}
      st.files = []
      saveState(st)
    }
    process.exit(0)
  }

  if (mode === 'session') {
    // 清理：超 TTL 的会话状态、超保留期的轮转日志（幂等，竞态由 try/catch 兜底）
    const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
    const dir = override || join(root, '.claude', 'logs', 'hook')
    try {
      const stateDir = override ? join(override, 'state') : join(dir, 'state')
      if (existsSync(stateDir)) {
        for (const f of readdirSync(stateDir)) {
          const p = join(stateDir, f)
          if (Date.now() - statSync(p).mtimeMs > PRUNE_STATE_MS) rmSync(p, { force: true })
        }
      }
      for (const name of ['hooks.jsonl.1', 'errors.jsonl.1']) {
        const p = join(dir, name)
        if (existsSync(p) && Date.now() - statSync(p).mtimeMs > PRUNE_LOG_MS) unlinkSync(p)
      }
    } catch {
      /* 清理失败静默 */
    }
    // 压缩重注入：上下文压缩后把守卫状态重新交给模型（hook 是压缩丢不掉的确定性记忆）
    if (String(payload.source || '') === 'compact') {
      const st = loadState()
      if (!st) process.exit(0)
      const worst = Object.values(st.sigs).sort((a, b) => b.count - a.count)[0]
      if (st.files.length > 0 || worst) {
        const parts = []
        if (worst)
          parts.push(`失败连败最高 ${worst.count} 次（${mask(`${worst.cmd} → ${worst.err}`, 80)}）`)
        if (st.files.length > 0) parts.push(`文件预算 ${st.files.length}/${MAX_FILES}`)
        ctx('SessionStart', `guardian 状态保留（上下文压缩前）：${parts.join('；')}。`)
      }
    }
    process.exit(0)
  }

  process.exit(0) // 未知 mode 静默放行
} catch (err) {
  logError(root, `guardian.mjs ${mode}`, err)
  process.exit(0) // 引擎异常一律静默放行（失败静默红线）
}
