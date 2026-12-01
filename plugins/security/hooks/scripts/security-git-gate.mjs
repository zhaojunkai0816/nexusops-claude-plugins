#!/usr/bin/env node
// security-git-gate.mjs —— security Git 门禁的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则实现在 nexusops-plugins CLI：
// - 凭据：`commit [--push] --format json --only security-credential-`（单一提交守卫命令按前缀取凭据域）；
// - 推送策略：`push --command "<git push …>" --format json`（受保护分支 push-protected-branch）。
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
  logEvent(rootDirOf(payload), { plugin: 'security', hook: 'git-gate', action, ...extra }, payload)
}

/** hook 执行目录：payload cwd > 两宿主注入变量 > 当前目录。 */
function cwdOf() {
  return (
    payload.cwd || process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
  )
}

/** 调 CLI：ok=false 表示基础设施异常。`--source` 为旧版 CLI 不识别时回退缺省扫描面重试一次。 */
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

/**
 * 扫描面判定：复合提交（add 与 commit 同车 / commit 带 -a / -A / --all）时，
 * 提交内容在门禁触发时尚未进暂存区——暂存扫描面会放空，须切工作区扫描面
 * （CLI ≥ 8.2 的 `commit --source worktree`；旧版 CLI 由 callCli 回退兜底）。
 *
 * 误报方向是保守的：把「只改消息文案里恰含 -A」当成复合提交只是多扫工作区，
 * 不会漏扫；-m 本身（无 a/A）不命中。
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
if (!command) {
  process.exit(0)
}
// 命令段内识别 commit / push（不跨 ; && || 匹配，避免把提交信息里的字样当命令）
const hasCommit = /\bgit\b[^\n;&|]*\bcommit\b/.test(command)
const hasPush = /\bgit\b[^\n;&|]*\bpush\b/.test(command)
if (!hasCommit && !hasPush) {
  process.exit(0)
}
const scope = hasCommit && hasPush ? 'commit+push' : hasPush ? 'push' : 'commit'
const cwd = cwdOf()

/** 本次要跑的 CLI 调用（push 追加受保护分支策略；两类检查独立成域）。 */
const worktree = needsWorktreeScan(command)
const calls = []
if (hasCommit) {
  const commitArgs = ['commit', '--format', 'json', '--only', 'security-credential-']
  const message = extractMessage(command)
  if (message !== '') {
    commitArgs.push('--text', message)
  }
  calls.push({ args: commitArgs, sourceSwitchable: true })
}
if (hasPush) {
  calls.push({
    args: ['commit', '--push', '--format', 'json', '--only', 'security-credential-'],
    sourceSwitchable: false,
  })
  calls.push({ args: ['push', '--command', command, '--format', 'json'], sourceSwitchable: false })
}

const allFindings = []
for (const call of calls) {
  const result = call.sourceSwitchable
    ? callCliWithSource(call.args, cwd, worktree)
    : callCli(call.args, cwd)
  if (result.ok) {
    allFindings.push(...result.findings)
    continue
  }
  log('infra', { cmd: mask(command, 160), reason: mask(result.reason, 300) })
  if (failureMode === 'strict') {
    deny(
      `安全检查没有跑完：检查工具不可用或出错。已按严格模式拦截；要恢复放行，把 ${FAILURE_ENV} 设为 open。`,
    )
  }
  // open：该域未完成检查，继续用其余成功域的命中兜底（如旧版 CLI 无 push 子命令时凭据扫描仍生效）
}

// commit+push 复合命令可能对同一凭据重复上报，按规则 + 位置 + 文案去重
const findings = [
  ...new Map(allFindings.map((f) => [`${f.ruleId}|${f.file}|${f.line}|${f.message}`, f])).values(),
]
const red = findings.filter((f) => f.severity === 'ERROR')
const warn = findings.filter((f) => f.severity !== 'ERROR')
log(red.length > 0 ? 'deny' : warn.length > 0 ? 'remind' : 'pass', {
  cmd: mask(command, 160),
  red: red.length,
  warn: warn.length,
  rules: [...red, ...warn].map((f) => f.ruleId),
})
if (red.length > 0) {
  const lines = red.map((f) => `- [${f.ruleId}] ${f.file}:${f.line} ${f.message}`).join('\n')
  const pushHits = red.filter((f) => f.ruleId === 'push-protected-branch')
  const credentialHits = red.filter((f) => f.ruleId !== 'push-protected-branch')
  const summary = []
  if (pushHits.length > 0) summary.push('目标分支受保护')
  if (credentialHits.length > 0) summary.push(`检测到 ${credentialHits.length} 处疑似真实凭据`)
  const fixes = []
  if (pushHits.length > 0) fixes.push('受保护分支改走合并请求')
  if (credentialHits.length > 0)
    fixes.push('移除真实凭据改从 project.local.yaml / 环境变量注入，已入库历史另行轮换')
  const action = scope === 'push' ? '推送' : scope === 'commit+push' ? '提交和推送' : '提交'
  deny(
    `这次${action}被拦下：${summary.join('；')}。\n${lines}\n` +
      `修复：${fixes.join('；')}。想看某条规则的说明：nexusops-plugins explain <规则ID>。`,
  )
}
if (warn.length > 0) {
  allowWith(
    `提交规范提醒（不影响提交）：\n${warn.map((f) => `- [${f.ruleId}] ${f.file}:${f.line} ${f.message}`).join('\n')}`,
  )
}
process.exit(0)
