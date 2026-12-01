#!/usr/bin/env node
// agile-dev-commit-gate.mjs —— agile-dev 提交纪律门禁的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则实现在 nexusops-plugins CLI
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
  const bin = process.env.NEXUSOPS_RULES_BIN || 'nexusops-plugins'
  const result = spawnSync(bin, args, { cwd, encoding: 'utf8', timeout: 20000 })
  if (result.error) {
    return { ok: false, reason: result.error.message }
  }
  if (result.status !== 0 && result.status !== 1) {
    return { ok: false, reason: result.stderr || `exit ${result.status}` }
  }
  try {
    const parsed = JSON.parse(result.stdout || '{}')
    return { ok: true, findings: Array.isArray(parsed) ? parsed : parsed.findings || [] }
  } catch {
    return {
      ok: false,
      reason: `CLI 输出非 JSON：${(result.stderr || '').split('\n')[0] || '（stderr 空）'}`,
    }
  }
}

/** 带扫描面回退的调用：--source 不被旧版 CLI 识别（非 0/1 退出）时去掉该旗标重试一次，退回暂存扫描面（改造前行为）。 */
function callCliWithSource(args, cwd, worktree) {
  const withSource = worktree ? [...args, '--source', 'worktree'] : args
  const result = callCli(withSource, cwd)
  if (result.ok || !worktree) {
    return result
  }
  const retry = callCli(args, cwd)
  if (retry.ok) {
    log('fallback', {
      cmd: mask(args.join(' '), 120),
      reason: 'CLI 不识别 --source，回退暂存扫描面',
    })
  }
  return retry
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

/**
 * 扫描面判定：复合提交（add 与 commit 同车 / commit 带 -a / -A / --all）时，
 * 提交内容在门禁触发时尚未进暂存区——暂存扫描面会放空，须切工作区扫描面
 * （CLI ≥ 8.2 的 `commit --source worktree`；旧版 CLI 由 callCliWithSource 回退兜底）。
 * 误报方向保守（多扫不漏扫）；-m 本身不命中。
 * @param {string} command - Bash 命令原文。
 * @returns {boolean} 是否需工作区扫描面。
 */
function needsWorktreeScan(command) {
  if (/\bgit\s+(?:-\S+\s+)*add\b/.test(command)) {
    return true
  }
  // 逐段判 commit 旗标（不跨 ; && ||，避免把提交信息里的字样当旗标）
  return command.split(/\n|&&|\|\||;|&/).some((segment) => {
    const commitAt = /\bgit\s+(?:-\S+\s+)*commit\b/.exec(segment)
    if (!commitAt) {
      return false
    }
    return /\s-(?:a|A)(?:m)?\b|--all\b/.test(segment.slice(commitAt.index))
  })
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

const result = callCliWithSource(args, cwd, needsWorktreeScan(command))
if (!result.ok) {
  log('infra', { cmd: mask(command, 160), reason: mask(result.reason, 300) })
  if (failureMode === 'strict') {
    deny(
      `提交规范检查没有跑完：检查工具不可用或出错。已按严格模式拦截；要恢复放行，把 ${FAILURE_ENV} 设为 open。`,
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
    `这次提交被拦下：有 ${red.length} 项不符合团队提交规范。\n${red.map(line).join('\n')}\n` +
      `逐条改完再提交；想看某条规则的说明：nexusops-plugins explain <规则ID>`,
  )
}
if (warn.length > 0) {
  allowWith(`提交规范提醒（不影响提交）：\n${warn.map(line).join('\n')}`)
}
process.exit(0)
