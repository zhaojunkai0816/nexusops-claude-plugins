---
name: jacoco
description: JaCoCo Java 覆盖率。当用户要「跑 Java 覆盖率/看 JaCoCo 报告/加覆盖率门禁/覆盖率不下降/ratchet/ jacoco:check/目标 site jacoco」，或提到 jacoco、target/site/jacoco、jacoco.csv、覆盖率阈值时使用。纯覆盖率。
user-invocable: false
---

# jacoco -- JaCoCo 覆盖率

## 这个 skill 解决什么

指导用 JaCoCo 看后端 Java 单元测试覆盖率、跑报告、设门禁。

## 接入

JaCoCo 接入项目父 pom（若项目有共享 base 则在其 pom），所有 Java 模块继承，`mvn test` 自动在 `target/site/jacoco/` 生成报告。

若项目未接入，在父 pom 加 `jacoco-maven-plugin`（prepare-agent + report goal），子模块自动继承。

## 跑报告

```bash
# 跑测试 + 出报告（按项目实际 pom 路径）
mvn -f <项目模块 pom 路径> test

# 看 HTML 报告（按类/方法/行/分支，高亮未覆盖行）
open <项目模块路径>/target/site/jacoco/index.html

# 看 CSV（便于脚本聚合多模块）
cat <项目模块路径>/target/site/jacoco/jacoco.csv
```

## 报告读法

- **行覆盖**：哪些代码行被执行
- **分支覆盖**：if/switch 分支走了几条（比行覆盖更严）
- **高亮**：红色未覆盖、绿色已覆盖、黄色部分分支
- 按类/方法/行/分支四级下钻，定位未覆盖的具体代码

## 门禁策略：ratchet（不下降）

**核心原则**：新增或修改的服务类，其覆盖率**不得下降**。

不追求全模块统一阈值——0 测试模块强行设阈值会阻挡"第一个测试"落地：
- 一个大模块加一个测试，bundle 覆盖率仍可能 <1%
- 硬阈值反而 fail，逼人放弃

**ratchet 做法**：记录当前覆盖率基线，后续只要求"不低于基线"，已覆盖的代码不能丢覆盖，新代码鼓励补测但不阻断。

## 临时阈值（成熟模块）

需要对某成熟模块强制阈值时，临时跑（未常驻）：

```bash
mvn -f <module>/pom.xml jacoco:check -Djacoco.minimum=0.5
```

待 domain/biz 整体到 ~40% 再考虑常驻硬阈值。

## 与 Gate3 的关系

Gate3（覆盖率验证门禁）用 JaCoCo 报告做证据：
- 新增/修改服务类覆盖率不下降（ratchet）
- 报告路径作为 Gate3 通过证据

## Checklist

- [ ] 父 pom 已接入 `jacoco-maven-plugin`（prepare-agent + report）。
- [ ] `mvn test` 通过且 `target/site/jacoco/` 报告生成。
- [ ] 被测类覆盖率不低于基线（ratchet）。
- [ ] 报告路径记录到 Gate3 证据。

## 相关

- 覆盖率深分析（存库/对比/趋势/补测建议）：`jacoco-cli` 及同插件 `ai-feedback-loop` / `suggest-tests` 等
- Gate3 覆盖率门禁：见上「与 Gate3 的关系」段
- 工具本体：`nexusops-jacoco-cli`（Java CLI + Node MCP）