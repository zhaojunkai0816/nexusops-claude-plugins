#!/usr/bin/env bash
# D01-from-latest.sh —— Dockerfile 基础镜像用 :latest(B 红线档)。
# 版本必须 pin 到具体 tag(eclipse-temurin:17-jre-alpine / postgres:16-alpine…):
# latest 指向的内容随时间漂移,同 Dockerfile 两次构建产物不可复现,问题也无法归因到镜像变化。
# 只查 Dockerfile 的 FROM,不查 compose 的 image:——本地构建业务镜像 image: xxx:latest +
# pull_policy: never 是合法场景(镜像不进 registry,latest 指本地最新构建)。(选型见 devops:docker-images)
# 排除:scratch 等无 tag 场景自然不命中;`:latest-xxx` 带后缀的真实 tag 不误伤(尾字符锚定排除连字符)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$(basename "$file")" in
  Dockerfile*) ;;
  *) exit 0 ;;
esac
script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# shellcheck source=/dev/null
. "${script_dir}/_lib.sh"

emit_hits "$file" D01 "基础镜像禁 :latest(内容随时间漂移不可复现),pin 到具体版本 tag" \
  '^[[:space:]]*FROM[[:space:]]+[^[:space:]]*:latest([^[:alnum:]_-]|$)'
exit 0
