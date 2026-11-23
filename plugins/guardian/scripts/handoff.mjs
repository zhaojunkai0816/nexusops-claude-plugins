#!/usr/bin/env node
// handoff.mjs —— 自交接校验与拉起（guardian；Node 零依赖，CLI 由 handoff.sh 启动）。
//
// 子命令：
//   validate <file>           frontmatter 必填 / commit 可解析 / 脏工作树已声明 / 代数递增 / 关键节齐全
//   spawn <file> [--force]    校验通过后认领并后台拉起 claude -p 续做；审计落 .claude/logs/handoff/<delivery>/
//   release <file>            释放交接认领（手动接管入口）
//   status [dir]              列交接代际、状态、认领（含拉起方）与执行台账计数
//   lineage [dir]             按代际输出「原会话 → 交接文件 → 接手会话」血缘链
//
// 配置（nexusops.env，启动器已注入）：HANDOFF_AUTOSPAWN / HANDOFF_MAX_GENERATIONS /
// HANDOFF_MAX_BUDGET_USD / HANDOFF_PERMISSION_MODE / HANDOFF_CLAUDE_BIN / HANDOFF_CLAIM_TTL。
// 默认自动拉起开启、单代预算 5 美元；项目用 HANDOFF_AUTOSPAWN=0 或 HANDOFF_MAX_BUDGET_USD=off 覆盖。
// 退出码：0 成功；2 校验不过或被止损拦截；1 意外异常。
import { spawn, spawnSync } from 'node:child_process'
import {
  appendFileSync,
  closeSync,
  existsSync,
  mkdirSync,
  openSync,
  readFileSync,
  readdirSync,
} from 'node:fs'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { randomUUID } from 'node:crypto'
import { claimHandoff, readClaim, releaseClaim } from './ownership.mjs'

const REQUIRED_FIELDS = [
  'id',
  'from',
  'to',
  'type',
  'generation',
  'commit',
  'created',
  'status',
  'delivery',
  'unit',
]
const TYPES = new Set(['continue', 'parallel'])
const STATUSES = new Set(['active', 'blocked', 'done'])
const BODY_MARKERS = ['What is ruled out', 'Agents', 'Executions', 'Next move', 'Do not']
const HANDOFF_NAME = /^handoff[\w.-]*\.md$/i // 宽匹配：扫描/豁免兼容存量散落文件
const STAMPED_NAME = /^handoff-\d{12}-.+\.md$/ // 新建强制：yymmddhhmmss 时间戳前缀，字典序即时间序

function envStr(name, fallback = '') {
  return String(process.env[name] ?? '').trim() || fallback
}

function projectRoot() {
  return process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
}

function git(args, cwd) {
  const r = spawnSync('git', args, { cwd, encoding: 'utf8' })
  return { ok: r.status === 0, out: (r.stdout || '').trim(), err: (r.stderr || '').trim() }
}

/** 解析 `---` 包裹的 frontmatter（只支持标量 key: value，交接文件约定如此）。 */
function parseFrontmatter(file) {
  const text = readFileSync(file, 'utf8')
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (!m) return null
  const meta = {}
  for (const line of m[1].split(/\r?\n/)) {
    const mm = line.match(/^([A-Za-z_][\w-]*)\s*:\s*(.*)$/)
    if (!mm) continue
    let v = mm[2].trim()
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'")))
      v = v.slice(1, -1)
    meta[mm[1]] = v
  }
  return { meta, body: text.slice(m[0].length) }
}

/**
 * 校验 Executions 节：每条执行记录五字段、枚举合法；空节须写 `- none`。
 * @param {string} body - 交接正文。
 * @param {string[]} errors - 错误收集数组（就地追加）。
 * @returns {{running: number, done: number, unknown: number, total: number}} 执行状态计数。
 */
