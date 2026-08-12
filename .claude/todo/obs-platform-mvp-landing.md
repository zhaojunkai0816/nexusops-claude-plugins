# MVP 落地：obs-platform V1（数据管道打通）

> 迭代计划见 [[obs-platform-iteration-plan]]。本文档是 V1 的具体落地：范围、项目结构、表结构、采集、接口、页面、任务清单、验收。
> 技术栈：Java 21 + Spring Boot 3 + MyBatis-Plus + SQLite；React（Vite + TS + antd + ECharts）。
> 平台代码放独立仓库 `nexusops-observability`（内网 git，不进本 marketplace 仓库）。

## V1 范围

**做**：
- 采集：各项目 `.claude/observation/logs/`（skill-usage / edits / prompts）+ git 元数据（commit 节奏）
- 聚合：SQLite 存储，幂等可重跑
- 指标 API：跨项目 skill 使用热度 / 趋势 / commit 节奏 / 项目对比 / 总览
- 前端：组织级仪表盘（热度表 + 趋势图 + commit 节奏 + 项目对比矩阵）
- 部署：内网单机，Spring Boot 托管前端静态资源，cron 定时采集

**不做**：交付侧指标（V2）、登录/权限（聚合即匿名）、实时、反馈闭环（V3）。

## 项目结构

```
nexusops-observability/
├── backend/                          # Spring Boot 3 + MyBatis-Plus
│   └── src/main/java/com/nexusops/obs/
│       ├── ObsApplication.java
│       ├── controller/               # REST API
│       ├── service/                  # 指标计算（按周聚合/去重/脱敏）
│       ├── mapper/ + entity/
│       └── ingest/                   # 日志行解析 + git 元数据采集
├── collector/                        # 采集脚本（独立 cron 跑）
│   ├── obs-config.yaml               # 治理配置（白名单/敏感度/留存）
│   ├── collect-logs.sh               # 同步各项目 obs 日志 → 调 ingest API
│   └── collect-git.py                # 对注册项目跑 git log → 调 ingest API
├── frontend/                         # Vite + React + TS + antd + ECharts
│   └── src/
│       ├── api/                      # axios 封装
│       └── pages/ Overview / SkillUsage / Projects
└── deploy/                           # systemd unit + 部署说明
```

## 数据模型（SQLite，V1 五张表）

| 表 | 字段 | 说明 |
| --- | --- | --- |
| `obs_project` | id, name, repo_path, team, sensitivity(normal/sensitive), enabled | 白名单注册表，只采这里面的项目 |
| `skill_usage` | id, project_id, ts, session_id, skill_name | 来自 skill-usage.log |
| `edits` | id, project_id, ts, session_id, tool, file_path | sensitive 项目入库前路径只留一级目录 |
| `prompts` | id, project_id, ts, session_id, prompt_hash, prompt_len | 只存 hash + 长度，不存明文 |
| `commit_meta` | id, project_id, committed_at, author, insertions, deletions | 来自 git log |

**幂等**：ingest 按 (project, 来源文件, 行内容 hash) 去重；重跑不产生重复行。

## 采集方案

- 原料现成：obs-capture.sh 已产 4 类日志（`ts | 事件 | session | ...` 管道分隔，见 `plugins/ainmm/skills/ainmm-observation/references/scripts/obs-capture.sh`）。
- `collect-logs.sh`（cron 每天/每周）：从各项目同步 logs 目录（同机直接扫，异机 rsync/scp）→ 解析行 → `POST /api/ingest/logs`。
- `collect-git.py`：对 `obs_project` 里 enabled 的项目跑 `git log --pretty=format:'%h|%ad|%an|%s'` → 解析 → `POST /api/ingest/git`。
- 治理：只采白名单项目；`sensitivity: sensitive` 项目路径脱敏；留存超 `retention_days` 清理。

## 后端接口（V1）

