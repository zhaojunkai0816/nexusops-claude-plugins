#!/usr/bin/env bash
# e2e-scan.sh —— PostToolUse hook：扫 .claude/specs/ 下 spec 文件夹工程产物完整性
#
# 对应端到端交付 2.0 的统计&Loop 工程「Agent 生成判定」：
#   plan.md + tasks.md + check_reports/ 三项齐全 = Agent 端到端生成工程产物。
#   注：需规（story）已迁项目文档库 docs/requirements/（不在此扫），spec.md 不在 .claude/specs/ 是预期行为。
# 写扫描结果到 .claude/specs/.e2e-loop-scan.json（供 /feature-e2e-dev:e2e-loop skill 分析）。
# 缺字段只记录不报错，配置缺失/无 specs 目录静默退出，绝不阻塞 Claude。
#
# 触发：PostToolUse(Write|Edit) 命中 .claude/specs/ 下文件时跑。
# 静默原则：全程 set -uo pipefail + stderr→/dev/null + || true，失败 exit 0。

set -uo pipefail

SPEC_ROOT=".claude/specs"

# 无 specs 目录 → 未配置，静默退出
if [[ ! -d "$SPEC_ROOT" ]]; then
  exit 0
fi

# 扫每个 spec 子目录的 3 硬指标（工程产物），输出 JSON 到扫描文件
# 需规 story 落项目文档库，不在此扫；spec.md 留作 fallback 标记（有则备注，无不算 missing）
# 用 Python 做（bash 拼 JSON 易错），Python 异常被吞，静默退出
python3 -c "
import json, os, sys

spec_root = '$SPEC_ROOT'
scan = {'complete': [], 'incomplete': [], 'agent_generated_count': 0, 'total': 0}
try:
    for name in sorted(os.listdir(spec_root)):
        d = os.path.join(spec_root, name)
        if not os.path.isdir(d) or name.startswith('.'):
            continue
        scan['total'] += 1
        has_plan = os.path.isfile(os.path.join(d, 'plan.md'))
        has_tasks = os.path.isfile(os.path.join(d, 'tasks.md'))
        has_check = os.path.isdir(os.path.join(d, 'check_reports'))
        has_spec_fallback = os.path.isfile(os.path.join(d, 'spec.md'))  # 需规 fallback 才有，非硬指标
        missing = []
        if not has_plan: missing.append('plan.md')
        if not has_tasks: missing.append('tasks.md')
        if not has_check: missing.append('check_reports/')
        entry = {'id': name, 'missing': missing, 'spec_in_workspace': has_spec_fallback}
        if missing:
            scan['incomplete'].append(entry)
        else:
            scan['complete'].append(name)
            scan['agent_generated_count'] += 1
except Exception:
    sys.exit(1)

out = os.path.join(spec_root, '.e2e-loop-scan.json')
try:
    with open(out, 'w') as f:
        json.dump(scan, f, ensure_ascii=False, indent=2)
except Exception:
    sys.exit(1)
" 2>/dev/null || true

exit 0
