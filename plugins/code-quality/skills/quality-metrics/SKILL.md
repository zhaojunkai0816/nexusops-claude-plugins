---
name: quality-metrics
description: "测试有效性与代码质量度量 CLI 工具族（crapper / mutator / dryer）使用方法论：CRAP 风险排序、变异测试幸存者定位、结构重复检测。当用户要「CRAP 分、风险排序、哪些函数复杂又没测到、变异测试、mutation、测试有没有真断言、断言薄弱、幸存变异体、重复代码检测、dryer、质量度量」时使用。三库是质量硬门必需依赖，未装即停并引导安装。不用于：覆盖率采集与补测闭环（jacoco:jacoco / autotest:autotest-loop / autotest:autotest-loop-cli）、变异检查纪律本身（tdd:tdd-method）、审查全流程（code-review:code-review-method）。"
user-invocable: false
---

# quality-metrics —— 质量度量 CLI 工具族

> 定位：**质量硬门 + 度量信号**——给 `autotest:autotest-loop` 的补测排队叠风险权重、给 `tdd:tdd-method` 的变异检查提供工具落地、给 `code-review:code-review-method` 的审查分诊供数据信号。三个工具都是 Uncle Bob（Robert C. Martin）开源 CLI（BSD-0-Clause），一套六语言：Java / TypeScript(含 JS) / Go / Rust / Python / Clojure。**三库是硬门必需依赖**——未装即停并报缺失，不降级人工判读、不伪造通过。

| 工具 | 管什么 | 一句话价值 |
| --- | --- | --- |
| crapper | CRAP 风险分 = CC² × (1−覆盖率)³ + CC | 覆盖率只说「没测到」，CRAP 说「没测到**且复杂**」——补测优先级的排序信号 |
| mutator | 变异测试（改算符/常量看测试杀不杀） | 测试全绿但断言不住的函数（幸存变异体）——「测试有效性」而非「覆盖率」 |
| dryer | 结构重复检测（Jaccard 指纹，剥掉命名/字面量） | 零成本（不跑测试）的重复代码候选，佐证抽提/合并判断 |

## 一、安装布局（真相源——工程骨架检查的安装布局以此为准）

机器级安装（一次装、多项目复用），三库**同级**放一个目录。默认用户级目录 `~/.nexusops/tools`（`NEXUSOPS_HOME` 改根、`QUALITY_TOOLS_DIR` 改工具目录）：

```bash
nexusops-rules metrics install   # 缺啥装啥，已装跳过（CLI ≥ 2.2.0）
```

- 装到 `~/.nexusops/tools/{crapper,dryer,mutator}`（团队 gitee 镜像，`--repo-base` 可换源）；`--tools-dir` / `QUALITY_TOOLS_DIR` 可覆盖。
- 安装日志追加 `~/.nexusops/logs/metrics-install.log`；清理跑 `nexusops-rules logs clean`（默认保留 30 天）。
- CLI 未安装或需手工克隆时：

```bash
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/.nexusops/tools}"   # 缺省 ~/.nexusops/tools
git clone https://gitee.com/nexusops/crapper   "$TOOLS_DIR/crapper"   # 团队镜像；上游 github.com/unclebob/crapper
git clone https://gitee.com/nexusops/dryer     "$TOOLS_DIR/dryer"
git clone https://gitee.com/nexusops/mutator   "$TOOLS_DIR/mutator"   # 必须与 crapper 同级
```

**已装探测（审查/补测开始时跑一次）**：

```bash
[[ -f project.local.yaml ]] && { set -a; . ./project.local.yaml; set +a; }   # 项目级 QUALITY_TOOLS_DIR 收口
nexusops-rules metrics doctor   # 三库 + mutator/crapper 同级 + .metrics/ 忽略，一次报告（需 CLI ≥ 0.11.0）
nexusops-rules metrics gate     # 质量硬门：读 .metrics/ 快照按阈值判定（需 CLI ≥ 2.2.0）
```

- 三库是硬门必需依赖：`metrics doctor` 任一 `[缺失]` → 跑 `nexusops-rules metrics install` 补齐后重跑，**不用人工判读代替**。
- 报告 `[INFO]` 只是覆盖率/快照提示，不阻塞。
- CLI 未安装时手工核对：

```bash
TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/.nexusops/tools}"
for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t installed" || echo "$t missing"; done
```

