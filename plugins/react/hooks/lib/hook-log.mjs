// hook-log.mjs —— hook 观测日志库（guardian 为 canonical，其余插件复制件；复制时保持零依赖）。
//
// 职责：项目级 `.claude/logs/hook/` 的 JSONL 追加写——hooks.jsonl 运行流水 + errors.jsonl 异常留痕；
// mask 归一化（落盘前脱敏）、size 轮转（>5MB 原子改名 .1 保留 1 代）、开关与目录重定向。
// 红线：本库任何异常一律静默吞掉（fail-open），调用方 hook 不因日志失败受影响；
// GUARDIAN_LOG=off 全关。日志目录 gitignore，落盘文本一律先 mask（防凭据/路径泄漏）。
import { appendFileSync, mkdirSync, readFileSync, renameSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const ROTATE_BYTES = 5 * 1024 * 1024

// ── mask 归一化（顺序敏感：先剥引号串再匹配路径，否则 sed 's/a/b/g' 会拆出三段假路径致签名虚高）──
const MASK_HEX = /\b[0-9a-fA-F]{8,}\b/g
const MASK_HOST = /\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b/g
const MASK_STR = /'[^']*'|"[^"]*"/g
const MASK_PATH = /(?<![\w])[.~]?[\w.-]*(?:\/[\w.-]+)+\/?|(?:[\w-]+\.[A-Za-z0-9]{1,5})\b/g
const MASK_NUM = /\b\d+(?:\.\d+)?\b/g

/** 归一化文本（hex/host/引号串/路径/数字折叠为占位符 + 空白压缩），cap 截断防日志膨胀。 */
export function mask(text, cap = 500) {
  let t = String(text ?? '')
  t = t.replace(MASK_HEX, '<id>').replace(MASK_HOST, '<host>').replace(MASK_STR, '<s>')
  t = t.replace(MASK_PATH, '<path>').replace(MASK_NUM, '<n>')
  t = t.replace(/\s+/g, ' ').trim()
  return t.length > cap ? `${t.slice(0, cap)}…` : t
}

/** hook 执行根目录：payload cwd > 两宿主注入变量 > 当前目录（与各适配器 cwdOf() 同链）。 */
export function rootDirOf(payload) {
  return (
    payload?.cwd ||
    process.env.CLAUDE_PROJECT_DIR ||
    process.env.ZCODE_PROJECT_DIR ||
    process.cwd()
  )
}

/** 日志根：GUARDIAN_LOG_DIR 覆盖（测试 hermetic / 用户重定向）> 项目根 .claude/logs/hook。 */
export function resolveLogDir(rootDir) {
  const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
  return override || join(rootDir, '.claude', 'logs', 'hook')
}

function logEnabled() {
  return String(process.env.GUARDIAN_LOG || 'on').trim().toLowerCase() !== 'off'
}

/** 本地可读时间 YYYY-MM-DD HH:mm:ss（本地时区；同格式字典序仍可排序）。 */
function formatTs() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return (
    `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}` +
    ` ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
  )
}

function appendJsonl(dir, name, obj) {
  try {
    mkdirSync(dir, { recursive: true })
    const file = join(dir, name)
    try {
      if (statSync(file).size > ROTATE_BYTES) renameSync(file, join(dir, `${name}.1`))
    } catch {
      /* 首写不存在 → 直接追加 */
    }
    appendFileSync(file, `${JSON.stringify({ ts: formatTs(), ...obj })}\n`)
  } catch {
    /* 日志失败不影响 hook（fail-open 红线） */
  }
}

/** 运行流水一行（调用方给 plugin/hook/event/... 摘要字段；禁止塞全文输出）。 */
export function logEvent(rootDir, entry) {
  if (!logEnabled()) return
  appendJsonl(resolveLogDir(rootDir), 'hooks.jsonl', entry)
}

/** 异常留痕一行（fail-open 吞掉的异常在此留痕；测试以 errors.jsonl 增量为元检查目标）。 */
export function logError(rootDir, where, err) {
  if (!logEnabled()) return
  appendJsonl(resolveLogDir(rootDir), 'errors.jsonl', {
    where,
    error: mask(String(err?.stack || err?.message || err), 500),
  })
}

/** 原子读 JSON（不存在/损坏返回 null，调用方自兜底）。 */
export function readJsonAtomic(file) {
  try {
    return JSON.parse(readFileSync(file, 'utf8'))
  } catch {
    return null
  }
}

/** 原子写 JSON（tmp + rename，防并行 hook 写出半个文件）。失败静默。 */
export function writeJsonAtomic(file, obj) {
  try {
    mkdirSync(join(file, '..'), { recursive: true })
    writeFileSync(`${file}.tmp`, JSON.stringify(obj))
    renameSync(`${file}.tmp`, file)
    return true
  } catch {
    return false
  }
}
