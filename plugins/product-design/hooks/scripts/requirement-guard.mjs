// requirement-guard.mjs —— 需求/契约文档 PostToolUse 守卫。
//
// 读 stdin，按路径分流校验：
// - 存量需求/契约文档（docs/requirements/**、docs/spec/**）：调用 nexusops-knowledge docs check；
// - 新契约文件（features/features.json、features/<epic>/<feature>/story-*.md、contract.json）：
//   调用项目级 feature 契约工具 `scripts/features.py check`（无该脚本则静默跳过）。
// 通过静默；失败只注入不超过 8 行的 additionalContext；任何异常 exit 0，不阻塞宿主。
import { spawnSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const LEGACY_TARGET = /(?:^|\/)docs\/(?:requirements|spec)\//
const FEATURES_TARGET =
  /(?:^|\/)features\/(?:features\.json|[^/]+\/[^/]+\/(?:story-[^/]+\.md|contract\.json))$/
const RULES = [
  'docs-header-schema',
  'docs-header-status',
  'docs-status-ledger',
  'docs-spec-metadata',
  'docs-spec-mirror-layout',
]
const PYTHON_CANDIDATES = ['python3', 'python', 'py']
const MAX_CONTEXT_LINES = 8

/**
 * 判断写入路径是否属于需求/契约文档（存量 docs 路径或 features 新契约路径）。
 *
 * @param file 文件路径。
 *
 * @returns 是否目标文件。
 */
export function isTargetFile(file) {
  if (typeof file !== 'string') {
    return false
  }
  const normalized = file.replace(/\\/g, '/')
  return LEGACY_TARGET.test(normalized) || FEATURES_TARGET.test(normalized)
}

/**
 * 把失败输出压成注入上下文（最多 8 行）。
 *
 * @param label 提示前缀。
 * @param file 文件路径。
 * @param output CLI 标准输出与标准错误。
 *
 * @returns 注入上下文；输出为空时返回空串。
 */
function formatContext(label, file, output) {
  const raw = `${output ?? ''}`.trim()
  if (raw === '') {
    return ''
  }
  const lines = raw
    .split('\n')
    .filter((line) => line.trim() !== '')
    .slice(0, MAX_CONTEXT_LINES)
  return `${label}（${file}）：\n${lines.join('\n')}`
}

/**
 * 从文件所在目录向上找含 features/features.json 的项目根。
 *
 * @param file 文件路径。
 *
 * @returns 项目根；找不到返回 undefined。
 */
function findFeaturesRoot(file) {
  let dir = dirname(resolve(file))
  for (;;) {
    if (existsSync(join(dir, 'features', 'features.json'))) {
      return dir
    }
    const parent = dirname(dir)
    if (parent === dir) {
      return undefined
    }
    dir = parent
  }
}

/**
 * 定位可用的 Python 解释器并执行 features 契约工具。
 *
 * @param script 契约工具脚本绝对路径。
 * @param root 项目根（工作目录）。
 * @param timeout 超时毫秒。
 *
 * @returns 子进程结果；解释器不可用返回 undefined。
 */
function runPython(script, root, timeout) {
  for (const bin of PYTHON_CANDIDATES) {
    const probe = spawnSync(bin, ['--version'], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
      timeout: 2000,
    })
    if (probe.error || probe.status !== 0) {
      continue
    }
    return spawnSync(bin, [script, 'check'], {
      cwd: root,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
      timeout,
    })
  }
  return undefined
}

/**
 * 对 features 新契约文件跑项目级契约工具校验。
 *
 * @param file 文件路径。
 * @param options 选项。
 * @param options.timeout 超时毫秒。
 *
 * @returns 是否跳过与要注入的上下文。
 */
function checkFeaturesFile(file, options = {}) {
  const root = findFeaturesRoot(file)
  if (root === undefined) {
    return { skipped: false, context: '' }
  }
  const script = join(root, 'scripts', 'features.py')
  if (!existsSync(script)) {
    return { skipped: false, context: '' }
  }
  const result = runPython(script, root, options.timeout ?? 8000)
  if (result === undefined || result.error || typeof result.status !== 'number') {
    return { skipped: false, context: '' }
  }
  if (result.status === 0) {
    return { skipped: false, context: '' }
  }
  return {
    skipped: false,
    context: formatContext(
      '需求契约检查未通过',
      file,
      `${result.stdout ?? ''}${result.stderr ?? ''}`,
    ),
  }
}

/**
 * 对单个需求/契约文档跑校验。
 *
 * @param file 文件路径。
 * @param options 选项。
 * @param options.bin nexusops-knowledge CLI 可执行文件。
 * @param options.timeout 超时毫秒。
 *
 * @returns 是否跳过与要注入的上下文。
 */
export function checkDocsFile(file, options = {}) {
  if (!isTargetFile(file)) {
    return { skipped: true, context: '' }
  }
  const normalized = file.replace(/\\/g, '/')
  if (FEATURES_TARGET.test(normalized) && !LEGACY_TARGET.test(normalized)) {
    return checkFeaturesFile(file, options)
  }
  const bin = options.bin ?? process.env.NEXUSOPS_KNOWLEDGE_BIN ?? 'nexusops-knowledge'
  const args = [
    'docs',
    'check',
    '--file',
    file,
    '--format',
    'text',
    ...RULES.flatMap((rule) => ['--rule', rule]),
  ]
  let result
  try {
    result = spawnSync(bin, args, {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
      timeout: options.timeout ?? 8000,
    })
  } catch {
    return { skipped: false, context: '' }
  }
  // CLI 缺失 / 被杀 / 非退出码失败：静默。
  if (result.error || typeof result.status !== 'number' || result.status === 0) {
    return { skipped: false, context: '' }
  }
  return {
    skipped: false,
    context: formatContext(
      '需求文档检查未通过',
      file,
      `${result.stdout ?? ''}${result.stderr ?? ''}`,
    ),
  }
}

/**
 * 入口：读 stdin、校验、必要时输出 additionalContext。
 */
function main() {
  let event
  try {
    event = JSON.parse(readFileSync(0, 'utf8'))
  } catch {
    process.exit(0)
  }
  const file = event?.tool_input?.file_path ?? event?.tool_input?.filePath ?? ''
  const result = checkDocsFile(file)
  if (result.context !== '') {
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PostToolUse',
          additionalContext: result.context,
        },
      }) + '\n',
    )
  }
  process.exit(0)
}

try {
  if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    main()
  }
} catch {
  // 静默退出。
}
