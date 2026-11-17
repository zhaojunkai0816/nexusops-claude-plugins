#!/usr/bin/env node
// security-git-gate.mjs —— security 凭据门禁的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则实现在 nexusops-rules CLI
// （`commit --format json --only sec-cred-`，单一提交守卫命令按前缀只取凭据域）；
// 本文件只做 stdin 解析、git 命令识别、CLI 调用与 deny 协议映射。
// CLI 缺失/异常按 SECURITY_GIT_GATE_FAILURE_MODE（open 默认静默 / strict deny）。
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { logEvent, mask, rootDirOf } from '../lib/hook-log.mjs'

const FAILURE_ENV = 'SECURITY_GIT_GATE_FAILURE_MODE'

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
  logEvent(rootDirOf(payload), { plugin: 'security', hook: 'git-gate', action, ...extra })
}

/** hook 执行目录：payload cwd > 两宿主注入变量 > 当前目录。 */
function cwdOf() {
  return (
    payload.cwd ||
    process.env.CLAUDE_PROJECT_DIR ||
    process.env.ZCODE_PROJECT_DIR ||
    process.cwd()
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
    JSON.stringify({ hookSpecificOutput: { hookEventName: 'PreToolUse', additionalContext: context } }),
  )
  process.exit(0)
}

/** 从命令文本提取 -m/--message 内容（模型提交场景的署名检查输入）。 */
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
if (!command || !/\bgit\s+(commit|push)\b/.test(command)) {
  process.exit(0)
}
const scope = /\bgit\s+commit\b/.test(command) ? 'commit' : 'push'
const cwd = cwdOf()
const args =
  scope === 'push'
    ? ['commit', '--push', '--format', 'json', '--only', 'sec-cred-']
    : ['commit', '--format', 'json', '--only', 'sec-cred-']
const message = scope === 'commit' ? extractMessage(command) : ''
if (message !== '') {
  args.push('--text', message)
}

const result = callCli(args, cwd)
if (!result.ok) {
  log('infra', { cmd: mask(command, 160), reason: mask(result.reason, 300) })
  if (failureMode === 'strict') {
    deny(
      `security 凭据门禁引擎（nexusops-rules CLI）不可用或异常，本次检查未完成；已按 strict 拦截（设 ${FAILURE_ENV}=open 恢复静默放行）`,
    )
  }
  process.exit(0)
}

const findings = result.findings
const red = findings.filter((f) => f.severity === 'B')
const warn = findings.filter((f) => f.severity !== 'B')
log(red.length > 0 ? 'deny' : warn.length > 0 ? 'remind' : 'pass', {
  cmd: mask(command, 160), red: red.length, warn: warn.length, rules: [...red, ...warn].map((f) => f.ruleId),
})
if (red.length > 0) {
  const lines = red.map((f) => `- [${f.ruleId}] ${f.file}:${f.line} ${f.message}`).join('\n')
  deny(
    `security 凭据门禁：${scope} 内容命中 ${red.length} 处确定性高危凭据，禁止提交：\n${lines}\n` +
      '修复：移除真实凭据，改从 project.local / 环境变量注入；已入库历史另行轮换泄露的密钥。',
  )
}
if (warn.length > 0) {
  allowWith(warn.map((f) => `- [${f.ruleId}] ${f.file}:${f.line} ${f.message}`).join('\n'))
}
process.exit(0)
