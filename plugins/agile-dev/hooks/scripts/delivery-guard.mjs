#!/usr/bin/env node
// delivery-guard.mjs —— 交付工作空间守卫（PostToolUse，Claude Code / ZCode 共用）。
//
// 四条检查：交付卡写盘后的结构与文头（命名 / INTENT / 根目录白名单 / 附件忽略 / SUMMARY 前置 PLAN）、
// docs 写盘后的反向引用（docs 不得引用具体交付卡）、specs 写盘提示（旧兼容只读）、
// 提交后的 Task trailer 与交付卡对应关系。
// 命中输出 exit 2 + stderr（ZCode 降级 additionalContext + exit 0）；任何内部异常静默 exit 0。
import { existsSync, readFileSync } from 'node:fs'
import { basename, join, resolve } from 'node:path'
import { spawnSync } from 'node:child_process'
import { pathToFileURL } from 'node:url'

const CARD_NAME = /^\d{14}(-[a-z0-9][a-z0-9-]*)?$/
const CARD_FILES = new Set([
  'INTENT.md',
  'PLAN.md',
  'SUMMARY.md',
  'TASKS.md',
  'DESIGN.md',
  'DECISIONS.md',
  'TODO.md',
  'PRODUCT.md',
  'TEST-DESIGN.md',
])
const CARD_DIRS = new Set(['attachments', 'design'])
// INTENT 文头校验口径；canonical 在 templates/intent.md，tests 有对账用例防漂移。
export const STATUS_VALUES = new Set(['active', 'blocked', 'done'])
export const INTENT_ADVISORY = ['epic', 'feature', 'risk', 'task', 'refs']
const ATTACHMENTS_IGNORE = /(^|\n)\s*\.claude\/delivery\/\*\*\/attachments\/?\s*(\n|$)/
const TASK_TRAILER = /^Task:\s*(\S+)\s*$/m
const DELIVERY_CARD_REF =
  /(?<![A-Za-z0-9_.-])(?:\.claude\/)?delivery\/\d{8,14}(?:-[A-Za-z0-9._-]+)?/g

/** 读取 stdin 的 hook payload；非法 JSON 返回空对象。 */
function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

/** 路径归一：Windows 反斜杠转正斜杠。 */
function normalizePath(value) {
  return String(value || '').replace(/\\/g, '/')
}

/** 解析 markdown 文件头 frontmatter 的顶层键；没有文头返回 null。 */
function parseFrontmatter(text) {
  const source = String(text || '')
  const bom = String.fromCharCode(0xfeff)
  const lines = (source.startsWith(bom) ? source.slice(bom.length) : source).split(/\r?\n/)
  if (lines[0]?.trim() !== '---') return null
  const end = lines.findIndex((line, index) => index > 0 && line.trim() === '---')
  if (end < 0) return null
  const meta = {}
  for (const line of lines.slice(1, end)) {
    const match = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/)
    if (match) meta[match[1]] = match[2].trim()
  }
  return meta
}

/** 判断项目 .gitignore 是否已排除交付附件目录。 */
function attachmentsIgnored(root) {
  const file = join(root, '.gitignore')
  if (!existsSync(file)) return !existsSync(join(root, '.git'))
  try {
    return ATTACHMENTS_IGNORE.test(readFileSync(file, 'utf8'))
  } catch {
    return true
  }
}

/** 执行 git 并返回 stdout；失败返回 null。 */
function git(root, args) {
  try {
    const result = spawnSync('git', ['-C', root, ...args], {
      encoding: 'utf8',
      timeout: 3000,
    })
    if (result.status !== 0) return null
    return String(result.stdout || '')
  } catch {
    return null
  }
}

/**
 * 检查一次交付卡写盘。
 * @param {string} filePath 被写入文件的绝对路径（可含 Windows 反斜杠）。
 * @param {string} [projectRoot] 项目根目录回退值。
 * @returns {string[]} 人类可读的问题列表；空数组表示通过。
 */
