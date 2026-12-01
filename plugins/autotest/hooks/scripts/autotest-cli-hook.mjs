#!/usr/bin/env node
// autotest-cli-hook.mjs —— autotest lint 的 CLI 适配器（Claude Code / ZCode 共用）。
//
// 职责边界：宿主协议 ↔ 中立 CLI 的互译。规则由项目 project.yaml 的 nexusops.preset 提供（CLI 自动加载）；
// （`lint --format json`）；本文件只做 stdin 解析、CLI 调用、
// 与输出协议映射。CLI 缺失/异常按 <栈大写>_LINT_FAILURE_MODE（open 默认静默 / strict 拦截，
// 如 PYTEST_LINT_FAILURE_MODE / PLAYWRIGHT_LINT_FAILURE_MODE，与根 PREREQUISITES.md 命名约定一致）。
// 用法：node autotest-cli-hook.mjs post|stop [stack]（由 hooks 启动器调用；栈缺省 pytest）。
import { spawnSync } from 'node:child_process'
import { existsSync, readFileSync, statSync, unlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { logError, logEvent, mask, rootDirOf } from '../lib/hook-log.mjs'

/** 适配器支持的栈名单（与 hooks.json 装配一一对应）。 */
const SUPPORTED_STACKS = new Set(['pytest', 'playwright'])
const STACK = SUPPORTED_STACKS.has(process.argv[3]) ? process.argv[3] : 'pytest'
const STACK_LABEL = STACK === 'playwright' ? 'Playwright' : 'Pytest'
const FAILURE_ENV = `${STACK.toUpperCase()}_LINT_FAILURE_MODE`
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
const failureMode = (process.env[FAILURE_ENV] || 'open').trim().toLowerCase()

/** 观测留痕：决策点写项目 .claude/logs/hook/sessions/<session_id>.jsonl（GUARDIAN_LOG=off / 写失败静默）。 */
function log(action, extra = {}) {
  logEvent(
    rootDirOf(payload),
    {
      plugin: 'autotest',
      hook: `lint-${MODE}`,
      stack: STACK,
      action,
      ...extra,
    },
    payload,
  )
}

/** hook 执行目录：payload cwd > 两宿主注入变量 > 当前目录。 */
function cwdOf() {
  return (
    payload.cwd || process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
  )
}

// ── 测试伴随提醒（W，会话内一次，不阻塞；仅 pytest 栈）──────────────────
// 实现文件落盘而本会话始终未动测试文件 → 提醒补对应测试（TDD 红绿证据纪律的 L1 投影）。
// playwright 栈不启用：e2e spec 针对外部应用，实现/测试伴随关系不成立。
// 标记文件按 session_id 键控（12h TTL），避免会话内每次 Edit 刷屏；无 session_id 时跳过。
const COMPANION_ENABLED = STACK === 'pytest'
const TEST_FILE_RE = /(^|\/)(tests?|e2e)\/|(^|\/)test_[^/]*\.py$|_test\.py$|(^|\/)conftest\.py$/
const IMPL_FILE_RE = /\.py$/
const NON_IMPL_RE = /(^|\/)(\.venv|venv|__pycache__|build|dist|migrations)\//

/** 返回本次 PostToolUse 要追加的伴随提醒文本（无提醒返回空串）；只写临时标记，不改工作区。 */
function companionHint(file) {
  if (!COMPANION_ENABLED) {
    return ''
  }
  const f = String(file).replaceAll('\\', '/')
  const sid = String(payload.session_id || payload.sessionId || '').replace(/[^A-Za-z0-9-]/g, '')
  if (!sid) {
    return ''
  }
  const base = join(tmpdir(), `nexusops-test-companion-${STACK}-${sid}`)
  const testsFlag = `${base}.tests`
  const remindFlag = `${base}.reminded`
  const fresh = (p) => {
    try {
      return Date.now() - statSync(p).mtimeMs < 12 * 60 * 60 * 1000
    } catch {
      return false
    }
  }
  for (const p of [testsFlag, remindFlag]) {
    if (existsSync(p) && !fresh(p)) {
      try {
        unlinkSync(p)
      } catch (err) {
        logError(rootDirOf(payload), 'pytest companionHint', err, payload)
      }
    }
  }
  if (TEST_FILE_RE.test(f)) {
    try {
      writeFileSync(testsFlag, '')
    } catch (err) {
      logError(rootDirOf(payload), 'pytest companionHint', err, payload)
    }
    return ''
  }
  if (!IMPL_FILE_RE.test(f) || NON_IMPL_RE.test(f) || fresh(testsFlag) || fresh(remindFlag)) {
    return ''
  }
  try {
    writeFileSync(remindFlag, '')
  } catch (err) {
    logError(rootDirOf(payload), 'pytest companionHint', err, payload)
  }
  return '提醒：这次改了实现代码，还没有对应的测试。建议先补测试再继续（先看到失败，再让它通过）；纯配置/文档改动可忽略。'
}

/** 调 CLI：ok=false 表示基础设施异常（缺失/超时/输出损坏）。 */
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
    return { ok: false, reason: 'CLI 输出非 JSON' }
  }
}

