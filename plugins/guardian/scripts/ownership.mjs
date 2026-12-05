// ownership.mjs —— 交接认领与交付工作空间租约的共享状态（guardian；Node 零依赖）。
//
// 认领（claim）：`.claude/handoff/.claims/<交接文件名>.json`，记录谁接手了某份交接。
//   SessionStart 注入时认领；spawn 用新会话 id 预认领；TTL 到期可被新会话接管。
// 租约（lease）：`<日志根>/state/leases.json`，记录谁正在写某个交付/规格工作空间。
//   续租不换主人；过期接管时 fence 单调 +1，供旧会话的迟到写入识别执行权已转交。
//
// 两个 store 都是本地文件状态（ADR D2 边界：单机、无队列、无常驻进程）。
import {
  closeSync,
  existsSync,
  mkdirSync,
  openSync,
  readdirSync,
  readFileSync,
  unlinkSync,
  writeFileSync,
} from 'node:fs'
import { join } from 'node:path'
import { acquireLock, releaseLock, writeJsonAtomic } from '../hooks/lib/hook-log.mjs'

const DEFAULT_CLAIM_TTL_MS = 24 * 60 * 60 * 1000
const DEFAULT_LEASE_TTL_MS = 30 * 60 * 1000

/**
 * 认领目录（与交接文件同根，整目录已 gitignore）。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @returns {string} 认领目录绝对路径。
 */
export function claimsDir(handoffDir) {
  return join(handoffDir, '.claims')
}

/**
 * 某份交接的认领文件路径。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @param {string} name - 交接文件名。
 * @returns {string} 认领文件绝对路径。
 */
export function claimPath(handoffDir, name) {
  return join(claimsDir(handoffDir), `${name}.json`)
}

/**
 * 读认领记录；缺失或损坏返回 null。旧短字段自动映射为全称。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @param {string} name - 交接文件名。
 * @returns {{handoff_file: string, claimed_by_session_id: string, claimed_at: string, handoff_generation?: string|number, claim_source?: string, parent_session_id?: string, claim_file: string}|null} 认领记录。
 */
export function readClaim(handoffDir, name) {
  try {
    const file = claimPath(handoffDir, name)
    const c = JSON.parse(readFileSync(file, 'utf8'))
    const claimedBy = c?.claimed_by_session_id || c?.by
    if (!c || typeof c !== 'object' || !claimedBy) return null
    return {
      handoff_file: c.handoff_file || c.handoff || name,
      claimed_by_session_id: claimedBy,
      claimed_at: c.claimed_at || c.at || '',
      handoff_generation: c.handoff_generation ?? c.generation ?? '',
      claim_source: c.claim_source || c.source || 'session',
      parent_session_id: c.parent_session_id || c.parent || '',
      claim_file: file,
    }
  } catch {
    return null
  }
}

/**
 * 认领一份交接：无主则独占创建，自己持有则续租，过期则接管。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @param {string} name - 交接文件名。
 * @param {{by: string, generation?: string|number, source?: string, parent?: string, ttlMs?: number, now?: number}} opts - 认领会话、拉起方与 TTL。
 * @returns {{result: 'mine'|'other'|'takeover', claim: {handoff_file: string, claimed_by_session_id: string, claimed_at: string, handoff_generation?: string|number, claim_source?: string, parent_session_id?: string, claim_file: string}}} 认领结果。
 */
export function claimHandoff(handoffDir, name, opts) {
  const {
    by,
    generation = '',
    source = 'session',
    parent = '',
    ttlMs = DEFAULT_CLAIM_TTL_MS,
  } = opts || {}
  if (!by) throw new Error('claimHandoff 需要 by（会话 id）')
  const now = Number.isFinite(opts?.now) ? opts.now : Date.now()
  const dir = claimsDir(handoffDir)
  const file = claimPath(handoffDir, name)
  const record = {
    handoff_file: name,
    claimed_by_session_id: by,
    claimed_at: new Date(now).toISOString(),
    handoff_generation: generation,
    claim_source: source,
    parent_session_id: parent,
  }
  try {
    mkdirSync(dir, { recursive: true })
    const fd = openSync(file, 'wx')
    try {
      writeFileSync(fd, JSON.stringify(record))
    } finally {
      closeSync(fd)
    }
    return { result: 'mine', claim: { ...record, claim_file: file } }
  } catch (err) {
    if (err?.code !== 'EEXIST') throw err
  }
  const existing = readClaim(handoffDir, name)
  if (!existing) {
    // 认领文件损坏：按无主处理并覆盖（比卡住交接更安全）
    writeJsonAtomic(file, record)
    return { result: 'takeover', claim: { ...record, claim_file: file } }
  }
  if (existing.claimed_by_session_id === by) {
    const renewed = {
      ...record,
      handoff_generation: generation || existing.handoff_generation || '',
      claim_source: existing.claim_source || source,
      parent_session_id: parent || existing.parent_session_id || '',
    }
    writeJsonAtomic(file, renewed)
    return { result: 'mine', claim: { ...renewed, claim_file: file } }
  }
  const age = now - Date.parse(String(existing.claimed_at || ''))
  if (!Number.isFinite(age) || age > ttlMs) {
    writeJsonAtomic(file, record)
    return { result: 'takeover', claim: { ...record, claim_file: file } }
  }
  return { result: 'other', claim: existing }
}

