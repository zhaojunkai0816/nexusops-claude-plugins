#!/usr/bin/env python3
r"""提交信息守卫（commit-msg 钩子）：扫描提交信息里的凭据与 AI 署名。

用法：python3 scripts/commit_msg.py <commit-msg 文件>
出参：命中行写 stdout（<file>:<line>: <规则 ID>: <提示>）；结论行写 stderr；
      无命中且无提醒时静默。
退出码：0 通过（含仅 WARN）；1 有 ERROR 被拦；2 用法错误。
"""

import re
import sys

# 凭据规则占位符豁免标记（与 nexusops-plugins commit 规则同口径，大小写敏感）
SECURITY_MARKS = (
    "<",
    "${",
    "os.environ",
    "getenv",
    "process.env",
    "your-",
    "your_",
    "xxx",
    "CHANGE_ME",
    "changeme",
    "placeholder",
    "example",
    "dummy",
)

# 凭据规则占位符豁免标记（与 nexusops-plugins commit 规则同口径，大小写不敏感）
SECRETS_MARKS = (
    "$",
    "<",
    ">",
    "{{",
    "your",
    "xxx",
    "changeme",
    "placeholder",
    "example",
    "sample",
    "dummy",
    "***",
    "env.",
    "environ",
    "getenv",
    "config.",
    "@value",
    "@configurationproperties",
    "sha",
    "md5",
    "hash",
    "encode",
    "脱敏",
    "示例",
    "占位",
    "略",
)

SENSITIVE_FIELD = (
    r"(password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?key|secret[_-]?key"
    r"|private[_-]?key|auth[_-]?token|token|密码|密钥|秘钥|口令)"
)