export function checkDeliveryFile(filePath, projectRoot) {
  const path = normalizePath(filePath)
  const match = path.match(/(?:^|\/)\.claude\/delivery\/([^/]+)(?:\/(.*))?$/)
  if (!match) return []
  const card = match[1]
  const rest = match[2] || ''
  const issues = []
  if (!CARD_NAME.test(card)) {
    issues.push(
      `交付卡目录名不符合「YYYYMMDDHHmmss-短名」：${card}。把目录改成 14 位时间戳开头（例 20261202153000-order-export）后继续。`,
    )
  }
  if (!rest) {
    issues.push(
      `交付卡文件必须放在具体交付卡目录内：${card}。先建 .claude/delivery/<时间戳>-<短名>/ 再写文件。`,
    )
    return issues
  }
  const base = basename(path)
  const top = rest.split('/')[0]
  const cardDir = path.slice(0, path.length - rest.length - 1)
  const derivedRoot = path.slice(0, path.indexOf('/.claude/delivery/'))
  const root = derivedRoot || projectRoot || process.cwd()
  if (!rest.includes('/')) {
    if (!CARD_FILES.has(top)) {
      issues.push(
        `交付卡根目录只放 INTENT/PLAN/SUMMARY/TASKS/DESIGN/DECISIONS/TODO/PRODUCT/TEST-DESIGN：${top} 不受支持。设计草稿放 design/，证据放 attachments/。`,
      )
    }
  } else if (!CARD_DIRS.has(top)) {
    issues.push(
      `交付卡里只允许 attachments/ 与 design/ 子目录：${top}/ 不受支持。设计草稿放 design/，证据放 attachments/。`,
    )
  }
  if (base !== 'INTENT.md' && !existsSync(join(cardDir, 'INTENT.md'))) {
    issues.push(
      `交付卡缺少 INTENT.md：${card}。先写 INTENT.md（目标/范围/非目标/约束 + title/status 文头）再写其他文件。`,
    )
  }
  if (base === 'INTENT.md') {
    let text = ''
    try {
      text = readFileSync(path, 'utf8')
    } catch {
      // 读不到按空文头处理，交给下面的 frontmatter 检查提示。
    }
    const meta = parseFrontmatter(text)
    if (!meta) {
      issues.push(
        `INTENT.md 缺少 frontmatter 文头：${card}。补 title/status（例：---\\ntitle: …\\nstatus: active\\n---）。`,
      )
    } else {
      if (!meta.title) issues.push(`INTENT.md 文头缺 title：${card}。补上 title 后继续。`)
      if (!meta.status || !STATUS_VALUES.has(meta.status)) {
        issues.push(
          `INTENT.md 文头 status 缺失或无效：${card}。status 只能是 active / blocked / done。`,
        )
      }
      const missing = INTENT_ADVISORY.filter((key) => !Object.hasOwn(meta, key))
      if (missing.length) {
        issues.push(`INTENT.md 文头建议补全：${missing.join(' / ')}（状态恢复与反查依赖这些键）。`)
      }
    }
  }
  if (base === 'SUMMARY.md' && !existsSync(join(cardDir, 'PLAN.md'))) {
    issues.push(
      `写 SUMMARY.md 前必须先有 PLAN.md：${card}。代码交付的单元拆分与验收标准写在 PLAN.md。`,
    )
  }
  if (top === 'attachments' && !attachmentsIgnored(root)) {
    issues.push(
      '项目 .gitignore 还没有排除附件目录。在项目根 .gitignore 加一行：.claude/delivery/**/attachments/',
    )
  }
  return issues
}

/**
 * 检查知识库文档是否反向引用具体交付卡。
 * @param {string} filePath 被写入的 docs 文件绝对路径。
 * @returns {string[]} 人类可读的问题列表；空数组表示通过。
 */
