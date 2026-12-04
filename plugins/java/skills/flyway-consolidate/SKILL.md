---
name: flyway-consolidate
description: "Flyway 迁移文件整合（上线前按业务域收敛）。当用户要「整理/合并/收敛/重构 Flyway 迁移脚本、db/migration 下 SQL 迁移文件太多不好维护、上线前精简迁移历史、把几十个 V*.sql 合并、按业务域划分迁移脚本、该建几个 SQL 文件、迁移文件去重整合」，或提到 Flyway 迁移目录堆积、开发期迁移脚本清理时使用（Liquibase 同构目录同理适用）。"
argument-hint: "[迁移目录路径，如：src/main/resources/db/migration]"
---

# flyway-consolidate —— Flyway 迁移文件整合（上线前按业务域收敛）

> Windows 提示：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

开发期迁移文件按需求滚动追加（V1__ 一路堆到 V80__）。上线前收敛为按业务域组织的少数文件。迁移历史是给「从零建库」用的。

时机铁律：

- 只在生产库从未跑过这些文件的窗口做。
- 上线后迁移历史只前向（新文件追加），永不合并回改。
- 生产库 `flyway_schema_history` 已锁定历史文件 checksum，删改 = validate 失败，且丢失对账基线。

整合产物是合法的版本化迁移链，不是参考文档。后续增量从基线族下一个版本号追加。

随本 skill `scripts/` 分发三个脚本：四类判别 / 表归属摸底 / 双库回放比对。调用按 skill 实际安装路径执行。示例表名 `iam_*` / `order_*` 仅为通用域示意。

## 一、扫描分类与摸底

1. 定位目录：`$ARGUMENTS` 指定，缺省 `src/main/resources/db/migration`（Liquibase changelog 目录 / 纯编号 SQL 目录同理适用）。
2. 四类判别（脚本）：

```bash
python3 <skill目录>/scripts/classify_migrations.py src/main/resources/db/migration
```

- 出参：`!! 版本冲突` 行（如有）+ 四段清单。
  - `== 版本化 N 个 ==`：数值序非字典序（V10 不会排到 V2 前），整合对象。
  - `== Repeatable N 个 ==`：`R__` 按 checksum 重跑的语义，合并无益，原样保留。
  - `== callback N 个 ==`：`afterMigrate*.sql` 等特殊命名，原位保留。
  - `== 散落 N 个 ==`：无版本前缀 / 临时命名，逐个问用户（编入版本链或移走）。
- 退出码：0 正常，2 目录不存在或版本冲突。
  - 冲突含零填充 `V001__` ≡ `V1__`（Flyway 本身也禁共存），属真冲突，停下问用户。

3. 风险点 grep：

```bash
grep -rniE '\b(drop|truncate)\s+table|delete\s+from|delimiter|\$\$|create\s+(or\s+replace\s+)?(view|procedure|function|trigger)|insert\s+into' \
  src/main/resources/db/migration
```

命中逐条读上下文：

- DROP / TRUNCATE / DELETE 是「不可凭空消失」的语义（终态推导时 DROP 用于抵扣，DELETE 灌数据类要跟数据走）。
- DELIMITER / `$$` 是存储过程 / 触发器块。
- 视图看依赖表归哪个域。

4. 表归属摸底（脚本）：

```bash
python3 <skill目录>/scripts/table_migration_map.py src/main/resources/db/migration
```

- 出参：每行 `表名: N 个文件 -> 文件1, 文件2`（按表名排序，跳过 Repeatable）。
- 速览底账：正则抓不全多表语句 / 子查询，语句级归属以逐文件 Read 为准。

5. 向用户汇报现状：文件数 / 总行数、版本空洞、版本冲突、反复改同一张表的链、种子数据表清单。

## 二、域划分设计（方案核心，用户拍板再动手）

归域规则：

1. 表名前缀优先：`iam_user` → iam 域（前缀 = 归属域能力名）。
   - 项目有既成前缀体系直接用，没有的按业务语义归类，拿不准的表单独列出问用户。
2. 无主语句归写入侧：跨域 JOIN 的 INSERT / UPDATE 归写入目标表所在域，纯 SELECT 校验语句随其写入语句走。
3. RENAME 语句归新表所在域（建新名废旧名，语义随新表）。
4. 公共表（多域引用的字典 / 配置 / 全局参数）单列 common 域，执行序排首位。
5. 跨域外键决定域执行顺序：被引用域在前，拓扑排序后编号（编号即执行序）。
   - 跨域循环外键（罕见）：成环表并进同一域文件，方案表注明。

粒度档位（回答「到底该写几个文件」）：

| 项目规模 | 建议 |
| --- | --- |
| <10 张表 | 单基线文件 `V1__baseline.sql`（退化为整体一份） |
| 10~40 张表、2~5 域 | 一域一文件 + common +（终态式时）data 文件 |
| >40 张表或单域 >15 表 / 估 >400 行 | 域内再拆子域（如 `iam_core` / `iam_auth`） |

