#!/usr/bin/env node
// knowledge-reminder.mjs —— 知识沉淀候选提醒（Stop，Claude Code / ZCode 共用）。
//
// 读 nexusops-observability distill 当天候选文件（全局 ~/.nexusops/observation，NEXUSOPS_OBSERVABILITY_HOME 可覆盖），
// 数属于本项目（cwd 同源）的候选；无路径候选（工具异常率）保留。同一天最多提醒一次
// （提醒状态仍按项目落 .claude/logs/observation，提炼内容变化不再重发）。
// 文件不存在、无本项目候选、今日已提醒或任何异常都静默 exit 0（失败静默红线）。
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

function today() {
  const d = new Date()
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${mm}-${dd}`
}

// stdin JSON 路径归一：反斜杠转正斜杠、去尾斜杠（Windows 兼容红线）。
function normPath(p) {
  return typeof p === 'string' ? p.replace(/\\/g, '/').replace(/\/+$/, '') : ''
}

// 候选行项目归属：`[反复失败] <路径> · …` / `[固化线索] <路径> · …` 带项目 cwd，
// 与当前项目同源（任一为另一的目录前缀，覆盖仓库根/子包两层）才计入；
// 无路径行（工具异常率等）是全局维度保留；payload 缺 cwd 时不过滤（退化原行为，不因异常丢提醒）。
function belongsToProject(line, cwd) {
  if (!cwd) return true
  const m = line.match(/^- \[[^\]]+\] (.+?) · /)
  if (!m) return true
  const p = normPath(m[1])
  return p === cwd || p.startsWith(`${cwd}/`) || cwd.startsWith(`${p}/`)
}

function projectRoot(dir) {
  if (!dir) return process.cwd()
  try {
    const r = spawnSync('git', ['-C', dir, 'rev-parse', '--show-toplevel'], {
      encoding: 'utf8',
      timeout: 2000,
    })
    const top = String(r.stdout || '').trim()
    if (r.status === 0 && top) return top
  } catch {
    // 非 git 仓库 / git 缺失：保持 dir
  }
  return dir
}

function main() {
  const payload = readPayload()
  if (payload.stop_hook_active) return
  const cwd = projectRoot(normPath(payload.cwd) || normPath(process.cwd()))
  const obsDir = process.env.NEXUSOPS_OBSERVABILITY_HOME
    ? normPath(process.env.NEXUSOPS_OBSERVABILITY_HOME)
    : join(homedir(), '.nexusops', 'observation')
  const date = today()
  const candidates = join(obsDir, `distill-${date}.md`)
  if (!existsSync(candidates)) return
  const text = readFileSync(candidates, 'utf8')
  const count = text
    .split('\n')
    .filter((line) => line.startsWith('- ') && belongsToProject(line, cwd)).length
  if (count === 0) return
  const stateDir = join(cwd, '.claude', 'logs', 'observation')
  const stateFile = join(stateDir, '.knowledge-reminder-state')
  try {
    const state = JSON.parse(readFileSync(stateFile, 'utf8'))
    if (state.date === date) return // 同一天最多提醒一次（内容变化不再重发）
  } catch {
    /* 无状态或损坏：继续提醒 */
  }
  try {
    if (!existsSync(stateDir)) mkdirSync(stateDir, { recursive: true })
    writeFileSync(stateFile, JSON.stringify({ date, ts: new Date().toISOString() }))
  } catch {
    /* 状态写失败仍提醒 */
  }
  const textOut =
    `今天有 ${count} 条经验值得记下来。` + `运行 /ainmm:ainmm-self-improving 查看并确认是否入册。`
  // Stop 侧被动提醒用 systemMessage（仅向用户展示，不触发对话续跑）；
  // hookSpecificOutput.additionalContext 在 Stop 会强制唤醒 Claude 再跑一轮。
  process.stdout.write(`${JSON.stringify({ systemMessage: textOut })}\n`)
}

try {
  main()
} catch {
  /* hook 红线：任何失败静默退出 */
}
process.exit(0)
