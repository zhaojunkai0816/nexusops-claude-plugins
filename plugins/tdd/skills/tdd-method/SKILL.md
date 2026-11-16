---
name: tdd-method
description: 测试驱动开发方法论：红-绿-重构循环（先写失败测试 → 看它失败 → 最小实现 → 看它通过 → 重构）+ 铁律（没有失败测试就不写生产代码）+ 写好测试两原则（命名能抓的 bug、测真东西）+ 反合理化清单 + 修 bug 必先复现。当用户要「TDD、测试驱动、先写测试、red green refactor、红绿重构、给新功能加测试、修 bug 写测试、遗留代码补测试、重构前补测试、单元测试怎么驱动开发」，或提到 TDD、test-first、先测后码、watch it fail、最小实现、看测试失败、后补测试、Test-First vs Code-First 时使用。按脆弱度分层：核心逻辑/算法必 test-first，胶水/CRUD/接口/UI 可 code-first（后补测试要过变异检查）。纯方法论、与语言无关；具体测试写法（JUnit5/pytest/Playwright）查对应插件。不要用于：具体测试写法（查对应插件 java:junit / autotest:pytest-unit-test / autotest:playwright-ui-autotest）、纯覆盖率统计、代码审查、非测试相关任务。
user-invocable: false
---

# tdd-method —— 测试驱动开发方法论

本 skill 给 TDD 的通用方法论：红-绿-重构循环 + 铁律 + 写好测试的原则 + 反合理化纪律。**与语言/框架无关**——具体测试怎么写（JUnit5 用 `@Nested`、pytest 用 `assert`/`raises`、Playwright 用 web-first 断言）由对应插件给，本 skill 不重复。项目特化（测什么/不测什么、分层）也由对应插件与 agent 运行时 Grep 项目现状决定，本 skill 只管"怎么驱动"。

核心原则：**先写测试，看它失败，再写最小实现让它通过。** 没看过测试失败，就不知道它测的是不是对的东西。

**违背规则的字面，就是违背规则的精神。**

## 一、何时用 TDD

**按测试类型分层**（不是所有代码同等待遇——顺序由脆弱度/依赖决定，避免每段代码都全走 TDD 太费时）：

| 代码/测试类型 | 顺序 | 理由 |
| --- | --- | --- |
| 核心逻辑 / 算法 / 复杂业务规则 | **必 Test-First** | 防止 AI 写出"匹配当前实现含 bug"的自欺测试；测试是模具，逼实现适配并替你想边界 |
| CRUD / 简单胶水代码 | 可 Code-First | 逻辑简单、AI 出错率低，TDD 收益 < 成本 |
| 接口测试 | 代码完成后补 | 依赖服务/DB 运行；按实际契约（路由/Schema）生成更准，黑盒 |
| UI / E2E 测试 | 页面渲染后补 | 强依赖 DOM/交互，先有界面才有测试 |
| 重构 | 先补缺失测试再重构 | 回归保护 |

**分层 ≠ 合理化**：问自己"这段是核心逻辑吗？"——有分支/业务规则/算法 → 必须 test-first（铁律）；只是胶水/CRUD → 可 code-first。**后补 ≠ 不补**：单个模块完成能跑后就立刻补对应测试，不拖到交付末；事后补的测试必须能抓真实改动——过变异检查（脑内改生产代码，至少一个测试该失败），否则是自欺测试（见四）。

**其他例外（问用户后再跳）**：一次性原型、生成代码、配置文件。

**存量代码没测试、要重构**：从表征测试钉现状开始，测不动就挖接缝——走法见 [legacy-code-testing.md](references/legacy-code-testing.md)。

> 脑子里冒出"就这次跳过 TDD"——停。分不清是分层还是合理化？问：这段是核心逻辑吗？是 → 回红-绿-重构。

## 二、铁律

```
没有失败测试在前，不写任何生产代码
```

先写了实现再补测试？删掉，从头来。

**没有例外**：
- 别留作"参考"
- 别"改一改"已有实现去对测试
- 别看它
- **删就是删**

从测试出发重新实现。点。

> 铁律适用核心逻辑（有业务规则/分支/算法）。胶水/CRUD/接口/UI 测试按「一、何时用 TDD」分层——事后补测也要过变异检查，否则是自欺测试。

## 三、红-绿-重构

```
RED        写一个最小失败测试
  ↓ 验证失败 → 失败原因对吗？
GREEN      写最小代码让测试通过
  ↓ 验证通过 → 全绿吗？
REFACTOR  清理（保持全绿）
  ↓ 下一个失败测试
```

