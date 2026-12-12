#!/usr/bin/env node
// handoff.mjs —— 自交接校验与拉起（guardian；Node 零依赖，CLI 由 handoff.sh 启动）。
//
// 子命令：
//   new <slug>                生成交接骨架（frontmatter 已算好代数/chain/commit/脏工作树，正文待补）
//   validate <file>           frontmatter 必填 / commit 可解析 / 脏工作树已声明 / 代数递增 / 关键节齐全；
//                             通过时把同链旧代自动置 superseded（每代落地只收口上一代）
//   prompt <file>             校验通过后输出新会话可直接粘贴的续做提示词（同样收口旧代）
//   spawn <file> [--force]    校验通过后认领并后台拉起 claude -p 续做；审计落 .claude/logs/handoff/<delivery>/
//   release <file>            释放交接认领（手动接管入口）
//   status [dir]              列交接代际、状态、认领（含拉起方）与后续工作
//   lineage [dir]             按代际输出「原会话 → 交接文件 → 接手会话」血缘链
//
// 配置（nexusops.env，启动器已注入）：HANDOFF_AUTOSPAWN / HANDOFF_MAX_GENERATIONS /
// HANDOFF_MAX_BUDGET_USD / HANDOFF_PERMISSION_MODE / HANDOFF_CLAUDE_BIN / HANDOFF_CLAIM_TTL。
// 默认自动拉起开启、单代预算默认不设上限；项目用 HANDOFF_AUTOSPAWN=0 关闭自动拉起，或用 HANDOFF_MAX_BUDGET_USD 设上限。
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
  writeFileSync,
} from 'node:fs'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { randomUUID } from 'node:crypto'
import { claimHandoff, readClaim, releaseClaim } from './ownership.mjs'

const REQUIRED_FIELDS = ['id', 'from', 'to', 'type', 'generation', 'commit', 'created', 'status']
const TYPES = new Set(['continue', 'parallel'])
const STATUSES = new Set(['active', 'blocked', 'done', 'superseded'])
const BODY_MARKERS = ['What is ruled out', 'Next move', 'Do not']
const HANDOFF_NAME = /^handoff[\w.-]*\.md$/i // 宽匹配：扫描/豁免兼容存量散落文件
const STAMPED_NAME = /^handoff-\d{14}-.+\.md$/ // 新建强制：yyyyMMddHHmmss 时间戳前缀，字典序即时间序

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
      })
    } catch {
      /* 损坏文件不阻塞扫描 */
    }
  }
  return items.sort((a, b) => a.generation - b.generation)
}

/** 交接链键：显式 chain 优先；缺省把无 chain 的存量文件视作同一条默认链。 */
function chainKey(meta) {
  return String(meta?.chain ?? '').trim() || '__default__'
}

/** 在给定状态集合里取代数最大的一条（链头候选）；没有命中返回 null。 */
function latestOf(items, statuses) {
  const picked = items.filter((it) => statuses.has(String(it.meta.status ?? '').trim()))
  if (picked.length === 0) return null
  return picked.reduce((a, b) => (a.generation >= b.generation ? a : b))
}

/** 只改 frontmatter 的 status / superseded_by，正文原样保留。 */
function rewriteStatus(file, status, supersededBy) {
  const text = readFileSync(file, 'utf8')
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/)
  if (!m) return false
  let fm = m[1]
  fm = /^status:\s*.*$/m.test(fm)
    ? fm.replace(/^status:\s*.*$/m, `status: ${status}`)
    : `${fm}\nstatus: ${status}`
  if (supersededBy) {
    fm = /^superseded_by:\s*.*$/m.test(fm)
      ? fm.replace(/^superseded_by:\s*.*$/m, `superseded_by: ${supersededBy}`)
      : `${fm}\nsuperseded_by: ${supersededBy}`
  }
  writeFileSync(file, `---\n${fm}\n---\n${text.slice(m[0].length)}`)
  return true
}

/**
 * 新一代落地时收口同链旧代：同链、代数更小、非 done 的交接置 superseded 并回填 superseded_by。
 * 健康链里只有上一代链头命中（更早的已是 superseded），每步 O(1)；扫全量是为了自愈存量多 active。
 * @param {string} abs - 新代交接文件绝对路径（自身排除）。
 * @param {Record<string,string>} meta - 新代 frontmatter。
 * @returns {string[]} 实际被置为 superseded 的文件名。
 */
