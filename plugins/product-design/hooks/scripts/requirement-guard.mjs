// requirement-guard.mjs —— 需求/契约文档 PostToolUse 守卫。
//
// 读 stdin，限定 docs/requirements 或 docs/spec，调用 nexusops-knowledge 校验：
// 通过静默；失败只注入不超过 8 行的 additionalContext；任何异常 exit 0，不阻塞宿主。
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const TARGET = /[\\/]docs[\\/]+(requirements|spec)[\\/]+/
const RULES = [
  'docs-header-schema',
  'docs-header-status',
  'docs-status-ledger',
  'docs-spec-metadata',
  'docs-spec-mirror-layout',
]

/**
 * 判断写入路径是否属于需求/契约文档。
 *
 * @param file 文件路径。
 *
 * @returns 是否目标文件。
 */
export function isTargetFile(file) {
  return typeof file === 'string' && TARGET.test(file)
}

/**
 * 对单个文档跑 CLI 校验。
 *
 * @param file 文件路径。
 * @param options 选项。
 * @param options.bin CLI 可执行文件。
 * @param options.timeout 超时毫秒。
 *
 * @returns 是否跳过与要注入的上下文。
 */
export function checkDocsFile(file, options = {}) {
  if (!isTargetFile(file)) {
    return { skipped: true, context: '' }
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
  try {
    execFileSync(bin, args, {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
      timeout: options.timeout ?? 8000,
    })
    return { skipped: false, context: '' }
  } catch (error) {
    // CLI 缺失 / 被杀 / 非退出码失败：静默。
    if (typeof error.status !== 'number') {
      return { skipped: false, context: '' }
    }
    const raw = `${error.stdout ?? ''}${error.stderr ?? ''}`.trim()
    if (raw === '') {
      return { skipped: false, context: '' }
    }
    const lines = raw
      .split('\n')
      .filter((line) => line.trim() !== '')
      .slice(0, 8)
    return { skipped: false, context: `需求文档检查未通过（${file}）：\n${lines.join('\n')}` }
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
