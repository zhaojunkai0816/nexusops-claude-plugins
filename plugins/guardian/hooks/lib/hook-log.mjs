// hook-log.mjs —— hook 观测日志库（guardian 为 canonical，其余插件复制件；复制时保持零依赖）。
//
// 职责：项目级 `.claude/logs/hook/` 的 JSONL 追加写——会话流水 + errors.jsonl 异常留痕；
// 流水按「会话 × hook」分文件（sessions/<session_id>/<plugin>-<hook>.jsonl），每行带 sid 便于跨文件关联；
// mask 归一化（落盘前脱敏）、size 轮转（>5MB 原子改名 .1 保留 1 代）、开关与目录重定向。
// 红线：本库任何异常一律静默吞掉（fail-open），调用方 hook 不因日志失败受影响；
// GUARDIAN_LOG=off 全关。日志目录 gitignore，落盘文本一律先 mask（防凭据/路径泄漏）。
import {
  appendFileSync,
  mkdirSync,
  readFileSync,
  renameSync,
  statSync,
  writeFileSync,
} from 'node:fs'
import { dirname, join } from 'node:path'

const ROTATE_BYTES = 5 * 1024 * 1024

// ── mask 归一化（顺序敏感：先剥引号串再匹配路径，否则 sed 's/a/b/g' 会拆出三段假路径致签名虚高）──
const MASK_HEX = /\b[0-9a-fA-F]{8,}\b/g
const MASK_HOST = /\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b/g
const MASK_STR = /'[^']*'|"[^"]*"/g
const MASK_PATH = /(?<![\w])[.~]?[\w.-]*(?:\/[\w.-]+)+\/?|(?:[\w-]+\.[A-Za-z0-9]{1,5})\b/g
const MASK_NUM = /\b\d+(?:\.\d+)?\b/g

/**
 * 归一化文本（hex/host/引号串/路径/数字折叠为占位符 + 空白压缩），cap 截断防日志膨胀。
 * @param {string|undefined} text - 待归一化原文（nullish 按空串处理）。
 * @param {number} [cap=500] - 截断上限（字符数）。
 * @returns {string} 归一化后文本，超 cap 截断尾加省略号。
 */
export function mask(text, cap = 500) {
  let t = String(text ?? '')
  t = t.replace(MASK_HEX, '<id>').replace(MASK_HOST, '<host>').replace(MASK_STR, '<s>')
  t = t.replace(MASK_PATH, '<path>').replace(MASK_NUM, '<n>')
  t = t.replace(/\s+/g, ' ').trim()
  return t.length > cap ? `${t.slice(0, cap)}…` : t
}

/**
 * hook 执行根目录：payload cwd > 两宿主注入变量 > 当前目录（与各适配器 cwdOf() 同链）。
 * @param {object} payload - hook stdin JSON（Claude Code / ZCode 同形）。
 * @returns {string} 项目根绝对路径。
 */
export function rootDirOf(payload) {
  return (
    payload?.cwd || process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
  )
}

/**
 * 日志根：GUARDIAN_LOG_DIR 覆盖（测试 hermetic / 用户重定向）> 项目根 .claude/logs/hook。
 * @param {string} rootDir - hook 执行根目录（rootDirOf() 结果）。
 * @returns {string} 日志目录绝对路径。
 */
export function resolveLogDir(rootDir) {
  const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
  return override || join(rootDir, '.claude', 'logs', 'hook')
}

function logEnabled() {
  return (
    String(process.env.GUARDIAN_LOG || 'on')
      .trim()
      .toLowerCase() !== 'off'
  )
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
    const file = join(dir, name)
    mkdirSync(dirname(file), { recursive: true })
    try {
      if (statSync(file).size > ROTATE_BYTES) renameSync(file, `${file}.1`)
    } catch {
      /* 首写不存在 → 直接追加 */
    }
    appendFileSync(file, `${JSON.stringify({ ts: formatTs(), ...obj })}\n`)
  } catch {
    /* 日志失败不影响 hook（fail-open 红线） */
  }
}

/**
 * 会话标识（按会话分文件的文件名键）：payload 的 session_id 优先，缺失记 unknown。
 * @param {object} [payload] - hook stdin JSON（Claude Code / ZCode 同形）。
 * @param {object} [entry] - 日志条目（可自带 sid 兜底）。
 * @returns {string} 只含 [A-Za-z0-9-] 的会话标识，最长 64。
 */
function sidOf(payload, entry) {
  const raw = String(payload?.session_id || payload?.sessionId || entry?.sid || '')
    .replace(/[^A-Za-z0-9-]/g, '')
    .slice(0, 64)
  return raw || 'unknown'
}

/** 文件名段归一化（plugin / hook 名只留安全字符）。 */
function filePart(value) {
  const raw = String(value || '')
    .replace(/[^A-Za-z0-9._-]/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 48)
  return raw || 'unknown'
}

/**
 * 会话流水一行（写 sessions/<session_id>/<plugin>-<hook>.jsonl；调用方给摘要字段，禁止塞全文输出）。
 * @param {string} rootDir - hook 执行根目录。
 * @param {object} entry - 摘要字段对象（逐字段原样落 JSONL）。
 * @param {object} [payload] - hook stdin JSON（用于取 session_id；缺失记 unknown）。
 * @returns {void}
 */
export function logEvent(rootDir, entry, payload) {
  if (!logEnabled()) return
  const sid = sidOf(payload, entry)
  const name = `${filePart(entry.plugin)}-${filePart(entry.hook)}.jsonl`
  appendJsonl(resolveLogDir(rootDir), join('sessions', sid, name), { sid, ...entry })
}

/**
 * 异常留痕一行（fail-open 吞掉的异常在此留痕；测试以 errors.jsonl 增量为元检查目标）。
 * @param {string} rootDir - hook 执行根目录。
 * @param {string} where - 异常发生位置标识（适配器/函数名）。
 * @param {Error|string} err - 异常对象或文本（落盘前过 mask）。
 * @param {object} [payload] - hook stdin JSON（用于取 session_id）。
 * @returns {void}
 */
export function logError(rootDir, where, err, payload) {
  if (!logEnabled()) return
  appendJsonl(resolveLogDir(rootDir), 'errors.jsonl', {
    sid: sidOf(payload),
    where,
    error: mask(String(err?.stack || err?.message || err), 500),
  })
}

/**
 * 原子读 JSON（不存在/损坏返回 null，调用方自兜底）。
 * @param {string} file - JSON 文件路径。
 * @returns {object|null} 解析结果；文件缺失或损坏返回 null。
 */
export function readJsonAtomic(file) {
  try {
    return JSON.parse(readFileSync(file, 'utf8'))
  } catch {
    return null
  }
}

/**
 * 原子写 JSON（tmp + rename，防并行 hook 写出半个文件）。失败静默。
 * @param {string} file - 目标文件路径。
 * @param {object} obj - 可 JSON 序列化对象。
 * @returns {boolean} 写成功 true；任何失败 false。
 */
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
