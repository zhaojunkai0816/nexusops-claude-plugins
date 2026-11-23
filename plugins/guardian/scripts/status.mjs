#!/usr/bin/env node
// status.mjs —— /guardian:status 看板数据源（用户手动调用，不挂在 hook 事件上）。
//
// 读 .claude/logs/hook/ 出汇总：最近失败签名 top、文件预算占用、hook 运行流水规模、异常留痕、开关状态。
// 只读不写；日志缺失如实输出「暂无记录」；任何异常打错误信息并 exit 1（工具脚本如实报错，非 hook）。
// 用法：node status.mjs（无参数；GUARDIAN_LOG_DIR 重定向与 hook 侧同链）。
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { readClaim, readLeases } from './ownership.mjs'

const root = process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
const dir = override || join(root, '.claude', 'logs', 'hook')
const MAX_FILES = Number.parseInt(String(process.env.GUARDIAN_MAX_FILES || ''), 10) || 20

function readFileJsonl(p) {
  const lines = []
  if (!existsSync(p)) return lines
  for (const line of readFileSync(p, 'utf8').split('\n')) {
    const s = line.trim()
    if (!s) continue
    try {
      lines.push(JSON.parse(s))
    } catch {
      /* 跳过损坏行 */
    }
  }
  return lines
}

function readJsonl(name) {
  return [...readFileJsonl(join(dir, `${name}.1`)), ...readFileJsonl(join(dir, name))]
}

/** 读 sessions/<sid>/<plugin>-<hook>.jsonl（含 .1 轮转），返回事件与文件/会话计数。 */
function readSessionEvents() {
  const sessionsDir = join(dir, 'sessions')
  if (!existsSync(sessionsDir)) return { lines: [], files: 0, sessions: 0 }
  const lines = []
  let files = 0
  let sessions = 0
  for (const sidDir of readdirSync(sessionsDir)) {
    const sd = join(sessionsDir, sidDir)
    let names
    try {
      names = readdirSync(sd)
    } catch {
      continue
    }
    sessions += 1
    for (const f of names) {
      if (!f.endsWith('.jsonl') && !f.endsWith('.jsonl.1')) continue
      files += 1
      lines.push(...readFileJsonl(join(sd, f)))
    }
  }
  lines.sort((a, b) => String(a.ts).localeCompare(String(b.ts)))
  return { lines, files, sessions }
}

function fmt(ts) {
  return String(ts || '')
    .replace('T', ' ')
    .slice(0, 19)
}

