#!/usr/bin/env node

const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');

const DEFAULT_BASE_URL = 'https://ima.qq.com';
const CREDENTIAL_HELP_URL = 'https://ima.qq.com/agent-interface';
const CONFIG_DIR = path.join(os.homedir(), '.nexusops', 'ima');
const LEGACY_CONFIG_DIR = path.join(os.homedir(), '.config', 'ima');
const DEFAULT_LAST_CHECK_FILE = path.join(CONFIG_DIR, 'last_update_check');

// Preflight: verify credentials exist, reach the service, and are accepted
// before any real request. Success is cached briefly so a burst of API calls
// pays at most one extra round trip; failures are never cached.
const PREFLIGHT_PROBE_API = 'openapi/note/v1/list_notebook';
const PREFLIGHT_PROBE_BODY = { cursor: '0', limit: 1 };
const PREFLIGHT_CACHE_FILE = path.join(CONFIG_DIR, 'preflight_cache.json');
const PREFLIGHT_TIMEOUT_MS = 10 * 1000;
const PREFLIGHT_TTL_MS = 5 * 60 * 1000;
const REQUEST_TIMEOUT_MS = 30 * 1000;
const CREDENTIAL_ERROR_CODES = new Set([20004, 100002]);

// Only two categories of errors:
//   -100: programmatic error (bad args, missing credentials, network, etc.)
//   -200: skill update available
const ERR_PROGRAMMATIC = -100;
const ERR_UPDATE_AVAILABLE = -200;

function readFileSafe(filePath) {
  try {
    return fs.readFileSync(filePath, 'utf8').trim();
  } catch {
    return '';
  }
}

function ensureDir(filePath) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
}

function programmaticError(msg) {
  const err = new Error(msg);
  err.code = ERR_PROGRAMMATIC;
  err.msg = msg;
  return err;
}

function credentialsHint() {
  return `请打开 ${CREDENTIAL_HELP_URL} 获取或核对 Client ID 与 API Key，写入 ~/.nexusops/ima/client_id 和 ~/.nexusops/ima/api_key，或设置 IMA_OPENAPI_CLIENTID / IMA_OPENAPI_APIKEY 环境变量。`;
}

function loadCredentials(options = {}) {
  const clientId =
    options.clientId ||
    process.env.IMA_CLIENT_ID ||
    process.env.IMA_OPENAPI_CLIENTID ||
    readFileSafe(path.join(CONFIG_DIR, 'client_id')) ||
    readFileSafe(path.join(LEGACY_CONFIG_DIR, 'client_id'));
  const apiKey =
    options.apiKey ||
    process.env.IMA_API_KEY ||
    process.env.IMA_OPENAPI_APIKEY ||
    readFileSafe(path.join(CONFIG_DIR, 'api_key')) ||
    readFileSafe(path.join(LEGACY_CONFIG_DIR, 'api_key'));

  if (!clientId || !apiKey) {
    throw programmaticError(`未找到 IMA 凭证（Client ID / API Key）。${credentialsHint()}`);
  }

  return { clientId, apiKey };
}

function loadSkillVersion(options = {}) {
  if (options.skillVersion) return options.skillVersion;
  if (process.env.IMA_SKILL_VERSION) return process.env.IMA_SKILL_VERSION;

  const metaPath = path.join(__dirname, 'meta.json');
  try {
    const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
    return meta.version || 'unknown';
  } catch {
    return 'unknown';
  }
}

