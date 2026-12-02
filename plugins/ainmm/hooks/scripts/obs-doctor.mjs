#!/usr/bin/env node
// obs-doctor.mjs —— 观测依赖就绪探测（SessionStart，Claude Code / ZCode 共用）。
//
// 只查 `nexusops-observability` 是否可用：可用静默；缺失时注入一次安装提示（24h 节流，不阻塞会话）。
// 任何异常静默 exit 0（失败静默红线）。
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { spawnSync } from 'node:child_process'

/** 提示节流（毫秒）：同一项目 24h 内只提示一次。 */
const THROTTLE_MS = 24 * 3600 * 1000

/**
 * 读 stdin 的 hook 载荷。
 * @returns 载荷对象；解析失败返回空对象。
 */
function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

/**
 * 沿目录上溯到 git 仓库根；非 git 仓 / git 缺失回退原路径。
 * @param dir 起始目录。
 * @returns 项目根。
 */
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

/**
 * 观测总开关是否关闭。
 * @returns 关闭返回 true。
 */
function disabled() {
  const raw =
    process.env.CLAUDE_PLUGIN_OPTION_AINMM_OBS_ENABLED !== undefined &&
    process.env.CLAUDE_PLUGIN_OPTION_AINMM_OBS_ENABLED !== ''
      ? process.env.CLAUDE_PLUGIN_OPTION_AINMM_OBS_ENABLED
      : process.env.AINMM_OBS_ENABLED
  return raw !== undefined && raw !== '' && raw.toLowerCase() === 'false'
}

function main() {
  if (disabled()) return
  const payload = readPayload()
  const root = projectRoot(String(payload.cwd || process.cwd()))
  const bin =
    String(process.env.NEXUSOPS_OBSERVABILITY_BIN || '').trim() || 'nexusops-observability'
  const probe = spawnSync(bin, ['--version'], {
    encoding: 'utf8',
    timeout: 2000,
    shell: process.platform === 'win32',
  })
  if (!probe.error && probe.status === 0) return
  const state = join(root, '.claude', 'logs', 'hook', 'state', 'obs-cli.json')
  try {
    const parsed = JSON.parse(readFileSync(state, 'utf8'))
    if (Date.now() - Date.parse(parsed.at) < THROTTLE_MS) return
  } catch {
    // 无状态或损坏：继续提示
  }
  try {
    if (!existsSync(dirname(state))) mkdirSync(dirname(state), { recursive: true })
    writeFileSync(state, JSON.stringify({ at: new Date().toISOString() }))
  } catch {
    // 状态写失败仍提示
  }
  process.stdout.write(
    `${JSON.stringify({
      hookSpecificOutput: {
        hookEventName: payload.hook_event_name || 'SessionStart',
        additionalContext:
          '观测数据暂不采集：缺少 nexusops-observability。安装后重启会话自动恢复：npm i -g @nexusops/plugins-observability（团队私有源）。',
      },
    })}\n`,
  )
}

try {
  main()
} catch {
  /* hook 红线：任何失败静默退出 */
}
process.exit(0)