| 接口 | 作用 |
| --- | --- |
| `GET /api/projects` | 项目列表（白名单内） |
| `GET /api/overview?from&to` | 总览卡片：活跃项目数 / skill 调用总量 / commit 总量 / 环比 |
| `GET /api/metrics/skill-usage?from&to&project` | skill 热度表：skill × 项目覆盖数 × 调用次数，按周聚合 |
| `GET /api/metrics/skill-trend?from&to&granularity=day\|week` | 趋势序列（ECharts 折线） |
| `GET /api/metrics/commits?from&to&granularity` | commit 节奏：按周/天 commit 数 + 活跃项目 |
| `GET /api/metrics/project-matrix?from&to` | 项目 × skill 矩阵（热力图） |
| `POST /api/ingest/logs`、`POST /api/ingest/git` | 采集端推送入口（幂等） |

指标口径：按周聚合、跨项目合计 + 按项目筛选、sensitive 项目脱敏后参与聚合、样本过小（单项目单人）标「样本不足」。

## 前端页面（V1）

- **Overview**：顶部卡片（活跃项目 / skill 调用 / commit）+ ECharts 双折线（skill 调用 & commit 按周趋势）。
- **SkillUsage**：热度表（排序 / 项目过滤 / 时间范围）+ 柱状图。
- **Projects**：项目 × skill 热力矩阵 + 项目对比表。
- 时间范围选择：近 7 / 30 / 90 天。

## 任务分解

**阶段 A · 基建**
- [ ] 建 `nexusops-observability` 独立仓（内网 git，Java + React monorepo）
- [ ] Spring Boot 3 骨架 + MyBatis-Plus + SQLite 依赖，`mvn spring-boot:run` 能起
- [ ] Vite + React + TS + antd + ECharts 脚手架，连后端能通
- [ ] `obs-config.yaml` 治理配置模板（白名单 / sensitivity / owner / retention_days）+ 读配置

**阶段 B · 数据层**
- [ ] 五张表建表 + 迁移脚本（SQLite）
- [ ] `POST /api/ingest/logs`：解析管道分隔行 → skill_usage / edits / prompts，幂等去重
- [ ] `POST /api/ingest/git`：解析 git log 行 → commit_meta
- [ ] sensitive 项目路径脱敏逻辑 + 留存清理（retention_days）

**阶段 C · 指标 API**
- [ ] `GET /api/overview` 总览聚合
- [ ] `GET /api/metrics/skill-usage` 热度表（按周聚合 + 项目覆盖）
- [ ] `GET /api/metrics/skill-trend` 趋势序列
- [ ] `GET /api/metrics/commits` commit 节奏
- [ ] `GET /api/metrics/project-matrix` 项目 × skill 矩阵
- [ ] 样本不足标注 + 口径文档

**阶段 D · 前端**
- [ ] Overview 页（卡片 + 双折线）
- [ ] SkillUsage 页（热度表 + 柱状图 + 筛选）
- [ ] Projects 页（热力矩阵 + 对比表）
- [ ] 时间范围选择 + 空数据态

**阶段 E · 部署联调**
- [ ] Spring Boot 托管前端静态资源，内网机一个 jar 跑通
- [ ] cron 定时采集（collect-logs.sh + collect-git.py）注册，重跑幂等验证
- [ ] 用 2-3 个真实项目（含 1 个 sensitive）数据验收组织级视图

## 里程碑与验收

| 里程碑 | 验收标准 |
| --- | --- |
| M1 数据进库 | obs 日志 + git log 进 SQLite，重跑无重复行 |
| M2 指标可信 | 5 个 API 返回真实项目数据，口径有文档、样本不足有标注 |
| M3 看板可见 | 浏览器渲染组织级视图（热度/趋势/对比矩阵） |
| M4 内网跑 1-2 周 | cron 自动采集无故障，报告能看趋势 |

## 风险与待确认

- **日志同步方式**取决于各项目是否同一内网机/异机 → 落地时先确认采集拓扑。
- **V1 SQLite → V2 Postgres** 迁移成本：五张表结构简单，迁移脚本一次性，可控。
- **git 元数据跨机采集**：异机项目需 git 只读访问（SSH key），部署时配置。
