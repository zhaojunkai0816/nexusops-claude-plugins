#!/usr/bin/env bash
# 校验进 git 历史的文本无敏感信息（Gate0 敏感信息禁令，见 commit-convention.md「敏感信息禁令」）。
# 提交信息与代码注释同罪——注释随代码提交一起进历史，双 hook 双面覆盖：
#   pre-commit 模式（无参数）：扫 staged diff 新增行（代码/配置/文档里的硬编码凭据，注释行一并命中）。
#   commit-msg 模式（带 $1=message 文件）：扫提交信息（subject/body/footer 里贴的密码/token/连接串）。
# 启发式首道网：已知凭据形状 + 敏感字段赋值形态；命中行再过占位符过滤（${VAR}/<token>/your-xxx/changeme
# 等放行）。检不住 ≠ 允许写——凭据走环境变量/密钥管理，文档注释写占位符；误报占位符化改写法，不绕门禁。
# 已泄露的处置：先轮换凭据，再谈改历史（filter-repo 抹不掉已被克隆/缓存的副本）。
#
# 正则只用于 BSD/GNU grep 通用的 ERE 子集（字符类内不放转义、`-` 置尾），跨 macOS/Linux 可移植。
#
# 接入方式（两个 hook 都挂，各拦各的面）：
#   pre-commit：.husky/pre-commit（husky 管理）或 .git/hooks/pre-commit 加 `bash scripts/check-secrets.sh`
#   commit-msg：.husky/commit-msg 或 .git/hooks/commit-msg 加 `bash scripts/check-secrets.sh "$1"`
#   （文件可执行；core.hooksPath 已设则加到该目录的 hook。.git/hooks 不进版本库，重克隆重跑一次接入即可）
# 项目侧把本文件复制到 scripts/check-secrets.sh 即可。
#
# 用法: check-secrets.sh [commit-msg 文件]——无参即 pre-commit 模式
set -euo pipefail

# ---- 已知凭据形状（ERE 子串不分大小写）----
patterns=(
  '-----BEGIN [A-Z ]*PRIVATE KEY-----'                                # 私钥块
  'AKIA[0-9A-Z]{16}'                                                  # AWS AccessKey ID
  '(^|[^A-Za-z0-9])gh[pousr]_[A-Za-z0-9]{20,}'                        # GitHub token
  'xox[baprs]-[0-9A-Za-z-]{10,}'                                      # Slack token
  'LTAI[A-Za-z0-9]{12,}'                                              # 阿里云 AccessKey ID
  'AIza[0-9A-Za-z_-]{35}'                                             # Google API key
  'eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.'                    # JWT（三段式前两段）
  'Bearer[[:space:]]+[A-Za-z0-9_-]{20,}'                              # Bearer 裸 token
  '(https?|mongodb(\+srv)?|postgres(ql)?|mysql|redis|amqp|jdbc:[a-z]+)://[^/@[:space:]]+:[^@[:space:]]{3,}@' # 带账号密码的连接串
)

# 敏感字段赋值——只认字面量值：①引号字符串（≥5 字符）②无引号但含数字的字母数字串（密码常含数字，
# 变量引用如 authToken 不含数字不误伤）。命中的行再过下方占位符过滤。
cred_field='(password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?key|secret[_-]?key|private[_-]?key|auth[_-]?token|token|密码|密钥|秘钥|口令)'
assign_quoted="${cred_field}[[:space:]]*([:=]|=>|：)[[:space:]]*[\"'][^\"']{5,}[\"']"
assign_bare="${cred_field}[[:space:]]*[:=][[:space:]]*[A-Za-z][A-Za-z0-9]*[0-9][A-Za-z0-9!@#%^&*_+=.-]{1,}[[:space:]]*\$"

# 占位符/引用形态放行（值是变量引用、模板占位、示例字样的行不算泄露）
placeholder_re='\$|<|>|\{\{|your|xxx|changeme|placeholder|example|sample|dummy|\*\*\*|env\.|environ|getenv|config\.|@Value|@ConfigurationProperties|sha|md5|hash|encode|脱敏|示例|占位|略'

# ---- 取待扫文本 ----
mode_desc="staged diff 新增行"
if [[ $# -ge 1 ]]; then
  mode_desc="commit message"
  input_lines="$(cat "$1")" || input_lines=""
else
  input_lines="$(git diff --cached --unified=0 | grep -E '^\+' | grep -vE '^\+\+\+' | sed 's/^+//')" || input_lines=""
fi
[ -z "$input_lines" ] && exit 0

# ---- 收集命中（一律过占位符过滤，防 ${VAR}/<token> 误报）----
hits=""
for p in "${patterns[@]}" "$assign_quoted" "$assign_bare"; do
  p_hits="$(printf '%s\n' "$input_lines" | grep -inE -e "$p" | grep -ivE -e "$placeholder_re")" || p_hits=""
  if [ -n "$p_hits" ]; then
    hits="${hits}${p_hits}"$'\n'
  fi
done

# ---- 判定与输出 ----
if [ -n "${hits//[[:space:]]/}" ]; then
  echo ""
  echo "❌ 疑似敏感信息进 git 历史（${mode_desc}，敏感信息禁令——提交信息与代码注释同罪）："
  printf '%s\n' "$hits" | sed '/^$/d' | head -20 | sed 's/^/   /'
  echo ""
  echo "   处置：凭据走环境变量/密钥管理（配置文件进 .gitignore）；文档与注释写占位符（your-api-key/<token>/\${DB_PASSWORD}）。"
  echo "   误报请占位符化改写法，不绕门禁；已提交泄露的：先轮换凭据，再谈改历史。详见项目 versioning.md。"
  echo ""
  exit 1
fi

exit 0