- `missing` → **跑 `nexusops-rules metrics install` 自动安装**；CLI 不可用才手工 clone（上方命令），不临时 `pip install`——不降级不伪造纪律见开头定位段。
- **首跑自举**：三个 launcher 首次调用自动在各自仓库内建 `.venv` 并 `pip install -e`（首次慢、需网络）；自举失败即报缺失并停止，不继续跑门。
- **语法解析包**：`tree-sitter-language-pack` 首次解析语言时从 GitHub Release 下载解析器包。
  - GitHub 不可达报 `DownloadError` 时，把缓存 manifest 对应平台的 `url` 加镜像前缀（如 `https://ghfast.top/`）后重跑——下载仍按 sha256 校验。
  - manifest 位置：macOS `~/Library/Caches/tree-sitter-language-pack/<版本>/manifest.json`，Linux `~/.cache/tree-sitter-language-pack/<版本>/`，Windows `%LOCALAPPDATA%\tree-sitter-language-pack\<版本>\manifest.json`。
- **mutator 依赖**：运行时自动找 `../crapper/src`（同级布局即满足）或 pip 已装的 crapper，无需额外配置。
- **项目侧 gitignore**：`.metrics/`（工具快照产物，禁进 git）——工程骨架检查负责确认项目里有这条。

## 二、调用速查（cwd = 目标项目根；`--root <path>` 可显式指定）

| 场景 | 命令 | 产物 / 退出码 |
| --- | --- | --- |
| 全量风险分 | `"$TOOLS_DIR/crapper/crapper"` | 表格（最差在前）+ `.metrics/crap.edn` |
| 只看本次改动 | `crapper --changed` | git 增改文件的风险分——补测/审查的最小入口 |
| 差分覆盖率 | `crapper --use-existing-coverage`（磁盘已有报告不重跑测试） / `--no-coverage`（只算复杂度） | 覆盖率命令缺失时该语言记 0% 并继续 |
| 变异位点侦察（不跑测试） | `"$TOOLS_DIR/mutator/mutator" --scan <file\|dir>` | 列出变异位点，先看规模再决定跑不跑 |
| 变异测试（单文件起步） | `mutator <file>`（差分续跑：幸存者 + 改动函数自动重测） | exit 0 全杀 / 2 基线测试挂 / 3 有幸存；`.metrics/mutate/*.edn` |
| 重复候选 | `"$TOOLS_DIR/dryer/dryer"`（或 `--changed`） | score ≥ 0.82（默认阈值）的候选对 + `.metrics/dry.edn` |
| 质量硬门 | `nexusops-rules metrics gate [--mutation]` | 读 `.metrics/` 快照按阈值判定；exit 0 过 / 1 不过 |

- **开销纪律**：mutator 每个变异体要跑一次测试（多 worker 并行、差分重跑降成本）——**核心逻辑才全量，胶水/CRUD 用 `--scan` 看位点即可**；dryer 不跑测试，随便跑。
- **覆盖率口径**：crapper/mutator 的 Java 覆盖率走 JaCoCo（INSTRUCTION）、TS/Python/Rust 走 LCOV——与 jacoco 插件 / autotest-loop 的产物同源，`--use-existing-coverage` 可直接消费已在磁盘的报告。
- **语言级判定细则**（各语言计什么分支、变异什么算符、覆盖命令）**不复制进本 skill**，查上游仓库 README（单一真相源在上游）。

## 三、分数解读与行动映射

| 信号 | 阈值/判读 | 行动 | 消费场景 |
| --- | --- | --- | --- |
| CRAP 1–5 | 低风险 | 不动 | — |
| CRAP 5–10 | 接近硬门 | 顺手补测/拆分，防越线 | 补测排队 |
| CRAP ≥ 10 | **硬门不过**（复杂 ∧ 欠测） | 拆函数或补测到 < 10；同分按业务核心度优先 | 质量硬门 / autotest-loop ROI 排队 |
| 幸存变异体（survived） | 测试过了但变异没被杀死 | **补断言**（不是补覆盖）——先翻测试是不是镜像断言/软断言 | 质量硬门 `--mutation` / tdd 变异检查 |
| 未覆盖位点（uncovered） | 该行覆盖率都没到 | 先补覆盖，才有变异信号可言 | 同上 |
| dryer score ≥ 0.8 | **硬门不过**（结构重复） | 抽提/合并；确认不值得抽提的留证据豁免 | 质量硬门 / code-review 可维护性维度 |

