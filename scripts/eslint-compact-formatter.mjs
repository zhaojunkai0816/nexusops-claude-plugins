// eslint-compact-formatter.mjs —— eslint 紧凑报告器（pre-commit 输出省 token）。
//
// eslint 默认 stylish 每条带绝对路径、多行块；本报告器每条一行、路径相对仓库根。
// 用法：eslint --format <本文件> [files...]

import path from 'node:path'

/**
 * 把 eslint 结果压成一行一条的文本。
 * @param {Array} results eslint 结果集
 * @param {{cwd?: string}} context 运行上下文（取仓库根做相对路径基准）
 * @returns {string} 文本报告（无问题时为空串）
 */
export default function format(results, context) {
  const cwd = context?.cwd || process.cwd()
  const lines = []
  let errors = 0
  let warnings = 0
  for (const file of results) {
    for (const message of file.messages || []) {
      if (message.severity === 2) errors += 1
      else warnings += 1
      const rel = path.relative(cwd, file.filePath).split(path.sep).join('/')
      const loc = message.line ? `${rel}:${message.line}:${message.column}` : rel
      const rule = message.ruleId ? ` (${message.ruleId})` : ''
      lines.push(`${loc} ${message.severity === 2 ? 'error' : 'warning'} ${message.message}${rule}`)
    }
  }
  if (!lines.length) {
    return ''
  }
  lines.push(
    `${errors > 0 ? '[FAIL]' : '[WARN]'} ${errors + warnings} problems (${errors} errors, ${warnings} warnings)`,
  )
  return `${lines.join('\n')}\n`
}
