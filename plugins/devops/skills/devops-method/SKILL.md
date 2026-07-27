---
name: devops-method
description: DevOps 交付方法论：本地部署验证、CI/CD 流水线编排、容器化、覆盖率导出。当需要部署/起栈验证/CI-CD/覆盖率时使用；项目部署命令与架构读项目本地 CLAUDE.md/Taskfile.yml/.claude/rules/local-deployment.md。
---

# devops-method —— DevOps 交付方法论

本地部署验证、CI/CD 流水线编排、容器化、覆盖率导出的通用方法论。供 `devops-engineer` agent 与直接做部署/CI 工作时参照。

## 一、部署方式发现

不假定项目用某套固定命令，先**发现**项目部署方式：

1. 查项目 `CLAUDE.md` 的部署/task 说明。
2. 查 `Taskfile.yml`（或 `Makefile`/`package.json scripts`）的部署相关 task。
3. 查 `deploy/` 目录或项目根的 `docker-compose*.yml`/`Dockerfile`。
4. 据发现结果确定起栈命令与脚本名，**不写死**项目专属命令。

## 二、健康验证（Gate4 思路）

起栈后验证"后端在跑"，按项目实际判定（不假定端口/容器名）：

- 容器/进程状态：`docker compose ps` 都 healthy，或进程在跑。
- 健康端点：项目约定的健康检查端点可访问。
- 关键依赖就绪：DB/MQ/缓存等关键依赖可达（用各依赖自带的客户端/健康命令验证连通，具体命令以项目本地 `local-deployment.md` 为准）。
- 多架构分流：若项目有多架构（arm64/amd64）镜像分流，确认用了匹配本机的镜像。

## 三、CI/CD 编排原则

按 **构建→测试→部署** 顺序编排，每步可独立验证：

1. **构建**：产 artifact（jar/镜像等），多架构则分流构建。
2. **测试**：起栈→跑测试→收结果（接口/单测/覆盖率）。
3. **部署**：按项目方式（compose 全栈或 standalone），保留需保留的状态（如某些项目部署时保留 MQ 不重建）。
4. 失败任一步骤阻断后续，不串糖葫芦。

## 四、覆盖率

若项目支持覆盖率导出：

1. **部署**：先按项目方式起栈。
2. **跑测试**：用项目测试命令跑（接口/单测）。
3. **导出**：按项目覆盖率工具（jacoco/coverage.py 等）导出报告，输出报告路径。

不支持覆盖率的项目跳过此步，不强行套工具。

## 五、何时读项目本地规则

部署是**项目专属**最强的领域，通用方法论只给框架，具体命令与架构读项目本地：

- `.claude/rules/local-deployment.md`（项目部署架构、compose vs standalone、保留策略）——**以项目本地版为准**，先确认存在再读，缺失按项目实际处理。
- `.claude/rules/verification-gates.md` Gate4、`.claude/rules/versioning.md`——先确认存在再读。
- `CLAUDE.md`/`Taskfile.yml`——项目 task 命令真相源，不凭记忆写命令名。