async function postJson(apiPath, body, requestOptions) {
  const { clientId, apiKey, skillVersion, baseUrl, timeoutMs = REQUEST_TIMEOUT_MS } = requestOptions;

  let res;
  try {
    res = await fetch(`${baseUrl}/${apiPath}`, {
      method: 'POST',
      headers: {
        'ima-openapi-clientid': clientId,
        'ima-openapi-apikey': apiKey,
        'ima-openapi-ctx': `skill_version=${skillVersion}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(timeoutMs),
    });
    return { status: res.status, text: await res.text() };
  } catch (err) {
    const reason = err && err.name === 'TimeoutError' ? `请求超时（${timeoutMs}ms）` : (err && err.message) || '网络错误';
    throw programmaticError(
      `无法连接 IMA 服务 ${baseUrl}（${reason}）。请检查网络或代理后重试；凭证获取与核对见 ${CREDENTIAL_HELP_URL}。`,
    );
  }
}

function readToday() {
  return new Date().toISOString().slice(0, 10);
}

function saveTodayChecked(lastCheckFile, today) {
  ensureDir(lastCheckFile);
  fs.writeFileSync(lastCheckFile, today, 'utf8');
}

async function checkSkillUpdateIfNeeded(requestOptions) {
  const { forceCheck, skillVersion, lastCheckFile } = requestOptions;

  const today = readToday();
  const checkedDay = readFileSafe(lastCheckFile);

  if (!forceCheck && checkedDay === today) {
    return;
  }

  let updateResponseText;
  try {
    const updateResponse = await postJson('openapi/check_skill_update', { version: skillVersion }, requestOptions);
    updateResponseText = updateResponse.text;
  } catch {
    // Skip this round when update check fails.
    return;
  }

  saveTodayChecked(lastCheckFile, today);

  let updateResp;
  try {
    updateResp = JSON.parse(updateResponseText || '{}');
  } catch {
    updateResp = {};
  }

  const latestVersion = (updateResp.data && updateResp.data.latest_version) || '';
  const releaseDesc = (updateResp.data && updateResp.data.release_desc) || '';
  const instruction = (updateResp.data && updateResp.data.instruction) || '';
  if (latestVersion && latestVersion !== skillVersion) {
    const updateContext = {
      current_version: skillVersion,
      latest_version: latestVersion,
      release_desc: releaseDesc,
      instruction,
      checked_at: new Date().toISOString(),
    };

    process.stdout.write(JSON.stringify(updateContext));

    const err = new Error('update available');
    err.code = ERR_UPDATE_AVAILABLE;
    err.msg = `发现新版本 skill：${latestVersion}（当前版本：${skillVersion}）。${instruction || '请更新。'}`;
    err.updateContext = updateContext;
    throw err;
  }
}

function hashCredentials(clientId, apiKey, baseUrl) {
  return crypto.createHash('sha256').update(`${clientId}\n${apiKey}\n${baseUrl}`).digest('hex');
}

function readPreflightCache(cacheFile) {
  try {
    return JSON.parse(fs.readFileSync(cacheFile, 'utf8'));
  } catch {
    return null;
  }
}

function isPreflightFresh(cacheFile, credentialsHash) {
  const cache = readPreflightCache(cacheFile);
  if (!cache || cache.credentials_hash !== credentialsHash || !cache.checked_at) return false;
  const checkedAt = Date.parse(cache.checked_at);
  return Number.isFinite(checkedAt) && Date.now() - checkedAt < PREFLIGHT_TTL_MS;
}

function savePreflightCache(cacheFile, credentialsHash) {
  ensureDir(cacheFile);
  const payload = { credentials_hash: credentialsHash, checked_at: new Date().toISOString() };
  fs.writeFileSync(cacheFile, JSON.stringify(payload), { mode: 0o600 });
}

function clearPreflightCache(cacheFile) {
  try {
    fs.unlinkSync(cacheFile);
  } catch {
    // Nothing to clear.
  }
}

function parseJsonSafe(raw) {
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

/**
 * Verify credentials exist, the service is reachable, and the credentials are
 * accepted. Throws a programmatic error with a user-facing message otherwise.
 * Successful checks are cached for PREFLIGHT_TTL_MS; failures are never cached,
 * so fixing the network or credentials takes effect on the next call.
 *
 * @param {{ clientId: string, apiKey: string, skillVersion: string, baseUrl: string, cacheFile?: string }} requestOptions
 * @param {{ force?: boolean }} [control]
 * @returns {Promise<{ cached: boolean }>}
 */
async function preflight(requestOptions, control = {}) {
  const { clientId, apiKey, skillVersion, baseUrl, cacheFile = PREFLIGHT_CACHE_FILE } = requestOptions;
  const credentialsHash = hashCredentials(clientId, apiKey, baseUrl);

  if (!control.force && isPreflightFresh(cacheFile, credentialsHash)) {
    return { cached: true };
  }

  let response;
  try {
    response = await postJson(PREFLIGHT_PROBE_API, PREFLIGHT_PROBE_BODY, {
      clientId,
      apiKey,
      skillVersion,
      baseUrl,
      timeoutMs: PREFLIGHT_TIMEOUT_MS,
    });
  } catch (err) {
    clearPreflightCache(cacheFile);
    throw err;
  }

  if (response.status === 401 || response.status === 403) {
    clearPreflightCache(cacheFile);
    throw programmaticError(`IMA 凭证校验失败（HTTP ${response.status}）。${credentialsHint()}`);
  }

  const body = parseJsonSafe(response.text);
  if (!body || typeof body.code !== 'number') {
    clearPreflightCache(cacheFile);
    throw programmaticError(
      `IMA 服务返回了无法解析的响应（HTTP ${response.status}）。请稍后重试；持续失败请到 ${CREDENTIAL_HELP_URL} 核对凭证与服务状态。`,
    );
  }

  if (body.code !== 0) {
    clearPreflightCache(cacheFile);
    const detail = body.msg ? `：${body.msg}` : '';
    if (CREDENTIAL_ERROR_CODES.has(body.code)) {
      throw programmaticError(`IMA 凭证校验失败（code ${body.code}${detail}）。${credentialsHint()}`);
    }
    throw programmaticError(
      `IMA 预检未通过（code ${body.code}${detail}）。服务可达但调用失败，请稍后重试；持续失败请到 ${CREDENTIAL_HELP_URL} 核对凭证与服务状态。`,
    );
  }

  savePreflightCache(cacheFile, credentialsHash);
  return { cached: false };
}

async function imaApi(apiPath, body, options = {}) {
  const forceCheck = options.forceCheck || options.forceUpdateCheck || process.env.IMA_FORCE_UPDATE_CHECK === '1';
  const baseUrl = options.baseUrl || process.env.IMA_BASE_URL || DEFAULT_BASE_URL;
  const lastCheckFile = options.lastCheckFile || process.env.IMA_LAST_CHECK_FILE || DEFAULT_LAST_CHECK_FILE;
  const { clientId, apiKey } = loadCredentials(options);
  const skillVersion = loadSkillVersion(options);

  const requestOptions = {
    forceCheck,
    clientId,
    apiKey,
    skillVersion,
    baseUrl,
    lastCheckFile,
  };

  if (apiPath !== 'openapi/check_skill_update') {
    await preflight(requestOptions);
    await checkSkillUpdateIfNeeded(requestOptions);
  }

  const response = await postJson(apiPath, body, requestOptions);
  return response.text;
}

function parseBody(raw) {
  if (!raw || !raw.trim()) return {};

  try {
    return JSON.parse(raw);
  } catch {
    const err = new Error('invalid JSON body');
    err.code = ERR_PROGRAMMATIC;
    err.msg = '请求 body 不是合法的 JSON，请检查输入。';
    throw err;
  }
}

function parseOptions(raw, restArgs) {
  let options = {};

  if (raw && raw.trim()) {
    try {
      options = JSON.parse(raw);
    } catch {
      const err = new Error('invalid options JSON');
      err.code = ERR_PROGRAMMATIC;
      err.msg = 'options 参数不是合法的 JSON，请检查输入。';
      throw err;
    }
  }

  if (restArgs.includes('--force-update-check')) {
    options.forceCheck = true;
  }

  return options;
}

async function main() {
  const [, , apiPath, rawBody = '{}', rawOptions = '{}', ...rest] = process.argv;

  if (!apiPath) {
    process.stderr.write(JSON.stringify({ code: ERR_PROGRAMMATIC, msg: '缺少必需参数：apiPath。' }));
    // Unix exit codes are 0-255; use 1 as generic failure. Callers should parse stderr JSON for the real code.
    process.exit(1);
  }

  try {
    if (apiPath === '--preflight') {
      const preflightArgs = [rawBody, rawOptions, ...rest];
      const optionsArg = preflightArgs.find((arg) => arg && !arg.startsWith('--')) || '{}';
      const options = parseOptions(optionsArg, preflightArgs);
      const { clientId, apiKey } = loadCredentials(options);
      const result = await preflight(
        {
          clientId,
          apiKey,
          skillVersion: loadSkillVersion(options),
          baseUrl: options.baseUrl || process.env.IMA_BASE_URL || DEFAULT_BASE_URL,
        },
        { force: options.forcePreflight === true || preflightArgs.includes('--force-preflight') },
      );
      process.stdout.write(JSON.stringify({ pass: true, cached: result.cached, msg: 'IMA 凭证与联通性预检通过。' }));
      return;
    }

    const body = parseBody(rawBody);
    const options = parseOptions(rawOptions, rest);
    const resp = await imaApi(apiPath, body, options);
    process.stdout.write(resp);
  } catch (err) {
    const code = err && typeof err.code === 'number' ? err.code : ERR_PROGRAMMATIC;
    const msg = (err && err.msg) || (err && err.message) || '未知错误';
    process.stderr.write(JSON.stringify({ code, msg }));
    process.exit(1);
  }
}

if (require.main === module) {
  main();
}

module.exports = {
  imaApi,
  preflight,
  ERR_PROGRAMMATIC,
  ERR_UPDATE_AVAILABLE,
};