### RED —— 写失败测试

写**一个**最小测试，展示期望行为。

**要求**：
- 只测一个行为
- 名字清晰描述行为（不是 `test1`）
- 用真东西（除非不可避免才 mock）
- 边界先列全再动手：空/零/null、边界值、特殊字符、非法状态、外部失败（网络/超时/权限）——实现写完再想边界必漏

<Good>
```java
// 名字说清行为、测真东西、只一件事
@Test
@DisplayName("重试失败操作，最多 3 次")
void retry_failedOperation_retries3Times() {
    var attempts = new AtomicInteger();
    var op = (Supplier<String>) () -> {
        attempts.incrementAndGet();
        if (attempts.get() < 3) throw new RuntimeException("fail");
        return "success";
    };

    var result = retryer.retry(op);

    assertThat(result).isEqualTo("success");
    assertThat(attempts.get()).isEqualTo(3);
}
```
</Good>

<Bad>
```java
// 名字含糊、测的是 mock 不是代码
@Test
void retry_works() {
    var mock = mock(Supplier.class);
    when(mock.get())
        .thenThrow(new RuntimeException())
        .thenThrow(new RuntimeException())
        .thenReturn("success");
    retryer.retry(mock);
    verify(mock, times(3)).get();
}
```
</Bad>

### 验证 RED —— 看它失败（强制，不可跳）

```bash
# 跑这一个测试
mvn -q test -Dtest=XxxTest#retry_failedOperation_retries3Times
# 或 pytest unit_tests/test_retryer.py::test_retry_3_times
```

确认失败落在**缺实现**类（不是测试自身错、更不是意外通过）——失败三分类与判定见 [green-strategies.md](references/green-strategies.md) 四：

- 测试**失败**（不是报错/error）、失败信息是预期的、因**功能缺失**而失败（不是拼写错、import 错）

**测试通过了？** 你在测已有行为，改测试。
**测试报错了？** 修掉错误，重跑直到它**正确地失败**。

### GREEN —— 最小实现

写**最简单**的代码让测试通过。三条正路（**Fake It 造假 / 显然实现 / 三角化**，选用判据见 [green-strategies.md](references/green-strategies.md) 一）——一个例子先造假硬编码，两个不同例子出现才三角化出通用实现。

<Good>
```java
String retry(Supplier<String> op) {
    for (int i = 0; i < 3; i++) {
        try { return op.get(); }
        catch (RuntimeException e) { if (i == 2) throw e; }
    }
    throw new IllegalStateException("unreachable");
}
```
刚好够通过
</Good>

<Bad>
```java
String retry(Supplier<String> op, RetryOptions opts) {
    // YAGNI：maxRetries/backoff/onRetry 全是没测过的需求
}
```
过度设计
</Bad>

不要加测试没要求的功能、不要顺手重构别的代码、不要"顺手改进"。

### 验证 GREEN —— 看它通过（强制）

```bash
mvn -q test -Dtest=XxxTest#retry_failedOperation_retries3Times
```

确认：
- 测试通过
- **受影响范围内其他测试也通过**（改动对应测试 + 被改符号的调用方测试；全量回归按交付基线跑，不在每个红-绿循环跑全量）
- 输出干净（无 error、无 warning）

**测试失败？** 修代码，不是修测试。
**其他测试挂了？** 立刻修。

GREEN 走了捷径（硬编码/简化结构）不算错，**捷径留进技术债清单**交 REFACTOR 消化（无测试路径的债是隐藏功能，删）——见 [green-strategies.md](references/green-strategies.md) 三。

### REFACTOR —— 清理

**只在全绿后**：
- 消除重复
- 改名
- 抽辅助方法

**触发器说了算**（圈复杂度>10 / 方法>20 行 / 类>200 行 / 重复>3 行等，命中任一即重构）、改什么按**坏味道→手法映射**、一次一个手法小步走保持全绿——量化触发器、手法清单与大范围改动的安全模式见 [refactoring-triggers.md](references/refactoring-triggers.md)。不加新行为。

### 重复

为下一个行为写下一个失败测试。

## 四、写好测试

写或改任何测试、加 mock、加测试专用辅助前，**必读** [writing-good-tests.md](references/writing-good-tests.md)（全文）——它让测试保持诚实：

