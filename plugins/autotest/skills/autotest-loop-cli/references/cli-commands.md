# autotest-loop-cli reference

## 2.0.0 双源输入（JaCoCo .exec + istanbul JSON，自动识别）

```bash
# 前端 istanbul JSON（vitest / E2E / live 快照）——无需 --classfiles
nexusops-autotest-loop-cli report coverage/coverage-final.json --source-root <仓根> --format json
nexusops-autotest-loop-cli store  coverage/coverage-final.json --source-root <仓根> --label live-<id>

# 输入格式自动识别（.exec 魔数 / JSON 首字符），歧义宁可报错
# istanbul 输入：给 --classfiles / --exclude → exit 1 报错；exec 输入缺 --classfiles → exit 2
# --source-root：路径规范化基准根（缺省调用方 cwd）；跨轮 diff 对齐前提 = 两轮基准根一致
# 跨源防护：diff 拒绝 java×web 对比（exit 1）；store 同标识跨源覆盖拒绝（exit 1，同源幂等覆盖不变）
# history 表格带 SOURCE 列（JAVA/WEB）；istanbul 分支维度本期不入台账（行/语句/函数三维）
```

## 2.1–2.4 看板 / 项目维度 / 默认排除 / label 规范

```bash
# 覆盖率驾驶舱看板（只读，127.0.0.1，默认端口 7319）：项目=租户域 IA、首页跨项目总览、单轮明细包路径过滤、趋势
# 台账路径四级解析链（≥2.5.0，下同）：--db > $AUTOTEST_LOOP_DB > cwd 既有 ./.autotest-loop/coverage.db > ~/.autotest-loop/coverage.db
nexusops-autotest-loop-cli report serve [--db <path>] [--port 7319]

# 项目归属：**先归属后使用**——首轮 store 即注册（--project <名>；缺省从当前 git 仓名推导）
nexusops-autotest-loop-cli store <input> --label <label> --project <name>
# unassigned 为保留字（拒绝作项目名）且是独立分组：unassigned 轮与项目轮 diff 互拒，勿让轮次落 unassigned

# Java .exec 默认排除实体类：词表 [dto, vo, entity, po] 全段匹配（repository 不误伤），store 默认生效
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label unit-01                # 默认排除
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label unit-01 --no-default-exclude   # 全量
# istanbul 输入不适用默认排除（传 --no-default-exclude 明确报错）
```

- **label canonical 四形态**：`<链前缀>-<序号>`（unit-01 / autotest-02 / live-14，闭环三链专属）/ `<主题>-<序号>`（security-1）/ `r<序号>`（r01，说不出主题的默认）/ `<主题>`（before/after 一次性对照）；序号**同项目内**自增，新轮建议纯数字（`autotest-r1` 旧形态容忍不提示）
- **store 软提示**：label 不合规范时 stderr 出 `[hint]` 结构化建议；`unit-/autotest-/live-` 链前缀豁免、失败路径不提示，退出码与 stdout 不变
- 看板能力：首页跨项目总览（逐项目卡片，绝不跨项目合并数字）、域内列表/明细/趋势、包路径过滤（纯呈现层过滤，API 契约零改动）
- **跨项目防护**：diff 异项目（含一方 unassigned）→ exit 1 `cross-project diff not supported`；history 表格带 PROJECT 列；show stderr 提示 build project

## report

```bash
nexusops-autotest-loop-cli report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]
```

## store / history / show

```bash
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label <id> [--db <path>] [--fail-on-existing]
nexusops-autotest-loop-cli history [--db] [--prefix] [--pattern] [--last N] [--format json]
nexusops-autotest-loop-cli show <label> [--db] [--format json] [--include-mismatch]
```

## analyze / suggest

```bash
nexusops-autotest-loop-cli analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
nexusops-autotest-loop-cli analyze --label <id> --db <path> --top 10 --format json
nexusops-autotest-loop-cli suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md
```

`suggest` is structured inference only. Fully uncovered methods → weak suggestions; always open source at missed lines.

## diff / trend

```bash
nexusops-autotest-loop-cli diff <baseline> <new> [--db] --format json
nexusops-autotest-loop-cli trend [--db] [--prefix] [--pattern] [--last N] --format json
```

## MCP（可选）

MCP 形态由 npm 全局包附带提供（`npm i -g nexusops-autotest-loop-cli` 后按包内 README 配置 `report_coverage` / `store_coverage` / `analyze_coverage` / `suggest_tests` / `diff_coverage` / `trend_coverage` / `history_builds` / `show_coverage`）；插件内置 `bin/` 只提供 CLI，闭环不依赖 MCP。相对路径相对 MCP 进程 cwd（指向被测仓根）。