划分方案表（给用户拍板，行数按最终态建表脚本 / 语句累计估，不拍脑袋）：

| 序号 | 文件名 | 域 | 表数 | 估行 | 执行序依据 |
| --- | --- | --- | --- | --- | --- |
| V1 | V1__baseline_common.sql | common | 4 | ~60 | 无依赖，首位 |
| V2 | V2__baseline_iam.sql | iam | 7 | ~210 | 被 order 引用，先建 |
| V3 | V3__baseline_order.sql | order | 9 | ~380 | 依赖 iam |
| V4 | V4__baseline_billing.sql | billing | 5 | ~150 | 依赖 iam / order |
| V5 | V5__baseline_data.sql | 种子数据 | - | ~120 | 终态式专属，末位 |

内容模式（二选一，随方案表拍板）：

- 终态式（默认推荐）：每域一份最终态干净建表脚本，可读性最好。
  - 属语义改写，靠回放验证硬门兜底。迁移含大量数据加工语句难以归约时选拼接式。
- 拼接式（保守可选）：域文件 = 该域语句按版本序拼接，零改写零风险，保留演进噪音。

用户拍板后才进第三步。

## 三、生成合并文件

先落保护点：确认 git 工作区干净。确认 HEAD 已 push 或打 `pre-flyway-consolidate` tag。旧文件靠 git 兜底。

### 终态式

逐表最终态叠加（按 touch map，每张表按版本序读全部相关语句在草稿上叠加）：

1. 起点是 `CREATE TABLE`（含全部列 / 约束 / 索引）。
   - 一张表有重建链（DROP 后 CREATE 同名）取最后一次 CREATE 为起点，之前 ALTER 全部作废。
2. `ALTER TABLE ADD/MODIFY/CHANGE COLUMN` 按序叠加：同列多次修改取最后一次定义（类型 / 默认值 / 注释以终版为准）。
3. `ADD INDEX/CONSTRAINT` 叠加，`DROP INDEX/CONSTRAINT` 抵扣：同名列先加后删 = 不存在。
4. `DROP COLUMN` 抵扣列。`DROP TABLE` 在重建链外 = 该表不存在，不进产物。
5. 表级属性（ENGINE / CHARSET / COMMENT）以最后一次指定为准。
6. 叠加完成写成规范 `CREATE TABLE`（列注释保留中文名，符合项目既有风格）。

非表结构内容搬运：

- 种子数据不手抄：全部 INSERT / UPDATE / DELETE 产生的最终数据，从旧序列回放库机械 dump 搬运，机械搬运优先于归属美观。
  - 统一进末尾 `V<n>__baseline_data.sql`（排所有 DDL 之后执行，外键安全）。
- 视图 / 存储过程 / 触发器：取最终定义原文（建了改改了建的以最后定义为准），放所属域文件末尾。
- 被 DROP 抵扣的不搬。
- 杂项语句（CREATE USER、库级配置、无法归约的动态 SQL）：原文进 `V1__baseline_common.sql` 末尾杂项段。
  - 加 `-- 杂项：原样保留` 注释。宁可冗余不可丢语义。
- 每个域文件头部写域说明注释（域名 + 收录表清单）。

### 拼接式

1. 语句按主操作表归域（DDL = ALTER / CREATE / DROP 目标表，DML = 写入目标表），域内严格版本序：

```bash
: > V2__baseline_iam.sql
for f in V1__init.sql V3__add_user.sql V9__alter_user.sql; do   # 人工核过版本序，禁用 glob 字典序
  printf -- '-- ==== merged from %s ====\n' "$f" >> V2__baseline_iam.sql
  cat "$f" >> V2__baseline_iam.sql
  printf '\n' >> V2__baseline_iam.sql
done
```

2. DELIMITER 块（存储过程 / 触发器）从 `DELIMITER $$` 到 `DELIMITER ;` 整块原样搬运，归属其目标表的域。
3. 只拼接不创作：不改语句、不重排版、不删「建了又删」对（中间版本可能有 INSERT…SELECT 依赖该表存在）。
4. 数据语句天然内联保留，无需 data 文件。

旧文件 `git rm`。新文件按方案表命名编号。

## 四、回放验证（硬门，零差异才交付）

方法论（引擎无关的不变量）：起两个一次性干净库，一边按版本序回放旧迁移序列，一边回放新整合文件，各自 dump schema + data，归一化噪音（AUTO_INCREMENT 尾值 / DEFINER / PG owner·权限）后 diff。

- 两种模式都必须过 schema 比对，终态式加 data 比对。
- 差异 = 未证明等价，不交付，修复后 drop 重建全程重放（不在半回放库上续跑）。

回放依赖 docker。先探测：

```bash
command -v docker || echo "缺 docker：装 Docker Desktop（macOS/Windows）或 docker engine（Linux）"
docker info >/dev/null || echo "docker daemon 未起：启动 Docker 后重试"
```

两条都无输出才继续。缺环境停下装，不跳过回放。

mysql / pg 由脚本执行（引擎细节、容器起停、端口、噪音归一化全在脚本里）：