- 写测试前先**命名能抓的 bug**（让测试失败的生产改动是什么？是 bug 还是决策？）
- 断言**真行为**，不断言 mock 的存在
- 只有测试用的清理/辅助进测试工具，不进生产类
- mock 前先搞懂被替换方法的真实副作用，只在慢/外部层 mock
- 收尾前做**变异检查**：脑内改动生产代码，每个真实改动至少一个测试该失败。mutator 是必需依赖（探测与用法查 `autotest:quality-metrics` 第一节），对本次改动的核心文件真跑一次，幸存变异体定性后补断言；缺 mutator 即停并引导安装，不用脑内检查代替。
- 交付前跑**质量硬门** `nexusops-rules metrics gate`（CRAP < 10 / 重复 < 0.8；核心逻辑 `--mutation` 要求幸存 0，需 CLI ≥ 2.2.0）：先按 `autotest:quality-metrics` 生成 `.metrics/` 快照，门不过即返工——不以「先过再补」放行，无证据豁免不算过。

**不要加载**：只跑/看测试结果、纯阅读生产代码不涉及写测试时——那场景用不到它。

## 五、常见合理化

| 借口 | 真相 |
| --- | --- |
| "太简单不用测" | 简单代码会坏。写测试 30 秒。 |
| "写完再测" | 事后写的测试一跑就过——证明不了任何东西。可能测错东西、测实现而非行为、漏掉你忘掉的边界。从没看过它失败，就没证明它能抓 bug。先写逼出那次失败。 |
| "事后测试目标一样（重精神不重仪式）" | 事后测试答"它做了什么"；先写测试答"它该做什么"。事后测试被你已写的代码带偏——你验证你记得的用例，不是你本会发现的那批。有覆盖率却没证明测试能工作。 |
| "手动测过了" | 手测是 ad-hoc：没记录覆盖了啥、代码变了没法重跑、压力下易漏。试过=没问题≠全面。自动测试每次跑得一样。 |
| "删了 X 小时太浪费" | 沉没成本——那时间已花。真选择：TDD 重写（高信心）vs. 留着事后补测（低信心、多半带 bug）。留着信不过的代码才是浪费。 |
| "留着当参考，再先写测试" | 你会改它。那还是事后测。删就是删。 |
| "得先探索一下" | 可以。探索完扔掉，用 TDD 重来。 |
| "测起来太难=设计不清" | 听测试的。难测=难用。 |
| "TDD 太慢" | TDD 就是务实路径：commit 前抓 bug、防回归、敢重构。"务实的捷径"=在生产 debug，更慢。 |
| "现有代码没测试" | 你在改进它。给它加测试。 |

## 六、红旗 —— 停下，从头来

出现任一「合理化」（见五的借口表）或以下行为，就是跳了 TDD：

- 测试一跑就过（没看过它失败）
- 说不出测试为什么失败
- 「以后再加测试」/「这次不一样」

**以上全部 = 删代码，用 TDD 重来。**

## 七、修 bug = 先复现

发现 bug？**先写一个复现它的失败测试**，再走红-绿-重构。测试证明修复、防回归。

**绝不无测试修 bug。**

## 八、卡住时

| 问题 | 解法 |
| --- | --- |
| 不知道怎么测 | 写理想 API。先写断言。问用户。 |
| 测试太复杂 | 设计太复杂。简化接口。 |
| 啥都得 mock | 耦合太重。用依赖注入。 |
| setup 巨大 | 抽辅助方法。还复杂？简化设计。 |

## 九、验证清单

收尾前逐条勾：

- [ ] 每个新函数/方法都有测试
- [ ] 实现前看过每个测试失败
- [ ] 每个测试因预期原因失败（功能缺，非测试自身错）
- [ ] GREEN 走了三策略之一（Fake It/显然/三角化），没超前泛化
- [ ] GREEN 的捷径全记入技术债清单（每条有测试路径；跨任务消化的已登记项目 `docs/debt/` 台账并留 `DEBT-` 标记）
- [ ] 为每个测试写了最小实现
- [ ] 受影响测试全部通过（交付基线跑全量；不在每个红-绿循环跑全量）
- [ ] 输出干净（无 error/warning）
- [ ] 测试用真东西（不可避免才 mock）
- [ ] 边界与异常都覆盖
- [ ] 重构触发器核过（圈复杂度/方法/类长度），命中的已按手法清单处理
- [ ] 做过变异检查（脑内改动生产代码，有测试该失败）

勾不全？跳了 TDD。从头来。

## 十、最终规则

```
生产代码 → 先有失败测试
否则      → 不是 TDD
```

未经用户许可，无例外。
