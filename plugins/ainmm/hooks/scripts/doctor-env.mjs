// doctor-env.mjs —— SessionStart 环境体检适配器（Claude Code / ZCode 共用）。
//
// 调 nexusops-rules doctor env --format json（≥ 0.13.0）：全绿静默 exit 0；
// 有缺失项输出 hookSpecificOutput.additionalContext 一行摘要（两边协议同形）；
// CLI 缺失 / 超时 / 输出异常一律静默 exit 0（失败静默红线，不阻塞会话启动）。
import { spawnSync } from 'node:child_process'

const bin = process.env.NEXUSOPS_RULES_BIN || 'nexusops-rules'

let result
try {
  result = spawnSync(bin, ['doctor', 'env', '--format', 'json'], {
    encoding: 'utf8',
    timeout: 8000,
  })
} catch {
  process.exit(0)
}

if (!result || result.error !== undefined || result.status === null) {
  process.exit(0)
}
if (result.status !== 0 && result.status !== 1) {
  // 2 = strict 引擎异常（本适配器不传 strict，出现即视作不可信输出），静默放行
  process.exit(0)
}

let report
try {
  report = JSON.parse(result.stdout ?? '')
} catch {
  process.exit(0)
}
if (!report || report.ok !== false || !Array.isArray(report.checks)) {
  process.exit(0)
}

const missing = report.checks.filter((check) => check && check.status === 'missing')
if (missing.length === 0) {
  process.exit(0)
}

const detail = missing
  .slice(0, 5)
  .map((check) => `${check.id}: ${check.message}`)
  .join('；')
const suffix = missing.length > 5 ? `…共 ${missing.length} 项` : ''
const context =
  `【doctor env】环境缺失 ${missing.length} 项：${detail}${suffix}。` +
  '跑 `nexusops-rules doctor env` 看详情与修复指引（安装清单见 PREREQUISITES.md）。'

process.stdout.write(
  `${JSON.stringify({ hookSpecificOutput: { hookEvent: 'SessionStart', additionalContext: context } })}\n`,
)
process.exit(0)
