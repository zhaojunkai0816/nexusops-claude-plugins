#!/usr/bin/env node
// handoff.mjs —— 自交接校验与拉起（guardian；Node 零依赖，CLI 由 handoff.sh 启动）。
//
// 子命令：
//   validate <file>           frontmatter 必填 / commit 可解析 / 脏工作树已声明 / 代数递增 / 关键节齐全
//   spawn <file> [--force]    校验通过后后台拉起 claude -p 续做；审计落 .claude/logs/handoff/<delivery>/
//   status [dir]              列交接代际与状态（缺省扫项目 .claude/handoff/）
//
// 配置（nexusops.env，启动器已注入）：HANDOFF_AUTOSPAWN / HANDOFF_MAX_GENERATIONS /
// HANDOFF_MAX_BUDGET_USD / HANDOFF_PERMISSION_MODE / HANDOFF_CLAUDE_BIN。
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
const BODY_MARKERS = ['What is ruled out', 'Agents', 'Next move', 'Do not']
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
  if (envStr('HANDOFF_AUTOSPAWN', '0') !== '1' && !force) {
    printErrors(['HANDOFF_AUTOSPAWN 未开启（=1 才自动拉起；手动可加 --force）'])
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

  const bin = envStr('HANDOFF_CLAUDE_BIN', 'claude')
  if ((bin.includes('/') || bin.includes('\\')) && !existsSync(bin)) {
    printErrors([`HANDOFF_CLAUDE_BIN 指向的 CLI 不存在：${bin}`])
    return 1
  }
  const sessionId = randomUUID()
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
  const budget = envStr('HANDOFF_MAX_BUDGET_USD')
  if (budget) args.push('--max-budget-usd', budget)

  const childEnv = { ...process.env }
  delete childEnv.CLAUDE_CODE_CHILD_SESSION
  for (const key of Object.keys(childEnv)) {
    if (/^CLAUDE_CODE_MESSAGING/i.test(key)) delete childEnv[key]
  }
  childEnv.CLAUDE_CODE_FORCE_SESSION_PERSISTENCE = '1'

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
    printErrors([`拉起会话失败：${err.message}`])
    audit(root, meta.delivery, { event: 'blocked', id: meta.id, generation, reason: 'spawn-error' })
    return 1
  }
  audit(root, meta.delivery, {
    event: 'spawn',
    id: meta.id,
    generation,
    session: sessionId,
    cwd: root,
    mode: envStr('HANDOFF_PERMISSION_MODE', 'acceptEdits'),
    budget: budget || null,
  })
  process.stdout.write(
    `handoff 已拉起：第 ${generation} 代 · session ${sessionId}\n` +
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
    process.stdout.write(
      `gen ${it.generation}\t${it.meta.status || '?'}\t${it.meta.id || '?'}\t${it.file}\n`,
    )
  }
  return 0
}

const [cmd, target, ...rest] = process.argv.slice(2)
try {
  let code
  if (cmd === 'validate') code = target ? cmdValidate(target) : 2
  else if (cmd === 'spawn') code = target ? cmdSpawn(target, rest.includes('--force')) : 2
  else if (cmd === 'status') code = cmdStatus(target)
  else {
    process.stderr.write(
      '用法：handoff.sh validate <file> | spawn <file> [--force] | status [dir]\n',
    )
    code = 2
  }
  process.exit(code)
} catch (err) {
  process.stderr.write(`handoff: ${err?.message || err}\n`)
  process.exit(1)
}
