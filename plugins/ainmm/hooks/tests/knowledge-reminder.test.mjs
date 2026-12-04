// knowledge-reminder.test.mjs —— 知识沉淀候选提醒测试（全局候选文件、项目归属过滤、同日一次去重、静默兜底）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

const SCRIPT = new URL('../scripts/knowledge-reminder.mjs', import.meta.url).pathname
const roots = []
after(() => {
  for (const root of roots) rmSync(root, { recursive: true, force: true })
})

/** 建一个临时项目根并返回路径（观测目录按需在 writeDistill 时创建）。 */
function mkProject() {
  const root = mkdtempSync(join(tmpdir(), 'knowledge-reminder-'))
  roots.push(root)
  return root
}

function today() {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

/** 临时项目对应的全局观测目录（NEXUSOPS_OBSERVABILITY_HOME 隔离）。 */
function globalFor(root) {
  return join(root, 'obs-global')
}

/** 全局观测目录的当日 distill 文件路径。 */
function distillPath(root) {
  const dir = globalFor(root)
  mkdirSync(dir, { recursive: true })
  return join(dir, `distill-${today()}.md`)
}

function writeDistill(root, lines) {
  writeFileSync(distillPath(root), `${lines.join('\n')}\n`)
}

/** 以 cwd=root 跑脚本（payload.cwd 决定项目归属，NEXUSOPS_OBSERVABILITY_HOME 决定读哪个全局候选文件）。 */
function run(root, cwd = root, extra = {}) {
  return spawnSync(process.execPath, [SCRIPT], {
    input: JSON.stringify({ hook_event_name: 'Stop', session_id: 'sid', cwd, ...extra }),
    encoding: 'utf8',
    env: { ...process.env, NEXUSOPS_OBSERVABILITY_HOME: globalFor(root) },
  })
}

test('只数当前项目的候选，其他路径候选不计入', () => {
  const root = mkProject()
  writeDistill(root, [
    `- [固化线索] /tmp/knowledge-reminder-other · \`cd /tmp/other && lint\` ×7 次 / 3 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
    `- [固化线索] ${root} · \`git status --short\` ×6 次 / 2 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
    '- [工具异常率] `mcp__x` err 4/5——使用姿势或环境异常候选',
  ])
  const r = run(root)
  const out = JSON.parse(r.stdout)
  ok(out.systemMessage.includes('2 条经验'), '本项目 + 无路径维度 = 2 条')
  strictEqual(
    out.hookSpecificOutput,
    undefined,
    'Stop 被动提醒不输出 additionalContext，避免强制续跑',
  )
})

test('stop_hook_active 为 true 时直接静默（防循环）', () => {
  const root = mkProject()
  writeDistill(root, [`- [反复失败] ${root} · \`lint\` ×3`])
  const r = run(root, root, { stop_hook_active: true })
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '')
})

test('当前项目无候选则静默', () => {
  const root = mkProject()
  writeDistill(root, [
    `- [固化线索] /tmp/knowledge-reminder-other · \`cmd\` ×7 次 / 3 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
  ])
  const r = run(root)
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '', '别家用例路径的候选不应在本项目提醒')
})

test('仓库根/子包同源候选双向计入', () => {
  // 当前项目是候选路径的父目录（候选发生在子包）
  const root = mkProject()
  writeDistill(root, [`- [反复失败] ${root}/cli · \`lint\` ×3（最近 11-21）——环境/前置问题候选`])
  ok(JSON.parse(run(root).stdout).systemMessage.includes('1 条经验'), '父目录视角计入子包候选')
  // 当前项目是候选路径的子目录（候选发生在仓库根）：distill 落在子目录 cwd 的观测目录
  const root2 = mkProject()
  const sub = join(root2, 'cli')
  writeDistill(sub, [`- [反复失败] ${root2} · \`lint\` ×3（最近 11-21）——环境/前置问题候选`])
  ok(
    JSON.parse(run(sub, sub).stdout).systemMessage.includes('1 条经验'),
    '子目录视角计入仓库根候选',
  )
})

test('同一天最多提醒一次（内容变化不再重发）', () => {
  const root = mkProject()
  writeDistill(root, [`- [反复失败] ${root} · \`lint\` ×3`])
  ok(JSON.parse(run(root).stdout).systemMessage.includes('1 条经验'))
  writeDistill(root, [
    `- [反复失败] ${root} · \`lint\` ×3`,
    `- [固化线索] ${root} · \`git status\` ×6`,
  ])
  strictEqual(run(root).stdout, '', '同日提炼内容变化不应重发')
})

test('payload 缺 cwd 时不崩（退化为进程 cwd，无候选则静默）', () => {
  const root = mkProject()
  writeDistill(root, [`- [固化线索] ${root} · \`cmd\` ×7 次 / 3 会话——固化 hook/skill 候选`])
  const r = run(root, '')
  strictEqual(r.status, 0, '缺 cwd 退化为进程 cwd，读取不到本项目候选即静默，不抛错')
})

test('无候选文件静默', () => {
  const root = mkProject()
  const r = run(root)
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '')
})
