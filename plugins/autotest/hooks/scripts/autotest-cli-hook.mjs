#!/usr/bin/env node
// autotest-cli-hook.mjs —— autotest lint 的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则实现全部在 nexusops-rules CLI
// （`lint --stack pytest --format json`）；本文件只做 stdin 解析、CLI 调用、
// 与输出协议映射。CLI 缺失/异常按 PYTEST_LINT_FAILURE_MODE（open 默认静默 / strict 拦截）。
// 用法：node autotest-cli-hook.mjs post|stop（由 hooks 启动器调用）。
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'

const STACK = 'pytest'
const STATUS_PREFIX = 'autotest'
const FAILURE_ENV = 'PYTEST_LINT_FAILURE_MODE'
const MODE = process.argv[2] === 'stop' ? 'stop' : 'post'

/** 读 stdin 全文 JSON（解析失败按空对象，静默放行）。 */
function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

const payload = readPayload()
const isZcode = Boolean(process.env.ZCODE_PLUGIN_ID || process.env.ZCODE_PLUGIN_ROOT)
const hostTool = isZcode ? 'zcode' : 'claude'
const failureMode = (process.env[FAILURE_ENV] || 'open').trim().toLowerCase()

/** hook 执行目录：payload cwd > 两宿主注入变量 > 当前目录。 */
function cwdOf() {
  return (
    payload.cwd ||
    process.env.CLAUDE_PROJECT_DIR ||
    process.env.ZCODE_PROJECT_DIR ||
    process.cwd()
  )
}

/** 状态落点：git 仓库根（会话在子目录时不散落）。 */
function gitRoot(cwd) {
  const result = spawnSync('git', ['-C', cwd, 'rev-parse', '--show-toplevel'], {
    encoding: 'utf8',
    timeout: 5000,
  })
  return result.status === 0 && result.stdout.trim() ? result.stdout.trim() : cwd
}

/** 调 CLI：ok=false 表示基础设施异常（缺失/超时/输出损坏）。 */
function callCli(args, cwd) {
  const bin = process.env.NEXUSOPS_RULES_BIN || 'nexusops-rules'
  const result = spawnSync(bin, args, { cwd, encoding: 'utf8', timeout: 20000 })
  if (result.error) {
    return { ok: false, reason: result.error.message }
  }
  if (result.status !== 0 && result.status !== 1) {
    return { ok: false, reason: result.stderr || `exit ${result.status}` }
  }
  try {
    return { ok: true, findings: JSON.parse(result.stdout || '[]') }
  } catch {
    return { ok: false, reason: 'CLI 输出非 JSON' }
  }
}



/** 统计红线/提醒与命中规则。 */
function counts(findings) {
  const red = findings.filter((f) => f.severity === 'B').length
  return { red, warn: findings.length - red, ids: [...new Set(findings.map((f) => f.ruleId))] }
}

/** 命中清单文本（file:line: [规则 ID] 提示）。 */
function reportLines(findings) {
  return findings.map((f) => `${f.file}:${f.line}: [${f.ruleId}] ${f.message}`).join('\n')
}

/** PostToolUse 基础设施异常出口：open 静默；strict 按宿主语义拦截。 */
function infraPost() {
  if (failureMode !== 'strict') {
    return 0
  }
  const msg = `${STACK} lint 引擎（nexusops-rules CLI）不可用或异常，本次检查未完成`
  if (isZcode) {
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PostToolUse',
          additionalContext: `${msg}（${FAILURE_ENV}=strict 提示，非阻塞）`,
        },
      }),
    )
    return 0
  }
  process.stderr.write(`${msg}；已按 strict 拦截（设 ${FAILURE_ENV}=open 恢复静默放行）\n`)
  return 2
}

if (MODE === 'post') {
  const input = payload.tool_input || {}
  const file = input.file_path || input.path || input.file || ''
  if (!file) {
    process.exit(0)
  }
  const cwd = cwdOf()
  const root = gitRoot(cwd)
  const result = callCli(['lint', '--stack', STACK, '--format', 'json', String(file)], cwd)
  if (!result.ok) {
    process.exit(infraPost())
  }
  const findings = result.findings
  const { red, warn, ids } = counts(findings)
  if (findings.length === 0) {
    process.exit(0)
  }
  const report = reportLines(findings)
  const header = red
    ? `${STACK} lint 红线（必须修复）：${red} 条\n`
    : `${STACK} lint 提醒（非红线，可酌情处理）\n`
  if (isZcode) {
    process.stdout.write(
      JSON.stringify({ hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: header + report } }),
    )
    process.exit(0)
  }
  if (red > 0) {
    process.stderr.write(header + report)
    process.exit(2)
  }
  process.stdout.write(
    JSON.stringify({ hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: header + report } }),
  )
  process.exit(0)
}

// Stop：轮次收尾对工作区未提交改动跑同一套规则（interval 由 payload.cwd 定位）
const cwd = cwdOf()
const root = gitRoot(cwd)
if (payload.stop_hook_active) {
  process.exit(0)
}
const result = callCli(['lint', '--stack', STACK, '--changed', '--format', 'json'], cwd)
if (!result.ok) {
  process.exit(0)
}
const findings = result.findings
const { red, warn, ids } = counts(findings)
if (red > 0) {
  process.stdout.write(
    JSON.stringify({
      decision: 'block',
      reason: `${STACK} 收尾复查：工作区未提交改动里有 ${red} 条 lint 红线未修，先修复再结束（修复后复查自动通过）：\n${reportLines(findings)}`,
    }),
  )
  process.exit(0)
}
if (warn > 0) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'Stop',
        additionalContext: `${STACK} 收尾复查：${warn} 条非红线提醒（可酌情处理）：\n${reportLines(findings)}`,
      },
    }),
  )
}
process.exit(0)