function checkExecutions(body, errors) {
  const counts = { running: 0, done: 0, unknown: 0, total: 0 }
  const lines = String(body || '').split(/\r?\n/)
  const start = lines.findIndex((l) => /^##\s+Executions\s*$/.test(l))
  if (start < 0) return counts // 节缺失由 BODY_MARKERS 统一报错
  const entries = []
  let sawNone = false
  for (let i = start + 1; i < lines.length; i++) {
    if (/^##\s+/.test(lines[i])) break
    const line = lines[i].trim()
    if (!line) continue
    if (/^-\s+none$/i.test(line)) {
      sawNone = true
      continue
    }
    entries.push(line)
  }
  if (sawNone && entries.length > 0) {
    errors.push('Executions 不能同时写 - none 与执行记录：二选一')
    return counts
  }
  if (entries.length === 0) {
    if (!sawNone) errors.push('Executions 节为空：没有执行记录时写 - none')
    return counts
  }
  for (const line of entries) {
    const m = line.match(
      /^-\s+(\S+)\s*\|\s*(.+?)\s*\|\s*(running|done|unknown)\s*\|\s*(\S+)\s*\|\s*(consumed|pending)$/,
    )
    if (!m) {
      errors.push(
        `Executions 行格式不对：${line}（应为 - <id> | <命令或子代理> | running|done|unknown | <产物路径或 none> | consumed|pending）`,
      )
      continue
    }
    counts[m[3]] += 1
    counts.total += 1
  }
  return counts
}

/** 扫描目录内全部交接文件（排除自身），按 frontmatter generation 排序。 */
function scanHandoffs(workspace, self) {
  let names
  try {
    names = readdirSync(workspace)
  } catch {
    return []
  }
  const selfAbs = self ? resolve(self) : ''
  const items = []
  for (const name of names) {
    if (!HANDOFF_NAME.test(name)) continue
    const file = join(workspace, name)
    if (resolve(file) === selfAbs) continue
    try {
      const parsed = parseFrontmatter(file)
      const generation = Number.parseInt(String(parsed?.meta?.generation ?? ''), 10)
      items.push({
        file,
        generation: Number.isFinite(generation) ? generation : 0,
        meta: parsed?.meta || {},
        body: parsed?.body || '',
      })
    } catch {
      /* 损坏文件不阻塞扫描 */
    }
  }
  return items.sort((a, b) => a.generation - b.generation)
}

function auditDir(root, delivery) {
  const safe = /^[A-Za-z0-9._-]+$/.test(String(delivery || '')) ? delivery : 'adhoc'
  return join(root, '.claude', 'logs', 'handoff', safe)
}

function audit(root, delivery, entry) {
  try {
    const dir = auditDir(root, delivery)
    mkdirSync(dir, { recursive: true })
    appendFileSync(
      join(dir, 'events.jsonl'),
      `${JSON.stringify({ ts: new Date().toISOString(), ...entry })}\n`,
    )
  } catch {
    /* 审计失败不影响交接（工具脚本仍从 stdout/stderr 报结论） */
  }
}

function validate(file) {
  const errors = []
  const abs = resolve(file)
  if (!existsSync(abs)) return { ok: false, errors: [`文件不存在：${abs}`], abs }
  if (!STAMPED_NAME.test(basename(abs)))
    errors.push('文件名须为 handoff-<yymmddhhmmss>-<slug>.md（时间戳前缀保证目录字典序即时间序）')
  const parsed = parseFrontmatter(abs)
  if (!parsed) return { ok: false, errors: [...errors, '缺少 frontmatter（--- … ---）'], abs }
  const meta = parsed.meta
  for (const k of REQUIRED_FIELDS) {
    if (!String(meta[k] ?? '').trim()) errors.push(`frontmatter 缺 ${k}`)
  }
  if (meta.type && !TYPES.has(meta.type))
    errors.push(`type 须为 continue 或 parallel（现 ${meta.type}）`)
  if (meta.status && !STATUSES.has(meta.status))
    errors.push(`status 须为 active / blocked / done（现 ${meta.status}）`)
  for (const marker of BODY_MARKERS) {
    if (!parsed.body.includes(marker)) errors.push(`正文缺「${marker}」节`)
  }
  checkExecutions(parsed.body, errors)
  const root = projectRoot()
  const commit = String(meta.commit || '')
  if (commit && commit !== 'none' && !git(['cat-file', '-e', `${commit}^{commit}`], root).ok) {
    errors.push(`commit ${commit} 不可解析（须为当前仓库可达提交或 none）`)
  }
  const generation = Number.parseInt(String(meta.generation ?? ''), 10)
  if (!Number.isFinite(generation) || generation < 1)
    errors.push('generation 须为正整数（首代从 1 起）')
  const status = git(['status', '--porcelain'], root)
  if (status.ok) {
    const selfRel = relative(root, abs)
    const dirtyRows = status.out
      .split('\n')
      .filter(Boolean)
      .filter((line) => !line.includes(selfRel))
    if (dirtyRows.length > 0 && meta.dirty !== 'true')
      errors.push('工作树有未提交改动，需在 frontmatter 声明 dirty: true 并在正文说明')
  }
  if (errors.length === 0) {
    const others = scanHandoffs(dirname(abs), abs)
    const max = others.length > 0 ? others[others.length - 1].generation : 0
    if (generation !== max + 1)
      errors.push(`generation 须为 ${max + 1}（目录已有最大代 ${max}，代数只增不减）`)
  }
  return { ok: errors.length === 0, errors, abs, meta, root }
}

function printErrors(errors) {
  for (const e of errors) process.stderr.write(`handoff: ${e}\n`)
}

function cmdValidate(file) {
  const v = validate(file)
  if (!v.ok) {
    printErrors(v.errors)
    return 2
  }
  audit(v.root, v.meta.delivery, {
    event: 'validate',
    id: v.meta.id,
    generation: Number.parseInt(v.meta.generation, 10),
    status: v.meta.status,
  })
  process.stdout.write(`handoff 校验通过：${v.abs}（第 ${v.meta.generation} 代）\n`)
  return 0
}

function cmdSpawn(file, force) {
  const v = validate(file)
  if (!v.ok) {
    printErrors(v.errors)
    audit(projectRoot(), '', { event: 'blocked', file: basename(resolve(file)), errors: v.errors })
    return 2
  }
  const { abs, meta, root } = v
  const generation = Number.parseInt(meta.generation, 10)
  if (meta.status !== 'active') {
    printErrors([`status=${meta.status}，只有 active 交接可拉起`])
    audit(root, meta.delivery, { event: 'blocked', id: meta.id, generation, reason: 'not-active' })
    return 2
  }
  const maxGenerations = Number.parseInt(envStr('HANDOFF_MAX_GENERATIONS', '5'), 10) || 5
  if (generation > maxGenerations) {
    printErrors([`已达代数上限 ${maxGenerations}（第 ${generation} 代），停止自动拉起`])
    audit(root, meta.delivery, {
      event: 'blocked',
      id: meta.id,
      generation,
      reason: 'max-generations',
    })
    return 2
  }
  const autospawnOff = envStr('HANDOFF_AUTOSPAWN', '1') === '0'
  if (autospawnOff && !force) {
    printErrors(['HANDOFF_AUTOSPAWN=0 已关闭自动拉起（需要拉起时加 --force）'])
    audit(root, meta.delivery, {
      event: 'blocked',
      id: meta.id,
      generation,
      reason: 'autospawn-off',
    })
    return 2
  }
  const previous = scanHandoffs(dirname(abs), abs).at(-1)
  if (previous && meta.commit && meta.commit !== 'none' && previous.meta.commit === meta.commit) {
    printErrors([
      `第 ${previous.generation} → ${generation} 代 commit 无变化（${meta.commit}），判空转停止`,
    ])
    audit(root, meta.delivery, { event: 'blocked', id: meta.id, generation, reason: 'no-progress' })
    return 2
  }

  // 认领门：交接已被存活会话认领时不重复拉起后继（--force 显式接管）。
  const handoffDir = dirname(abs)
  const handoffName = basename(abs)
  const claimTtlMs = (Number.parseInt(envStr('HANDOFF_CLAIM_TTL', '1440'), 10) || 1440) * 60 * 1000
  if (!force) {
    const existing = readClaim(handoffDir, handoffName)
    const live = existing && Date.now() - Date.parse(String(existing.at || '')) <= claimTtlMs
    if (live) {
      printErrors([
        `交接已被会话 ${existing.by} 认领（${existing.at}）；先确认它是否还在推进，确定要接管用 --force`,
      ])
      audit(root, meta.delivery, {
        event: 'blocked',
        id: meta.id,
        generation,
        reason: 'claimed',
        by: existing.by,
      })
      return 2
    }
  }
  if (force) releaseClaim(handoffDir, handoffName)

  const bin = envStr('HANDOFF_CLAUDE_BIN', 'claude')
  if ((bin.includes('/') || bin.includes('\\')) && !existsSync(bin)) {
    printErrors([`HANDOFF_CLAUDE_BIN 指向的 CLI 不存在：${bin}`])
    return 1
  }
  const sessionId = randomUUID()
  // 拉起方：当前会话（Bash 工具里的 CLAUDE_CODE_SESSION_ID）；缺失时退回交接作者。
  // 父子关系同时写进认领侧车、子进程环境与 spawn 审计，三处可互相追溯。
  const parentSession = String(process.env.CLAUDE_CODE_SESSION_ID || meta.from || '')
  // 拉起前用新会话 id 预认领：后继 SessionStart 看到的是自己的认领，不会降级
  const claim = claimHandoff(handoffDir, handoffName, {
    by: sessionId,
    generation,
    source: 'spawn',
    parent: parentSession,
    ttlMs: claimTtlMs,
  })
  if (claim.result === 'other') {
    printErrors([`交接刚被会话 ${claim.claim.by} 认领（${claim.claim.at}）；确定要接管用 --force`])
    audit(root, meta.delivery, {
      event: 'blocked',
      id: meta.id,
      generation,
      reason: 'claimed',
      by: claim.claim.by,
    })
    return 2
  }
  const sessionFile = join(auditDir(root, meta.delivery), 'sessions', `${sessionId}.jsonl`)
  const prompt =
    `读取交接文件 ${abs} 并按其「Next move」继续。` +
    `先读 What is ruled out 与 Do not，不重复已排除方向；完成后按 handoff-template 更新交接状态。`
  const args = [
    '-p',
    prompt,
    '--session-id',
    sessionId,
    '--permission-mode',
    envStr('HANDOFF_PERMISSION_MODE', 'acceptEdits'),
    '--output-format',
    'stream-json',
    '--verbose',
  ]
  const budgetRaw = envStr('HANDOFF_MAX_BUDGET_USD', '5')
  // off / none / 不限 → 不传预算上限；其余按美元值传给 CLI
  const budget = /^(off|none|不限)$/i.test(budgetRaw) ? '' : budgetRaw
  if (budget) args.push('--max-budget-usd', budget)

  const childEnv = { ...process.env }
  delete childEnv.CLAUDE_CODE_CHILD_SESSION
  for (const key of Object.keys(childEnv)) {
    if (/^CLAUDE_CODE_MESSAGING/i.test(key)) delete childEnv[key]
  }
  childEnv.CLAUDE_CODE_FORCE_SESSION_PERSISTENCE = '1'
  // 血缘变量：后继 SessionStart 据此在 hook 日志里写 parentSession
  childEnv.NEXUSOPS_HANDOFF_PARENT_SESSION = parentSession
  childEnv.NEXUSOPS_HANDOFF_FILE = handoffName
  childEnv.NEXUSOPS_HANDOFF_GENERATION = String(generation)
  childEnv.NEXUSOPS_HANDOFF_DELIVERY = String(meta.delivery || '')

  try {
    mkdirSync(dirname(sessionFile), { recursive: true })
    const fd = openSync(sessionFile, 'a')
    const child = spawn(bin, args, {
      cwd: root,
      env: childEnv,
      detached: true,
      stdio: ['ignore', fd, fd],
    })
    child.unref()
    closeSync(fd)
  } catch (err) {
    releaseClaim(handoffDir, handoffName) // 拉起失败回滚预认领，避免留下死认领
    printErrors([`拉起会话失败：${err.message}`])
    audit(root, meta.delivery, { event: 'blocked', id: meta.id, generation, reason: 'spawn-error' })
    return 1
  }
  audit(root, meta.delivery, {
    event: 'spawn',
    id: meta.id,
    generation,
    handoff: handoffName,
    parent: parentSession,
    child: sessionId,
    session: sessionId,
    claim: claim.result,
    cwd: root,
    mode: envStr('HANDOFF_PERMISSION_MODE', 'acceptEdits'),
    budget: budget || null,
  })
  process.stdout.write(
    `handoff 已拉起：第 ${generation} 代 · 父会话 ${parentSession || '?'} → 子会话 ${sessionId}\n` +
      `  交接：${abs}\n  输出：${sessionFile}\n`,
  )
  return 0
}

function cmdStatus(workspace) {
  const dir = resolve(workspace || join(projectRoot(), '.claude', 'handoff'))
  const items = scanHandoffs(dir, '')
  if (items.length === 0) {
    process.stdout.write(`无交接文件：${dir}\n`)
    return 0
  }
  for (const it of items.slice().reverse()) {
    const claim = readClaim(dir, basename(it.file))
    const ex = checkExecutions(it.body, [])
    const claimText = claim
      ? `${claim.by}@${claim.at}${claim.parent ? ` parent=${claim.parent}` : ''}${claim.source ? ` src=${claim.source}` : ''}`
      : 'none'
    const exText =
      ex.total > 0 ? `running=${ex.running} done=${ex.done} unknown=${ex.unknown}` : 'none'
    process.stdout.write(
      `gen ${it.generation}\t${it.meta.status || '?'}\t${it.meta.id || '?'}\t${it.file}\tclaim=${claimText}\texec=${exText}\n`,
    )
  }
  return 0
}

/** 交接血缘：按代际输出「原会话 → 交接文件 → 接手的子会话」链。 */
function cmdLineage(workspace) {
  const dir = resolve(workspace || join(projectRoot(), '.claude', 'handoff'))
  const items = scanHandoffs(dir, '')
  if (items.length === 0) {
    process.stdout.write(`无交接文件：${dir}\n`)
    return 0
  }
  for (const it of items) {
    const claim = readClaim(dir, basename(it.file))
    const from = it.meta.from || '?'
    const to = claim ? claim.by : '未认领'
    const via = claim
      ? claim.source === 'spawn' && claim.parent
        ? `（由 ${claim.parent} 拉起）`
        : `（${claim.source}）`
      : ''
    process.stdout.write(
      `gen ${it.generation}\t${it.meta.status || '?'}\t${from} → ${basename(it.file)} → ${to}${via}\n`,
    )
  }
  return 0
}

function cmdRelease(file) {
  const abs = resolve(file)
  if (!existsSync(abs)) {
    printErrors([`文件不存在：${abs}`])
    return 2
  }
  const parsed = parseFrontmatter(abs)
  const root = projectRoot()
  const removed = releaseClaim(dirname(abs), basename(abs))
  audit(root, parsed?.meta?.delivery, {
    event: 'release',
    file: basename(abs),
    id: parsed?.meta?.id,
    removed,
  })
  process.stdout.write(removed ? `认领已释放：${abs}\n` : `该交接没有认领：${abs}\n`)
  return 0
}

const [cmd, target, ...rest] = process.argv.slice(2)
try {
  let code
  if (cmd === 'validate') code = target ? cmdValidate(target) : 2
  else if (cmd === 'spawn') code = target ? cmdSpawn(target, rest.includes('--force')) : 2
  else if (cmd === 'release') code = target ? cmdRelease(target) : 2
  else if (cmd === 'lineage') code = cmdLineage(target)
  else if (cmd === 'status') code = cmdStatus(target)
  else {
    process.stderr.write(
      '用法：handoff.sh validate <file> | spawn <file> [--force] | release <file> | status [dir] | lineage [dir]\n',
    )
    code = 2
  }
  process.exit(code)
} catch (err) {
  process.stderr.write(`handoff: ${err?.message || err}\n`)
  process.exit(1)
}
