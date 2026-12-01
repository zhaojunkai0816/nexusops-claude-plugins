// doctor-env.mjs —— SessionStart 环境体检适配器（Claude Code / ZCode 共用）。
//
// 规则实现已迁入本插件（零依赖 node: 内置模块）：检查必需二进制 / Node 版本 /
// 机器私有载体未被 git 跟踪 / .gitignore 覆盖 / 模板齐备 / .mcp.json.example 无绝对路径。
// 全绿静默 exit 0；有缺失项输出 hookSpecificOutput.additionalContext 一行摘要；
// 任何异常一律静默 exit 0（失败静默红线，不阻塞会话启动）。
import { spawnSync } from 'node:child_process'
import { accessSync, constants, existsSync, readFileSync, statSync } from 'node:fs'
import { delimiter, isAbsolute, join } from 'node:path'

const ROOT = process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
const NODE_MIN_MAJOR = 24
const MAX_BUFFER = 64 * 1024 * 1024
const PRIVATE_NAMES = new Set(['project.local', 'project.local.yaml', '.mcp.json', '.env'])
const GITIGNORE_EXPECTATIONS = [
  { file: 'project.local.yaml', rules: ['project.local.yaml', 'project.local', '*.local'] },
  { file: '.mcp.json', rules: ['.mcp.json'] },
]

/** 在 PATH 中查找可执行文件（Windows 兼容 PATHEXT）。 */
function findOnPath(name) {
  const pathEnv = process.env.PATH ?? ''
  const extensions =
    process.platform === 'win32'
      ? (process.env.PATHEXT ?? '.COM;.EXE;.BAT;.CMD').split(';').filter(Boolean)
      : ['']
  for (const dir of pathEnv.split(delimiter).filter(Boolean)) {
    for (const ext of extensions) {
      const candidate = join(dir, `${name}${ext}`)
      try {
        if (!statSync(candidate).isFile()) {
          continue
        }
        if (process.platform !== 'win32') {
          accessSync(candidate, constants.X_OK)
        }
        return candidate
      } catch {
        // 继续找
      }
    }
  }
  return undefined
}

/** 只读 git 命令；失败返回 null。 */
function git(repo, args) {
  try {
    const result = spawnSync('git', ['-C', repo, ...args], {
      encoding: 'utf8',
      timeout: 5000,
      maxBuffer: MAX_BUFFER,
    })
    return result.error === undefined && result.status === 0 ? (result.stdout ?? '') : null
  } catch {
    return null
  }
}

/** 读文本；失败返回 undefined。 */
function readText(path) {
  try {
    return readFileSync(path, 'utf8')
  } catch {
    return undefined
  }
}

/** 判断 .gitignore 是否覆盖目标（兼容 / 前缀与尾 /；注释不算）。 */
function gitignoreCovers(content, rules) {
  return content.split(/\r?\n/).some((line) => {
    const trimmed = line.trim()
    if (trimmed === '' || trimmed.startsWith('#')) {
      return false
    }
    return rules.includes(trimmed.replace(/^\/+/, '').replace(/\/+$/, ''))
  })
}

/** 提取 .mcp.json.example 中写绝对路径的 server command。 */
function mcpAbsoluteCommands(content) {
  let parsed
  try {
    parsed = JSON.parse(content)
  } catch {
    return []
  }
  const servers = parsed && typeof parsed === 'object' ? parsed.mcpServers : undefined
  if (servers === null || typeof servers !== 'object') {
    return []
  }
  return Object.entries(servers)
    .filter(
      ([, value]) => value && typeof value === 'object' && isAbsolute(String(value.command ?? '')),
    )
    .map(([name]) => name)
}

const checks = []

// 必需二进制
const cli = findOnPath('nexusops') ?? findOnPath('nexusops-plugins')
if (cli === undefined) {
  checks.push({
    status: 'missing',
    message: 'nexusops CLI 不在 PATH（npm i -g @nexusops/plugins-cli）',
  })
}
for (const name of ['git', 'node']) {
  if (findOnPath(name) === undefined) {
    checks.push({ status: 'missing', message: `${name} 不在 PATH` })
  }
}

// Node 版本
const major = Number(String(process.versions.node).split('.')[0])
if (Number.isNaN(major) || major < NODE_MIN_MAJOR) {
  checks.push({
    status: 'missing',
    message: `node ${process.versions.node} 低于基线（需要 ≥ ${NODE_MIN_MAJOR}）`,
  })
}

// 机器私有载体 / gitignore / 模板
const repo = git(ROOT, ['rev-parse', '--show-toplevel'])
if (repo === null) {
  checks.push({ status: 'info', message: '当前目录不是 git 仓库，跳过载体与 .gitignore 检查' })
} else {
  const repoRoot = repo.trim()
  const tracked = git(repoRoot, ['-c', 'core.quotepath=off', 'ls-files'])
  if (tracked === null) {
    checks.push({ status: 'info', message: 'git ls-files 失败，private-carriers 检查未执行' })
  } else {
    const violations = tracked
      .split(/\r?\n/)
      .filter(Boolean)
      .filter((path) => {
        const name = path.split('/').pop() ?? path
        return (
          PRIVATE_NAMES.has(name) ||
          name.endsWith('.local') ||
          path === '.claude/settings.local.json'
        )
      })
    if (violations.length > 0) {
      checks.push({
        status: 'missing',
        message: `机器私有载体被 git 跟踪（应 gitignore 后移出索引）：${violations.slice(0, 5).join('、')}`,
      })
    }
  }

  const gitignore = readText(join(repoRoot, '.gitignore')) ?? ''
  for (const expectation of GITIGNORE_EXPECTATIONS) {
    if (!gitignoreCovers(gitignore, expectation.rules)) {
      checks.push({
        status: 'missing',
        message: `.gitignore 未覆盖 ${expectation.file}（追加 '${expectation.rules.join("' 或 '")}'）`,
      })
    }
  }

  const local =
    existsSync(join(ROOT, 'project.local.yaml')) || existsSync(join(ROOT, 'project.local'))
  const example =
    existsSync(join(ROOT, 'project.example.yaml')) || existsSync(join(ROOT, 'project.example'))
  if (local && !example) {
    checks.push({
      status: 'missing',
      message: '存在 project.local.yaml 但缺 project.example.yaml 模板（模板入库、本体 gitignore）',
    })
  }

  const mcpContent = readText(join(ROOT, '.mcp.json.example'))
  const offenders = mcpContent === undefined ? [] : mcpAbsoluteCommands(mcpContent)
  if (offenders.length > 0) {
    checks.push({
      status: 'missing',
      message: `.mcp.json.example 的 command 写了绝对路径（本机差异走 gitignore 的 .mcp.json）：${offenders.join('、')}`,
    })
  }
}

const missing = checks.filter((check) => check.status === 'missing')
if (missing.length === 0) {
  process.exit(0)
}

const detail = missing
  .slice(0, 5)
  .map((check) => check.message)
  .join('；')
const suffix = missing.length > 5 ? `…共 ${missing.length} 项` : ''
const context = `本机存在 ${missing.length} 个环境问题：${detail}${suffix}。安装清单见 PREREQUISITES.md。`
process.stdout.write(
  `${JSON.stringify({ hookSpecificOutput: { hookEvent: 'SessionStart', additionalContext: context } })}\n`,
)
process.exit(0)