/** 统计红线/提醒与命中规则。 */
function counts(findings) {
  const red = findings.filter((f) => f.severity === 'ERROR').length
  return { red, warn: findings.length - red, ids: [...new Set(findings.map((f) => f.ruleId))] }
}

/** 报告截断条数：官方 additionalContext 10k 字符上限，超出会被落文件 + 2000 字预览替代，Claude 读不到全量。 */
const REPORT_MAX = 20

/** 命中清单文本（file:line: [规则 ID] 提示）；超 REPORT_MAX 条截断并给全量查看指引。 */
function reportLines(findings) {
  const shown = findings.slice(0, REPORT_MAX)
  const lines = shown.map((f) => `${f.file}:${f.line}: [${f.ruleId}] ${f.message}`)
  const rest = findings.length - shown.length
  if (rest > 0) {
    lines.push(`（其余 ${rest} 条略，跑 nexusops-plugins lint --changed 看全量）`)
  }
  return lines.join('\n')
}

/** PostToolUse 基础设施异常出口：open 静默；strict 按宿主语义拦截。 */
function infraPost() {
  if (failureMode !== 'strict') {
    return 0
  }
  const msg = `${STACK_LABEL} 代码检查没有跑完：检查工具不可用或出错`
  if (isZcode) {
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: {
          hookEventName: 'PostToolUse',
          additionalContext: `${msg}。要恢复静默放行，把 ${FAILURE_ENV} 设为 open。`,
        },
      }),
    )
    return 0
  }
  process.stderr.write(`${msg}；已按严格模式拦截。要恢复放行，把 ${FAILURE_ENV} 设为 open。\n`)
  return 2
}

if (MODE === 'post') {
  const input = payload.tool_input || {}
  const file = input.file_path || input.path || input.file || ''
  if (!file) {
    process.exit(0)
  }
  const cwd = cwdOf()
  const result = callCli(['lint', '--format', 'json', String(file)], cwd)
  if (!result.ok) {
    log('infra', { file: mask(file, 120), reason: mask(result.reason, 300) })
    process.exit(infraPost())
  }
  const findings = result.findings
  const { red, warn, ids } = counts(findings)
  const hint = companionHint(file)
  log(findings.length === 0 ? 'pass' : red > 0 ? 'red' : 'warn', {
    file: mask(file, 120),
    red,
    warn,
    rules: ids,
  })
  if (findings.length === 0) {
    if (hint) {
      process.stdout.write(
        JSON.stringify({
          hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: hint },
        }),
      )
    }
    process.exit(0)
  }
  const report = reportLines(findings)
  const header = red
    ? `${STACK_LABEL} 检查发现 ${red} 个必须修复的问题：\n`
    : `${STACK_LABEL} 检查发现 ${warn} 条建议修复的提示：\n`
  const body = hint && red === 0 ? `${header}${report}\n${hint}` : header + report
  if (isZcode) {
    process.stdout.write(
      JSON.stringify({
        hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: body },
      }),
    )
    process.exit(0)
  }
  if (red > 0) {
    process.stderr.write(header + report)
    process.exit(2)
  }
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: body },
    }),
  )
  process.exit(0)
}

// Stop：轮次收尾只拦 B 红线——W 提醒在 PostToolUse 已对改动文件报过，Stop 不再对
// 工作区未提交改动重复复读（文件长期 dirty 时 W 会每轮刷屏）。
const cwd = cwdOf()
if (payload.stop_hook_active) {
  process.exit(0)
}
const result = callCli(['lint', '--changed', '--format', 'json'], cwd)
if (!result.ok) {
  log('infra', { reason: mask(result.reason, 300) })
  process.exit(0)
}
const findings = result.findings
const { red, warn, ids } = counts(findings)
log(red > 0 ? 'block' : 'pass', { red, warn, rules: ids })
if (red > 0) {
  process.stdout.write(
    JSON.stringify({
      decision: 'block',
      reason: `${STACK_LABEL} 收尾检查：还有 ${red} 个必须修复的问题没改，改完再结束本轮（改完会自动复查）：\n${reportLines(findings)}`,
    }),
  )
  process.exit(0)
}
process.exit(0)