```bash
python3 <skill目录>/scripts/replay_verify.py --engine mysql \
  --old-dir <整合前目录> --new-dir <整合后目录>   # --engine pg 切换；--keep 留容器排查
```

- `--old-dir`：旧文件已 git rm，从保护点取。
  - `git worktree add ../pre-consolidate pre-flyway-consolidate` 后指向该目录。
- 出参：过程行 + 四个判定行。
  - `SCHEMA-EQUAL` / `SCHEMA-DIFF`（附 diff 前 40 行摘要）。
  - `DATA-EQUAL` / `DATA-DIFF`。
  - 四份 dump 落盘（`--out-dir`，缺省系统临时目录下带时间戳目录）。
  - 旧侧 data dump 即终态式种子数据搬运源，直接喂 `V<n>__baseline_data.sql`。
- 退出码：0 双零差异，1 有差异（不交付，修复重放），2 环境失败（docker 不可用 / 容器起不来 / 回放报 SQL 错）。

非 mysql / pg 引擎按同一方法论现生成命令，判定标准不变。按引擎替换 `<占位符>`：

```bash
# 两侧各起一个一次性临时库（容器示例；引擎原生临时实例亦可）
docker run -d --name mig-old -e <ADMIN_PW_ENV>=replay -p 127.0.0.1:9301:<DB_PORT> <ENGINE_IMAGE>
docker run -d --name mig-new -e <ADMIN_PW_ENV>=replay -p 127.0.0.1:9302:<DB_PORT> <ENGINE_IMAGE>
# 版本序回放：Repeatable / callback / 散落跳过
for f in "$OLD_DIR"/V*.sql; do <CLIENT> -h127.0.0.1 -p9301 <DB> < "$f"; done
for f in "$NEW_DIR"/V*.sql; do <CLIENT> -h127.0.0.1 -p9302 <DB> < "$f"; done
# 导 schema / data，按引擎归一噪音（示例：AUTO_INCREMENT / DEFINER / PG owner·权限）
<DUMP> --schema-only <DB> > old_schema.sql
<DUMP> --schema-only <DB> > new_schema.sql
diff -u old_schema.sql new_schema.sql   # data 同样两侧各导再 diff；零差异才交付
# 清理
docker rm -f mig-old mig-new
```

## 五、存量库处置指引（交付给团队）

| 库型 | 判据 | 处置 |
| --- | --- | --- |
| 没跑过旧迁移 | 新 clone / CI / 新环境 | 无需处理，启动自动 migrate 基线族 |
| 个人开发本地 | 数据可弃 | `DROP DATABASE` 重建，要留的表先 `mysqldump` 导出 |
| 共享 dev / staging | 数据要留 | 见下方备份回灌 |
| 生产 | 已上线 | 禁整合 |

备份回灌按引擎现生成命令：仅数据 dump（`mysqldump --no-create-info` / `pg_dump --data-only`，自带外键安全顺序）→ drop → migrate 整合文件 → 回灌。

repair 不适用：repair 只对「文件还在、内容变了」的已应用迁移重算 checksum。旧文件整批删除后历史行找不到对应文件，validate 报 applied migration not resolved，repair 不会清理它们。

- 重建库是唯一干净出路。
- 确有不能重建的库，临时通道 `ignore-migration-patterns: "*:missing"` 放行幽灵行：历史失去对账能力，仅限预生产应急，用后待重置。

交接说明模板（占位按项目实际替换，引用项目内文件一律相对项目根，禁绝对路径，说明会进 git / 群聊跨机器读）：

```markdown
## 迁移文件整合说明（YYYY-MM-DD）

- 整合范围：src/main/resources/db/migration 下 V1__~V80__ 共 40 个文件 → 基线族 5 个文件
  （V1__baseline_common / V2__baseline_iam / V3__baseline_order / V4__baseline_billing / V5__baseline_data，终态式）
- 版本链：后续新迁移从 V6__ 起追加；Repeatable R__ 与 callback 未动
- 你的库怎么处理：<按库型填：新 clone / CI 直接启动、本地开发库 DROP DATABASE 重建、共享 dev / staging 备份回灌、生产不整合>
- 回滚兜底：整合前文件已随提交 push，可按对应提交整体回退
- 结构核对：新旧结构一致性已由双库回放 dump 比对验证（schema + data 零差异）
```

## 判例（正反对照）

正例：40 个 V 文件 → touch map 摸底 28 张表 → 划分方案表（common / iam / order / billing 4 域 + 1 数据文件，iam 先于 order，外键依赖），用户拍板终态式 → 生成 4 份干净建表脚本 + 种子数据机械搬运 → 双库回放 schema + data dump 零差异 → 交接说明覆盖三类库处置，后续需求从 V6__ 追加。

反例一：划了域直接手写「干净 DDL」就交付、没跑回放比对。某列默认值在 V9 改过、某索引 V41 删过，终态推导漏叠加，新环境和老开发库结构悄然不一致。

反例二：域文件编号没按外键拓扑序排，order 建表引用还没建的 iam_user，migrate 直接失败。