- **排序融合**：覆盖率（autotest-loop suggest）说「没测到」，CRAP 说「没测到且多分支」——排队按 CRAP 降序，同分按业务核心度。
- **幸存者 ≠ bug**：变异幸存只说明测试没卡住该改动，可能是等价变异体（行为不变）——定性后再决定补断言或豁免，不当缺陷报。

## 四、质量度量硬门

> 本节是度量阈值门（CRAP / 重复 / 变异），与交付链的验证门无关；源码变异也不等于 AC 样例变异。

度量结果是**硬门**，不是仅供参考的信号：

| 门 | 阈值 | 判定 |
| --- | --- | --- |
| CRAP | < 10 | 新增/改动函数 CRAP ≥ 10 即不过；无覆盖率按 0% 计（复杂 ∧ 未测 = 最高风险） |
| 重复 | < 0.8 | dryer 候选 score ≥ 0.8 即不过；人工确认同构后必须消除或留证据豁免 |
| 变异（`--mutation`） | survived = 0 且 uncovered = 0 | 核心逻辑跑 mutator 后仍有幸存者/未覆盖位点即不过；等价变异体须在快照或项目台账留证据后豁免 |

- **执行顺序**：先 `crapper --changed` / `dryer --changed` 生成 `.metrics/` 快照 → 核心逻辑补 `mutator` → `nexusops-rules metrics gate [--mutation]`。快照缺失 = 门未执行，按不过处理。
- **阈值可调**：`--crap <n>` / `--dup <n>` 支持项目按成熟度收紧；放宽只能在项目台账留理由，不能绕过。
- **存量处理**：门默认圈本次改动（`--changed` 快照）；存量函数 CRAP 高分不要求一次清零，按项目治理单独立项。
- **无证据豁免不算过**：等价变异体、确认不值得抽提的重复，写进项目 `docs/debt/` 台账或 gate 豁免清单后才算通过。

## 五、边界与分工（单向引用，不复制内容）

- 覆盖率采集与门禁 → `jacoco:jacoco`；补测闭环与 CLI 细节 → `autotest:autotest-loop` / `autotest:autotest-loop-cli`
- 变异检查**纪律**（脑内改动生产代码该有测试失败）→ `tdd:tdd-method`——本 skill 只提供它的工具化验证
- 审查**全流程**（分诊/深挖/证据四要素）→ `code-review:code-review-method`——本 skill 只供数据信号
- 工程骨架与工具齐备性检查 → 指向本 skill 第一节（本节是安装布局真相源，消费侧不复制安装内容）
- 项目初始化时工具检查缺库 → 当场 `git clone` 补齐（布局见第一节）；网络不通即报阻塞，不跑门、不伪造通过

## 六、两类变异与资产落点

| 类型 | 破坏对象 | 执行 | 版本化资产 | 运行产物 |
| --- | --- | --- | --- | --- |
| 源码变异 | 生产代码（算符 / 常量） | `mutator` CLI | 作用域配置 + 等价变异豁免台账（`docs/debt/` 或项目 gate 配置） | `.metrics/mutate/*.edn`（gitignore，历史趋势看 CI artifacts） |
| 测试资产变异 | AC 样例值 + 结果产物 | `nexusops-rules autotest ac-mutation` | `tests/mutation/examples/<specId>.json` + `tests/mutation/runner/test_ac_mutation.py` | `.claude/specs/<specId>/mutation/`（gitignore） |

- **源码变异不持久化变异体**：变异体由代码派生，代码一变就失真。入库的是可复现三件套——跑哪些文件/函数（scope）、阈值、等价变异豁免；快照按当前代码由 CI 重建。
- **测试资产变异持久化样例与 runner**：样例是数据，不被 pytest 收集；runner 是唯一通用适配器，默认套件跑基线必须绿，变异作业独立 CI job。
- **目录固定 `tests/mutation/{examples,runner}`**，不按 feature / 层拆：作用域是 specId，同一份样例可跨 API / UI / UNIT 层。

## Checklist（跑度量时）

- [ ] cwd 在目标项目根（或显式 `--root`），`.metrics/` 已在项目 gitignore。
- [ ] crapper 先 `--changed` 锁范围，全量只在轮次收尾跑；mutator 核心逻辑才跑，先 `--scan` 看位点规模。
- [ ] 分数按第三节解读——幸存变异体定性后才行动，重复候选人工确认后才动代码。
- [ ] 三库齐备、未装即停已执行（按开头定位段纪律：报缺失并停，不降级、不伪造、不假装跑过）。
