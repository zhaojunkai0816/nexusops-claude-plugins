#!/usr/bin/env node
// agile-dev-commit-gate.mjs —— agile-dev 提交纪律门禁的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则实现在 nexusops-rules CLI
// （`commit --format json --only commit-,signature-`，单一提交守卫命令按前缀取纪律+署名域）；
// 本文件只做 stdin 解析、git commit 识别、-m 消息提取与 deny 协议映射。
// CLI 缺失/异常按 AGILE_DEV_DEBT_GATE_FAILURE_MODE（open 默认静默 / strict deny）。
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { logEvent, mask, rootDirOf } from '../lib/hook-log.mjs'

const FAILURE_ENV = 'AGILE_DEV_DEBT_GATE_FAILURE_MODE'

/** 读 stdin 全文 JSON（解析失败按空对象，静默放行）。 */
function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

const payload = readPayload()
const failureMode = (process.env[FAILURE_ENV] || 'open').trim().toLowerCase()

/** 观测留痕：决策点写项目 .claude/logs/hook/hooks.jsonl（GUARDIAN_LOG=off / 写失败静默）。 */
function log(action, extra = {}) {
  logEvent(
    rootDirOf(payload),
    { plugin: 'agile-dev', hook: 'commit-gate', action, ...extra },
    payload,
  )
}

/** hook 执行目录：payload cwd > 两宿主注入变量 > 当前目录。 */
function cwdOf() {
  return (
    payload.cwd || process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
  )
}

/** 调 CLI：ok=false 表示基础设施异常。 */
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

/** PreToolUse deny（两宿主协议同形）。 */
function deny(reason) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'PreToolUse',
        permissionDecision: 'deny',
        permissionDecisionReason: reason,
      },
    }),
  )
  process.exit(0)
}

/** 放行 + 非阻断提醒。 */
function allowWith(context) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: { hookEventName: 'PreToolUse', additionalContext: context },
    }),
  )
  process.exit(0)
}

/** 从命令文本提取 -m/--message 内容（署名检查输入）。 */
function extractMessage(command) {
  const parts = []
  const re = /(?:-m|--message)(?:\s+|=)("([^"]*)"|'([^']*)'|(\S+))/g
  let match
  while ((match = re.exec(command)) !== null) {
    parts.push(match[2] ?? match[3] ?? match[4] ?? '')
  }
  return parts.join('\n\n')
}

const input = payload.tool_input || {}
const command = typeof input.command === 'string' ? input.command : ''
// 纪律类只在 commit 时把关（push 复查归凭据域，见 security 门禁）
if (!command || !/\bgit\s+commit\b/.test(command)) {
  process.exit(0)
}
const cwd = cwdOf()
const args = ['commit', '--format', 'json', '--only', 'commit-,signature-']
const message = extractMessage(command)
if (message !== '') {
  args.push('--text', message)
}

const result = callCli(args, cwd)
if (!result.ok) {
  log('infra', { cmd: mask(command, 160), reason: mask(result.reason, 300) })
  if (failureMode === 'strict') {
    deny(
      `提交纪律门禁引擎（nexusops-rules CLI）不可用或异常，本次检查未完成；已按 strict 拦截（设 ${FAILURE_ENV}=open 恢复静默放行）`,
    )
  }
  process.exit(0)
}

const findings = result.findings
const red = findings.filter((f) => f.severity === 'ERROR')
const warn = findings.filter((f) => f.severity !== 'ERROR')
log(red.length > 0 ? 'deny' : warn.length > 0 ? 'remind' : 'pass', {
  cmd: mask(command, 160),
  red: red.length,
  warn: warn.length,
  rules: [...red, ...warn].map((f) => f.ruleId),
})
const line = (f) => `- [${f.ruleId}] ${f.file}:${f.line} ${f.message}`
if (red.length > 0) {
  deny(
    `agile-dev 提交纪律门禁：${red.length} 项不满足，禁止提交：\n${red.map(line).join('\n')}\n` +
      `逐条修复后重试提交；规则详情 nexusops-rules explain <规则ID>`,
  )
}
if (warn.length > 0) {
  allowWith(`提交纪律门禁提醒（不拦截）：\n${warn.map(line).join('\n')}`)
}
process.exit(0)