/** 统计交接正文 Executions 节的执行状态（读取失败/缺失返回 null）。 */
function countExecutions(text) {
  const lines = String(text || '').split(/\r?\n/)
  const start = lines.findIndex((l) => /^##\s+Executions\s*$/.test(l))
  if (start < 0) return null
  const c = { running: 0, done: 0, unknown: 0, total: 0 }
  for (let i = start + 1; i < lines.length; i++) {
    if (/^##\s+/.test(lines[i])) break
    const m = lines[i].trim().match(/^-\s+\S+\s*\|\s*.+?\s*\|\s*(running|done|unknown)\s*\|/)
    if (!m) continue
    c[m[1]] += 1
    c.total += 1
  }
  return c
}

try {
  if (!existsSync(dir)) {
    console.log(
      `guardian：暂无运行记录（${dir} 不存在）。\n日志采集：${String(process.env.GUARDIAN_LOG || 'on') === 'off' ? '已关闭' : '开启'}。`,
    )
    process.exit(0)
  }
  const sessionLog = readSessionEvents()
  const events = [...readJsonl('hooks.jsonl'), ...sessionLog.lines] // hooks.jsonl 为旧版单文件兼容读取
  const errors = readJsonl('errors.jsonl')
  const out = []
  out.push(`guardian 状态 —— ${dir}`)
  out.push(
    `日志采集：${String(process.env.GUARDIAN_LOG || 'on') === 'off' ? '已关闭' : '开启'}  运行记录 ${events.length} 行（${sessionLog.sessions} 会话 × ${sessionLog.files} 文件）  异常记录 ${errors.length} 行`,
  )

  // 失败签名 top（按最近连败计数）
  const sigs = events
    .filter((e) => e.hook === 'loop-sentinel' && e.action === 'warn' && e.sig)
    .slice(-10)
  if (sigs.length > 0) {
    out.push('\n最近反复失败提醒（新→旧）：')
    for (const e of sigs.reverse()) out.push(`  [${fmt(e.ts)}] 连续失败 ${e.count} 次  ${e.sig}`)
  } else {
    out.push('\n反复失败：暂无提醒记录')
  }

  // 文件预算（取最近一条 budget 事件 + 活跃会话状态）
  const budgets = events.filter((e) => e.hook === 'file-budget')
  const lastBudget = budgets[budgets.length - 1]
  if (lastBudget) {
    const actionLabel =
      { warn: '提醒', deny: '拦截', block: '拦截' }[lastBudget.action] ?? lastBudget.action
    out.push(
      `\n本次会话改动：最近 ${lastBudget.count}/${MAX_FILES} 个项目内文件（最后动作 ${actionLabel}，${fmt(lastBudget.ts)}）`,
    )
  } else {
    out.push(`\n本次会话改动：本目录暂无记录（上限 ${MAX_FILES} 个文件）`)
  }

  // 活跃会话状态
  const stateDir = override ? join(override, 'state') : join(dir, 'state')
  if (existsSync(stateDir)) {
    const states = readdirSync(stateDir)
      .filter((f) => f.startsWith('guardian-') && f.endsWith('.json'))
      .map((f) => {
        const p = join(stateDir, f)
        let files = 0
        let sigs2 = 0
        try {
          const st = JSON.parse(readFileSync(p, 'utf8'))
          files = (st.files || []).length
          sigs2 = Object.keys(st.sigs || {}).length
        } catch {
          /* 跳过损坏状态 */
        }
        return { f, files, sigs2, mtime: statSync(p).mtimeMs }
      })
      .sort((a, b) => b.mtime - a.mtime)
    if (states.length > 0) {
      out.push(`\n活跃会话 ${states.length} 个（最近 3 个）：`)
      for (const s of states.slice(0, 3))
        out.push(`  ${s.f}  反复失败签名 ${s.sigs2} 组 / 已改文件 ${s.files}`)
    }
  }

  // 会话交接（handoff）：现存交接文件 + 触发链聚合（水位拦截 / 接手指路 / 压缩兜底 / 拉起后继）
  const handoffDir = join(root, '.claude', 'handoff')
  const handoffFiles = []
  try {
    for (const f of readdirSync(handoffDir)) {
      if (!/^handoff[\w.-]*\.md$/i.test(f)) continue
      try {
        const text = readFileSync(join(handoffDir, f), 'utf8')
        const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/)
        const pick = (k) =>
          m ? (m[1].match(new RegExp(`^${k}:\\s*(\\S+)\\s*$`, 'm')) || [])[1] || '?' : '?'
        handoffFiles.push({
          f,
          status: pick('status'),
          gen: pick('generation'),
          from: pick('from'),
          claim: readClaim(handoffDir, f),
          exec: countExecutions(text),
        })
      } catch {
        /* 跳过损坏文件 */
      }
    }
  } catch {
    /* 目录不存在 = 无交接 */
  }
  const actives = handoffFiles.filter((h) => h.status === 'active')
  const hardBlocks = events.filter((e) => e.action === 'handoff').length
  const resumes = events.filter((e) => e.action === 'handoff-resume').length
  const claimedElsewhere = events.filter((e) => e.action === 'handoff-claimed-elsewhere').length
  const takeovers = events.filter((e) => e.action === 'handoff-claim-takeover').length
  const compactBlocks = events.filter(
    (e) => e.hook === 'handoff-guard' && e.action === 'block',
  ).length
  let spawns = 0
  const handoffLogRoot = join(root, '.claude', 'logs', 'handoff')
  try {
    for (const d of readdirSync(handoffLogRoot)) {
      spawns += readFileJsonl(join(handoffLogRoot, d, 'events.jsonl')).filter(
        (e) => e.event === 'spawn',
      ).length
    }
  } catch {
    /* 无审计目录 */
  }
  out.push(
    `\n会话交接：${actives.length} 份待续接 / 共 ${handoffFiles.length} 份（${handoffDir}）；` +
      `水位拦截 ${hardBlocks} 次 · 接手指路 ${resumes} 次 · 已被他会话认领 ${claimedElsewhere} 次 · 过期接管 ${takeovers} 次 · ` +
      `压缩兜底 ${compactBlocks} 次 · 已拉起后继 ${spawns} 次`,
  )
  for (const h of actives) {
    const claimText = h.claim ? ` · 已由会话 ${h.claim.by} 认领` : ' · 未认领'
    const execText =
      h.exec && h.exec.total > 0
        ? ` · 执行记录 ${h.exec.total} 条（running ${h.exec.running} / done ${h.exec.done} / unknown ${h.exec.unknown}）`
        : ''
    out.push(
      `  待续接：${h.f}（第 ${h.gen} 代）${claimText}${execText}——新会话开工时自动指路，也可手动调 handoff.sh spawn`,
    )
  }

  // 交接血缘：原会话 → 交接文件 → 接手会话（spawn 的标出拉起方）
  const chain = handoffFiles
    .filter((h) => h.claim)
    .sort((a, b) => (Number(a.gen) || 0) - (Number(b.gen) || 0))
  if (chain.length > 0) {
    out.push('\n交接链（原会话 → 交接文件 → 接手会话）：')
    for (const h of chain) {
      const via =
        h.claim.source === 'spawn' && h.claim.parent
          ? `（由 ${h.claim.parent} 拉起）`
          : `（${h.claim.source || 'session'}）`
      out.push(`  第 ${h.gen} 代：${h.from || '?'} → ${h.f} → ${h.claim.by}${via}`)
    }
  }

  // 交付/规格工作空间租约（他人持有时新会话写入会收到提醒或拒绝）
  const leases = readLeases(join(dir, 'state'))
  const leaseKeys = Object.keys(leases).sort()
  if (leaseKeys.length > 0) {
    out.push(`\n工作空间租约 ${leaseKeys.length} 个：`)
    for (const key of leaseKeys.slice(0, 10)) {
      const l = leases[key] || {}
      out.push(
        `  ${key} ← 会话 ${l.by || '?'}（最近写入 ${fmt(l.renewed || l.since)}，第 ${l.fence ?? 1} 代）`,
      )
    }
  }

  // 异常留痕明细（最近 5 条）
  if (errors.length > 0) {
    out.push('\n异常记录（被静默吞掉的引擎异常，最近 5 条）：')
    for (const e of errors.slice(-5)) out.push(`  [${fmt(e.ts)}] ${e.where}: ${e.error}`)
    out.push('  ↑ 有记录请排查对应 hook；测试套件会把新增异常记录视为失败')
  }

  console.log(out.join('\n'))
  process.exit(0)
} catch (err) {
  console.error(`guardian status 失败：${err?.message || err}`)
  process.exit(1)
}
