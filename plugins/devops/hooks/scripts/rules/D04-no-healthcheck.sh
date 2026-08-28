#!/usr/bin/env bash
# D04-no-healthcheck.sh —— 服务镜像无 HEALTHCHECK(W 提醒档)。
# 容器级 healthcheck 是一切健康门控的地基:compose depends_on service_healthy、部署脚本
# wait_healthy(docker inspect .State.Health.Status)读的都是它;没有它,docker ps 里永远 Up,
# 「起了」和「能服务」无从区分。
# 为什么 W 不是 B:纯构建(builder 阶段)/初始化(init)/批量任务镜像不需要探活,误报面存在;
# 探活端点与路径因项目而异(Java actuator/health、前端 /),修复路径不唯一——提醒不强拦。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$(basename "$file")" in
  Dockerfile*) ;;
  *) exit 0 ;;
esac

if ! grep -Eq '^[[:space:]]*HEALTHCHECK' "$file" 2>/dev/null; then
  printf '1\tD04\t无 HEALTHCHECK——服务镜像建议加 wget/curl 探活(compose service_healthy 与部署脚本健康门控都依赖它;纯构建/初始化镜像可忽略)\tW\n'
fi
exit 0