export function checkDocsFile(filePath) {
  const path = normalizePath(filePath)
  if (!/(?:^|\/)docs\//.test(path)) return []
  let text
  try {
    text = readFileSync(path, 'utf8')
  } catch {
    return []
  }
  const refs = [...text.matchAll(DELIVERY_CARD_REF)].map((item) => item[0].trim())
  if (!refs.length) return []
  return [
    `知识库文档不能反向引用交付卡：${path}。删掉指向 ${refs[0]} 的引用，把结论直接写进文档；交付卡可以单向引用 docs。`,
  ]
}

/**
 * 检查写入旧兼容工作空间 `.claude/specs/`。新交付产物一律落交付卡，specs 只读旧任务。
 * @param {string} filePath 被写入的文件绝对路径。
 * @returns {string[]} 人类可读的问题列表；空数组表示通过。
 */
export function checkSpecsFile(filePath) {
  const path = normalizePath(filePath)
  if (!/(?:^|\/)\.claude\/specs\//.test(path)) return []
  return [
    `旧兼容工作空间 .claude/specs/ 只读：${path}。新交付产物落 .claude/delivery/<id>/（状态文件在卡根，设计草稿放 design/，证据放 attachments/）；确需改旧任务时在 DECISIONS 记原因。`,
  ]
}

/**
 * 检查最近一次提交的 Task trailer 与交付卡是否对应。
 * @param {string} cwd 提交时的工作目录。
 * @returns {string[]} 人类可读的问题列表；空数组表示通过。
 */
export function checkCommit(cwd) {
  const start = normalizePath(cwd || process.cwd())
  const top = git(start, ['rev-parse', '--show-toplevel'])
  const root = top ? normalizePath(top.trim()) : start
  const message = git(root, ['log', '-1', '--format=%B'])
  if (message === null) return []
  const files = git(root, ['show', '--name-only', '--format=', 'HEAD'])
  if (files === null) return []
  const touched = [
    ...new Set(
      files
        .split(/\r?\n/)
        .map((line) => normalizePath(line).trim())
        .map((line) => {
          const match = line.match(/(?:^|\/)\.claude\/delivery\/([^/]+)\//)
          return match ? match[1] : ''
        })
        .filter(Boolean),
    ),
  ]
  const task = (message.match(TASK_TRAILER) || [])[1] || ''
  const issues = []
  if (task) {
    if (!existsSync(join(root, '.claude', 'delivery', task, 'INTENT.md'))) {
      issues.push(
        `提交信息里的 Task 指向不存在的交付卡：${task}。核对 id；新卡先建 .claude/delivery/${task}/INTENT.md。`,
      )
    }
    if (touched.length && !touched.includes(task)) {
      issues.push(
        `提交的 Task trailer 与改动的交付卡不一致：trailer=${task}，改动=${touched.join(' / ')}。核对 id。`,
      )
    }
  } else if (touched.length) {
    issues.push(
      `这次提交改了交付卡（${touched.join(' / ')}），但提交信息缺少 Task: <交付卡 id> trailer。补上后 git commit --amend（未 push 时）。`,
    )
  }
  return issues
}

/** 把问题回给宿主：Claude Code 走 exit 2 + stderr，ZCode 走 additionalContext + exit 0。 */
function emit(issues) {
  const text = issues.join('\n')
  if (
    process.env.ZCODE_PLUGIN_ID ||
    process.env.ZCODE_PLUGIN_ROOT ||
    process.env.ZCODE_PROJECT_DIR
  ) {
    process.stdout.write(
      `${JSON.stringify({ hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: text } })}\n`,
    )
    process.exit(0)
  }
  process.stderr.write(`${text}\n`)
  process.exit(2)
}

/** 入口：file 模式检查写盘，commit 模式检查最近一次提交。 */
function main() {
  const mode = process.argv[2] === 'commit' ? 'commit' : 'file'
  const payload = readPayload()
  const cwd = normalizePath(
    payload.cwd || process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd(),
  )
  let issues = []
  if (mode === 'commit') {
    issues = checkCommit(cwd)
  } else {
    const filePath = normalizePath(
      payload.tool_input?.file_path ||
        payload.tool_input?.path ||
        payload.tool_input?.notebook_path,
    )
    if (!filePath) return
    const absolute = resolve(cwd, filePath)
    if (/(?:^|\/)\.claude\/delivery\//.test(absolute)) {
      issues = checkDeliveryFile(absolute, cwd)
    } else if (/(?:^|\/)docs\//.test(absolute)) {
      issues = checkDocsFile(absolute)
    } else if (/(?:^|\/)\.claude\/specs\//.test(absolute)) {
      issues = checkSpecsFile(absolute)
    }
  }
  if (issues.length) emit(issues)
}

// 入口异常静默放行（exit 0）：守卫只提示、不拦写，内部出错也不弹 stderr、不阻塞宿主。
try {
  if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main()
} catch {
  // 静默退出。
}