/**
 * 释放一份交接的认领（手动接管入口）。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @param {string} name - 交接文件名。
 * @returns {boolean} 确有认领被删除时 true。
 */
export function releaseClaim(handoffDir, name) {
  try {
    unlinkSync(claimPath(handoffDir, name))
    return true
  } catch {
    return false
  }
}

/**
 * 清理失效认领：交接文件已不存在或不再 active 时删除其认领。
 * @param {string} handoffDir - `.claude/handoff` 目录。
 * @param {Set<string>} activeNames - 当前仍 active 的交接文件名集合。
 * @returns {number} 清理条数。
 */
export function pruneClaims(handoffDir, activeNames) {
  let removed = 0
  try {
    for (const f of readdirSync(claimsDir(handoffDir))) {
      if (!f.endsWith('.json')) continue
      const name = f.slice(0, -'.json'.length)
      if (activeNames.has(name)) continue
      try {
        unlinkSync(join(claimsDir(handoffDir), f))
        removed += 1
      } catch {
        /* 已被并发清理 */
      }
    }
  } catch {
    /* 认领目录不存在 = 无认领 */
  }
  return removed
}

/**
 * 由项目内相对路径推导工作空间租约键；不在交付/规格工作空间内返回 null。
 * @param {string} rel - 项目内相对路径（正斜杠）。
 * @returns {string|null} `delivery:<id>` / `spec:<id>` 或 null。
 */
export function workspaceKey(rel) {
  const p = String(rel || '').replaceAll('\\', '/')
  let m = /^\.claude\/delivery\/([^/]+)\//.exec(p)
  if (m) return `delivery:${m[1]}`
  m = /^\.claude\/specs\/([^/]+)\//.exec(p)
  if (m) return `spec:${m[1]}`
  return null
}

/** 租约存储文件路径（日志根顶层，命名按状态文件规范）。 */
function leasesFile(stateDir) {
  return join(stateDir, 'guardian-lease-state.json')
}

/**
 * 读全部租约。
 * @param {string} stateDir - 日志根目录。
 * @returns {Record<string, {by: string, since: string, renewed: string, fence: number}>} 租约表。
 */
export function readLeases(stateDir) {
  try {
    const data = JSON.parse(readFileSync(leasesFile(stateDir), 'utf8'))
    return data && typeof data === 'object' && !Array.isArray(data) ? data : {}
  } catch {
    return {}
  }
}

function writeLeases(stateDir, leases) {
  try {
    mkdirSync(stateDir, { recursive: true })
    writeJsonAtomic(leasesFile(stateDir), leases)
  } catch {
    /* 租约写失败按无租约继续（fail-open；下一次写入重试） */
  }
}

function leaseExpired(lease, ttlMs, now) {
  const renewed = Date.parse(String(lease?.renewed || lease?.since || ''))
  return !Number.isFinite(renewed) || now - renewed > ttlMs
}

function withLeaseLock(stateDir, fn) {
  const lockPath = `${leasesFile(stateDir)}.lock`
  const fd = acquireLock(lockPath, 200)
  try {
    return fn()
  } finally {
    if (fd !== null) releaseLock(fd, lockPath)
  }
}

/**
 * 获取或续租工作空间租约；过期接管时 fence +1。
 * @param {string} stateDir - 日志根目录。
 * @param {string} key - `delivery:<id>` / `spec:<id>`。
 * @param {{by: string, ttlMs?: number, now?: number}} opts - 持有会话与 TTL。
 * @returns {{result: 'acquired'|'renewed'|'takeover'|'conflict', lease: {by: string, since: string, renewed: string, fence: number}}} 租约结果。
 */
export function acquireLease(stateDir, key, opts) {
  const { by, ttlMs = DEFAULT_LEASE_TTL_MS } = opts || {}
  if (!by || !key) throw new Error('acquireLease 需要 by 与 key')
  const now = Number.isFinite(opts?.now) ? opts.now : Date.now()
  const iso = new Date(now).toISOString()
  return withLeaseLock(stateDir, () => {
    const leases = readLeases(stateDir)
    const cur = leases[key]
    if (!cur || leaseExpired(cur, ttlMs, now)) {
      const lease = {
        by,
        since: iso,
        renewed: iso,
        fence: Number.isFinite(cur?.fence) ? cur.fence + 1 : 1,
      }
      leases[key] = lease
      writeLeases(stateDir, leases)
      return { result: cur ? 'takeover' : 'acquired', lease }
    }
    if (cur.by === by) {
      const lease = { ...cur, renewed: iso }
      leases[key] = lease
      writeLeases(stateDir, leases)
      return { result: 'renewed', lease }
    }
    return { result: 'conflict', lease: cur }
  })
}

/**
 * 释放工作空间租约（手动出口）。
 * @param {string} stateDir - 日志根的 state 目录。
 * @param {string} key - `delivery:<id>` / `spec:<id>`。
 * @returns {boolean} 确有租约被删除时 true。
 */
export function releaseLease(stateDir, key) {
  return withLeaseLock(stateDir, () => {
    const leases = readLeases(stateDir)
    if (!existsSync(leasesFile(stateDir)) || !(key in leases)) return false
    delete leases[key]
    writeLeases(stateDir, leases)
    return true
  })
}