CREDENTIAL_RULES = (
    {
        "id": "security-credential-private-key",
        "description": "私钥文件内容",
        "patterns": (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "移除私钥内容，改由密钥管理或环境变量注入",
    },
    {
        "id": "security-credential-credential-assign",
        "description": "疑似硬编码凭据赋值",
        "patterns": (
            re.compile(
                r"""(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|secret[_-]?key)\s*[:=]\s*["'][^"']{8,}["']""",
                re.IGNORECASE,
            ),
        ),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "改从 project.local.yaml / 环境变量注入，不写字面量",
    },
    {
        "id": "security-credential-aws-access-key",
        "description": "AWS AccessKeyId",
        "patterns": (re.compile(r"AKIA[0-9A-Z]{16}"),),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "移除 AccessKey，改由实例角色 / 环境变量提供，并轮换已泄露密钥",
    },
    {
        "id": "security-credential-aliyun-access-key",
        "description": "阿里云 AccessKey",
        "patterns": (re.compile(r"LTAI[0-9A-Za-z]{12,}"),),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "移除 AccessKey，改由 RAM 角色 / 环境变量提供，并轮换已泄露密钥",
    },
    {
        "id": "security-credential-jwt",
        "description": "JWT 令牌",
        "patterns": (re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "移除真实令牌，测试用令牌由运行时生成",
    },
    {
        "id": "security-credential-slack-webhook",
        "description": "Slack Webhook 地址",
        "patterns": (re.compile(r"hooks\.slack\.com/services/T[0-9A-Za-z]+/B[0-9A-Za-z]+/[0-9A-Za-z]+"),),
        "marks": SECURITY_MARKS,
        "insensitive_marks": False,
        "fix": "Webhook URL 走环境变量 / 密钥管理",
    },
    {
        "id": "security-credential-github-token",
        "description": "GitHub Token",
        "patterns": (re.compile(r"(?:^|[^A-Za-z0-9])gh[pousr]_[A-Za-z0-9]{20,}", re.IGNORECASE),),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "Token 走环境变量 / 密钥管理，并轮换已泄露 Token",
    },
    {
        "id": "security-credential-slack-token",
        "description": "Slack Token",
        "patterns": (re.compile(r"xox[baprs]-[0-9A-Za-z-]{10,}", re.IGNORECASE),),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "Token 走环境变量 / 密钥管理，并轮换已泄露 Token",
    },
    {
        "id": "security-credential-google-api-key",
        "description": "Google API Key",
        "patterns": (re.compile(r"AIza[0-9A-Za-z_-]{35}", re.IGNORECASE),),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "API Key 走环境变量 / 密钥管理，并轮换已泄露 Key",
    },
    {
        "id": "security-credential-bearer-token",
        "description": "Bearer 令牌",
        "patterns": (re.compile(r"Bearer\s+[A-Za-z0-9_-]{20,}", re.IGNORECASE),),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "改用运行时获取的令牌，不把 Bearer 值写进文件",
    },
    {
        "id": "security-credential-connection-string",
        "description": "带账号密码的连接串",
        "patterns": (
            re.compile(
                r"(https?|mongodb(?:\+srv)?|postgres(?:ql)?|mysql|redis|amqp|jdbc:[a-z]+)://[^/@\s]+:[^@\s]{3,}@",
                re.IGNORECASE,
            ),
        ),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "连接串走环境变量 / 配置中心，密码不入库",
    },
    {
        "id": "security-credential-sensitive-assign",
        "description": "敏感字段硬编码赋值",
        "patterns": (
            re.compile(rf"""{SENSITIVE_FIELD}\s*([:=]|=>|：)\s*["'][^"']{{5,}}["']""", re.IGNORECASE),
            re.compile(
                rf"{SENSITIVE_FIELD}\s*[:=]\s*[A-Za-z][A-Za-z0-9]*[0-9][A-Za-z0-9!@#%^&*_+=.-]{{1,}}\s*$",
                re.IGNORECASE,
            ),
        ),
        "marks": SECRETS_MARKS,
        "insensitive_marks": True,
        "fix": "改从环境变量 / project.local.yaml 注入，不写字面量",
    },
)

# Co-Authored-By 已知 AI 工具身份（小写子串匹配）
AI_IDENTITY = re.compile(
    r"claude|anthropic|cursor|copilot|codex|openai|chatgpt|gemini|devin|aider|cline"
    r"|windsurf|kilo|codeium|sourcegraph|grok|deepseek|qwen|kimi|trae",
    re.IGNORECASE,
)
CO_AUTHORED_LINE = re.compile(r"^\s*co-authored-by:\s*(.+?)\s*$", re.IGNORECASE)

SIGNATURE_RULE_ID = "signature-unknown-identity"


def has_placeholder(line: str, marks: tuple[str, ...], insensitive: bool) -> bool:
    """判断一行是否含占位符豁免标记。

    Args:
        line: 待检行。
        marks: 豁免标记集合。
        insensitive: 是否大小写不敏感。

    Returns:
        命中任一标记返回 True（视为非真实凭据）。
    """
    haystack = line.lower() if insensitive else line
    return any(mark.lower() in haystack if insensitive else mark in haystack for mark in marks)


def scan_credentials(content: str, file: str) -> list[tuple[str, str, int, str]]:
    """扫描提交信息里的凭据命中。

    Args:
        content: 提交信息文本。
        file: 提交信息文件路径（输出用）。

    Returns:
        命中列表，每项为 (severity, rule_id, line, message)。
    """
    findings = []
    seen = set()
    for lineno, line in enumerate(content.splitlines(), 1):
        for rule in CREDENTIAL_RULES:
            if has_placeholder(line, rule["marks"], rule["insensitive_marks"]):
                continue
            if not any(pattern.search(line) for pattern in rule["patterns"]):
                continue
            key = (rule["id"], lineno)
            if key in seen:
                continue
            seen.add(key)
            findings.append(("ERROR", rule["id"], lineno, f"{rule['description']}；修复：{rule['fix']}"))
    return findings


def scan_ai_signature(content: str, file: str) -> list[tuple[str, str, int, str]]:
    """扫描提交信息里的署名命中（未知 Co-Authored-By 身份给 WARN）。

    Args:
        content: 提交信息文本。
        file: 提交信息文件路径（输出用）。

    Returns:
        命中列表，每项为 (severity, rule_id, line, message)。
    """
    findings = []
    for lineno, line in enumerate(content.splitlines(), 1):
        match = CO_AUTHORED_LINE.match(line)
        identity = match.group(1) if match else ""
        if match and not AI_IDENTITY.search(identity):
            findings.append(
                (
                    "WARN",
                    SIGNATURE_RULE_ID,
                    lineno,
                    f"Co-Authored-By「{identity}」不是已知 AI 工具身份——请确认是真实共同作者（防编造人名拉人背锅）",
                )
            )
    return findings


def main(argv: list[str]) -> int:
    """入口：读取提交信息、打印命中与结论，返回退出码。

    Args:
        argv: 命令行参数（不含脚本名）。

    Returns:
        退出码：0 通过；1 有 ERROR 拦截；2 用法错误。
    """
    if len(argv) < 1 or not argv[0]:
        print("用法: python3 scripts/commit_msg.py <commit-msg 文件>", file=sys.stderr)
        return 2
    msg_file = argv[0]
    try:
        with open(msg_file, encoding="utf-8", errors="replace") as handle:
            content = handle.read()
    except OSError as exc:
        print(f"无法读取提交信息文件：{msg_file}（{exc}）", file=sys.stderr)
        return 2

    findings = scan_credentials(content, msg_file) + scan_ai_signature(content, msg_file)
    for _severity, rule_id, line, message in findings:
        print(f"{msg_file}:{line}: {rule_id}: {message}")

    blocking = sum(1 for f in findings if f[0] == "ERROR")
    warnings = len(findings) - blocking
    if blocking > 0:
        tail = f"、{warnings} 条提醒" if warnings > 0 else ""
        print(f"提交被拦下：{blocking} 项不符合团队规范{tail}。", file=sys.stderr)
        return 1
    if warnings > 0:
        print(f"提交规范提醒：{warnings} 条（不影响提交）。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