function supersedePredecessors(abs, meta) {
  const dir = dirname(abs)
  const chain = chainKey(meta)
  const generation = Number.parseInt(String(meta.generation ?? ''), 10)
  const changed = []
  for (const it of scanHandoffs(dir, abs)) {
    if (!Number.isFinite(generation) || it.generation >= generation) continue
    const status = String(it.meta.status ?? '').trim()
    if (status === 'done' || status === 'superseded') continue
    if (chainKey(it.meta) !== chain) continue
    if (rewriteStatus(it.file, 'superseded', meta.id)) changed.push(basename(it.file))
  }
  return changed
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
      `${JSON.stringify({ timestamp: new Date().toISOString(), ...entry })}\n`,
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
    errors.push('文件名须为 handoff-<yyyyMMddHHmmss>-<slug>.md（时间戳前缀保证目录字典序即时间序）')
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

/** 交接目录（项目根下 .claude/handoff/）。 */
function handoffDir(root) {
  return join(root, '.claude', 'handoff')
}

/** 文件名 slug：小写、非字母数字折叠为连字符，空则 task。 */
function slugify(input) {
  const slug = String(input || '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 40)
    .replace(/-+$/g, '')
  return slug || 'task'
}

/** 文件名时间戳前缀 yyyyMMddHHmmss（本地时间；年份 4 位、各字段补零，字典序即时间序）。 */
function stamp(date) {
  const p = (n, width = 2) => String(n).padStart(width, '0')
  return (
    p(date.getFullYear(), 4) +
    p(date.getMonth() + 1) +
    p(date.getDate()) +
    p(date.getHours()) +
    p(date.getMinutes()) +
    p(date.getSeconds())
  )
}

/** 新会话续做提示词：spawn 与 prompt 共用，保证两条入口说法一致。 */
function handoffPrompt(abs) {
  return (
    `读取交接文件 ${abs} 并按其「Next move」继续。` +
    `先读 What is ruled out 与 Do not，不重复已排除方向。` +
    `动手前先判断原方向是否还成立：证据不足、需要用户拍板或原假设不成立时，把交接标 status: blocked 并写明卡点后停下，不猜着继续。` +
    `任务真完成标 status: done；需要再交接就跑 handoff.sh new 写下一代，脚本会在新代校验通过时把本代自动置 superseded。`
  )
}

/** 生成交接骨架：frontmatter 机械字段由脚本算好，正文留给会话补全。 */
function cmdNew(rawSlug) {
  const root = projectRoot()
  const dir = handoffDir(root)
  const slug = slugify(rawSlug)
  const now = new Date()
  const ts = stamp(now)
  mkdirSync(dir, { recursive: true })
  let name = `handoff-${ts}-${slug}.md`
  for (let n = 2; existsSync(join(dir, name)); n += 1) name = `handoff-${ts}-${slug}-${n}.md`
  const abs = join(dir, name)
  const others = scanHandoffs(dir, abs)
  const generation = (others.length > 0 ? others[others.length - 1].generation : 0) + 1
  // 链头继承：有未收口的上一代（active/blocked）就续同一条链，否则铸新链（新任务）。
  const prevHead = latestOf(others, new Set(['active', 'blocked']))
  const id = `${ts}-${slug}`
  const chain = prevHead ? chainKey(prevHead.meta) : id
  const supersedes = prevHead ? basename(prevHead.file) : 'none'
  const head = git(['rev-parse', 'HEAD'], root)
  const commit = head.ok ? head.out : 'none'
  const status = git(['status', '--porcelain'], root)
  const selfRel = relative(root, abs)
  const dirty =
    status.ok &&
    status.out
      .split('\n')
      .filter(Boolean)
      .some((line) => !line.includes(selfRel))
  const sessionId =
    String(process.env.CLAUDE_CODE_SESSION_ID || process.env.ZCODE_SESSION_ID || '').trim() ||
    'unknown'
  const meta = [
    `id: ${id}`,
    `chain: ${chain}`,
    `from: ${sessionId}`,
    'to: pending',
    'type: continue',
    `generation: ${generation}`,
    `commit: ${commit}`,
    `dirty: ${dirty ? 'true' : 'false'}`,
    `created: ${now.toISOString()}`,
    'status: active',
    `supersedes: ${supersedes}`,
  ].join('\n')
  const body = [
    '',
    `# HANDOFF — ${slug}`,
    '',
    'User ask (verbatim): 待填：用户原话或关键约束原句（不改写）',
    '',
    'Stopped by : manual',
    'Budget used: 待填',
    '',
    '## What is true',
    '- 待填：已验证的事实（命令 + 输出要点）',
    '',
    '## What is done',
    '- 待填：已完成的改动（path:line + 验证方式），已提交的给 commit',
    '',
    '## What is ruled out',
    '- 待填：已排除的方向与证据；本轮没有排除动作就写 none 并说明',
    '',
    '## Where it broke',
    '- 待填：错误签名与出现次数；没有就写 none',
    '',
    '## Next move',
    '- 待填：接手第一步的具体动作（文件/命令/参数）',
    '',
    '## Do not',
    '- 待填：刚浪费预算、下一个会话禁止重复的动作',
    '',
  ].join('\n')
  writeFileSync(abs, `---\n${meta}\n---\n${body}`)
  process.stdout.write(
    `交接骨架已创建：${abs}\n` +
      `第 ${generation} 代 · dirty=${dirty ? 'true' : 'false'} · commit=${commit === 'none' ? 'none' : commit.slice(0, 12)}\n` +
      '下一步：补全正文 → validate → prompt\n',
  )
  return 0
}

function cmdPrompt(file) {
  const v = validate(file)
  if (!v.ok) {
    printErrors(v.errors)
    return 2
  }
  supersedePredecessors(v.abs, v.meta)
  process.stdout.write(`${handoffPrompt(v.abs)}\n`)
  return 0
}

function cmdValidate(file) {
  const v = validate(file)
  if (!v.ok) {
    printErrors(v.errors)
    return 2
  }
  const superseded = supersedePredecessors(v.abs, v.meta)
  audit(v.root, v.meta.delivery, {
    event: 'validate',
    handoff_id: v.meta.id,
    handoff_generation: Number.parseInt(v.meta.generation, 10),
    handoff_status: v.meta.status,
    ...(superseded.length > 0 ? { superseded_files: superseded } : {}),
  })
  process.stdout.write(
    `handoff 校验通过：${v.abs}（第 ${v.meta.generation} 代）` +
      `${superseded.length > 0 ? `，已收口上一代：${superseded.join(', ')}` : ''}\n`,
  )
  return 0
}

function cmdSpawn(file, force) {
  const v = validate(file)
  if (!v.ok) {
    printErrors(v.errors)
    audit(projectRoot(), '', {
      event: 'blocked',
      handoff_file: basename(resolve(file)),
      validation_errors: v.errors,
    })
    return 2
  }
  const { abs, meta, root } = v
  const generation = Number.parseInt(meta.generation, 10)
  if (meta.status !== 'active') {
    printErrors([`status=${meta.status}，只有 active 交接可拉起`])
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'not-active',
    })
    return 2
  }
  const maxGenerations = Number.parseInt(envStr('HANDOFF_MAX_GENERATIONS', '5'), 10) || 5
  if (generation > maxGenerations) {
    printErrors([`已达代数上限 ${maxGenerations}（第 ${generation} 代），停止自动拉起`])
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'max-generations',
    })
    return 2
  }
  const autospawnOff = envStr('HANDOFF_AUTOSPAWN', '1') === '0'
  if (autospawnOff && !force) {
    printErrors(['HANDOFF_AUTOSPAWN=0 已关闭自动拉起（需要拉起时加 --force）'])
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'autospawn-off',
    })
    return 2
  }
  const previous = scanHandoffs(dirname(abs), abs).at(-1)
  if (previous && meta.commit && meta.commit !== 'none' && previous.meta.commit === meta.commit) {
    printErrors([
      `第 ${previous.generation} → ${generation} 代 commit 无变化（${meta.commit}），判空转停止`,
    ])
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'no-progress',
    })
    return 2
  }

  // 认领门：交接已被存活会话认领时不重复拉起后继（--force 显式接管）。
  const handoffDir = dirname(abs)
  const handoffName = basename(abs)
  const claimTtlMs = (Number.parseInt(envStr('HANDOFF_CLAIM_TTL', '1440'), 10) || 1440) * 60 * 1000
  if (!force) {
    const existing = readClaim(handoffDir, handoffName)
    const live =
      existing && Date.now() - Date.parse(String(existing.claimed_at || '')) <= claimTtlMs
    if (live) {
      printErrors([
        `交接已被会话 ${existing.claimed_by_session_id} 认领（${existing.claimed_at}）；先确认它是否还在推进，确定要接管用 --force`,
      ])
      audit(root, meta.delivery, {
        event: 'blocked',
        handoff_id: meta.id,
        handoff_generation: generation,
        reason: 'claimed',
        claimed_by_session_id: existing.claimed_by_session_id,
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
    printErrors([
      `交接刚被会话 ${claim.claim.claimed_by_session_id} 认领（${claim.claim.claimed_at}）；确定要接管用 --force`,
    ])
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'claimed',
      claimed_by_session_id: claim.claim.claimed_by_session_id,
    })
    return 2
  }
  // 校验与认领都通过，这一代确定落地：收口同链旧代后再拉起
  const superseded = supersedePredecessors(abs, meta)
  const sessionFile = join(auditDir(root, meta.delivery), 'sessions', `${sessionId}.jsonl`)
  const prompt = handoffPrompt(abs)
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
  const budgetRaw = envStr('HANDOFF_MAX_BUDGET_USD', 'off')
  // off / none / 不限 / 未设置 → 不传预算上限；其余按美元值传给 CLI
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
    audit(root, meta.delivery, {
      event: 'blocked',
      handoff_id: meta.id,
      handoff_generation: generation,
      reason: 'spawn-error',
    })
    return 1
  }
  audit(root, meta.delivery, {
    event: 'spawn',
    handoff_id: meta.id,
    handoff_generation: generation,
    handoff_file: handoffName,
    parent_session_id: parentSession,
    child_session_id: sessionId,
    claim_status: claim.result,
    working_directory: root,
    permission_mode: envStr('HANDOFF_PERMISSION_MODE', 'acceptEdits'),
    max_budget_usd: budget || null,
    ...(superseded.length > 0 ? { superseded_files: superseded } : {}),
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
    const claimText = claim
      ? `${claim.claimed_by_session_id}@${claim.claimed_at}${claim.parent_session_id ? ` parent_session_id=${claim.parent_session_id}` : ''}${claim.claim_source ? ` claim_source=${claim.claim_source}` : ''}`
      : 'none'
    process.stdout.write(
      `gen ${it.generation}\t${it.meta.status || '?'}\t${it.meta.id || '?'}\t${it.file}\tclaim=${claimText}\n`,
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
    const to = claim ? claim.claimed_by_session_id : '未认领'
    const via = claim
      ? claim.claim_source === 'spawn' && claim.parent_session_id
        ? `（由 ${claim.parent_session_id} 拉起）`
        : `（${claim.claim_source}）`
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
    handoff_file: basename(abs),
    handoff_id: parsed?.meta?.id,
    claim_removed: removed,
  })
  process.stdout.write(removed ? `认领已释放：${abs}\n` : `该交接没有认领：${abs}\n`)
  return 0
}

const [cmd, target, ...rest] = process.argv.slice(2)
try {
  let code
  if (cmd === 'new') code = target ? cmdNew(target) : 2
  else if (cmd === 'validate') code = target ? cmdValidate(target) : 2
  else if (cmd === 'prompt') code = target ? cmdPrompt(target) : 2
  else if (cmd === 'spawn') code = target ? cmdSpawn(target, rest.includes('--force')) : 2
  else if (cmd === 'release') code = target ? cmdRelease(target) : 2
  else if (cmd === 'lineage') code = cmdLineage(target)
  else if (cmd === 'status') code = cmdStatus(target)
  else {
    process.stderr.write(
      '用法：handoff.sh new <slug> | validate <file> | prompt <file> | spawn <file> [--force] | release <file> | status [dir] | lineage [dir]\n',
    )
    code = 2
  }
  process.exit(code)
} catch (err) {
  process.stderr.write(`handoff: ${err?.message || err}\n`)
  process.exit(1)
}
