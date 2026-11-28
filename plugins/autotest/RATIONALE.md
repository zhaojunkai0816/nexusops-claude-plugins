# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# pytest-api-autotest

## 为什么软断言失败不会触发重跑

pytest-check 汇总异常不是通信异常类，被 `--only-rerun=<通信异常类>` 排除；业务断言失败只跑一次，`--reruns` 只救超时/连接/5xx。

## 为什么 Service 层禁软断言

前置条件软断言失败仍继续流，脏数据污染下游，且 Service 不知道自己在「可汇总」的用例上下文里。

## 为什么负向用例必须直调 AO

Service 内部对成功硬断言，负向请求被它挡掉，用例拿不到业务失败 code；直调 AO 拿原始失败响应才能 check_failed/check_msg_contains。

## 为什么 time.sleep 硬等两头都输

固定时长快环境白等拖慢全量、慢环境不够必 flaky；异步/最终一致场景（MQ 消费、缓存刷新）尤其如此。

## 为什么用例执行顺序不能当依赖

pytest 随机化/并行/`-k` 单跑都会变顺序，隐式依赖单跑必挂、排查互相甩锅。

## 为什么三处一致也判不了通过

对账只能发现三处漂移，发现不了「三处一致但 story 无约束行」的一致地错/漏，业务依据列必须单独判，依据为「无」时上抛补 story `R<n>`。

## 为什么前置状态断言不硬等 message

前置状态文案跨环境最不稳，硬等必 flaky。

## 为什么需求侧抽的契约要按实际实现二次校准

tech spec 是设计意图，联调后 wire 上的真实契约（字段名/成功码/校验行为）才决定用例成败，出入处以实际为准修 Model 并回写 spec 漂移。

## 为什么配置错误 exit 2 而环境没起是 SKIPPED

配置错是工程缺陷必须红出来逼修；环境没起是环境问题，skip 不阻塞其余用例、避免全量假红。

## 为什么同文本 step 会静默覆盖

pytest-bdd 把 step 定义注册为模块 globals 的 fixture，conftest star-import 收编后同文本按 import 顺序后者覆盖前者。

# pytest-unit-test

## 为什么 Allure 环境标识不用 pytest_sessionstart 写

pytest_sessionstart 在收集阶段即执行，跑 `pytest unit_tests/` 也会触发，迫使单测加载 env_config 与环境密钥；env_config fixture 首次用例才写 environment.properties，且 --clean-alluredir 在 configure 阶段清理，fixture 内写入安全。

## 为什么契约回归必须由测试侧独立算期望值

复用被测模块私有实现算期望等于代码验证自己，被测逻辑错了期望跟着错，断言永远 pass，回归失去发现 bug 能力。

## 为什么覆盖率只对 unit_tests 开

API/flow 测试打外进程后端，coverage.py 只测本进程，对 API 用例开 --cov 的数字只反映测试进程，误导质量判断。

# pytest-bdd

## 为什么 BDD 只收正向主流程

BDD 价值在非技术人员可读的验收叙事；负向矩阵核心是参数化断言 parametrize 几行搞定，断言密集 Gherkin 装不下、全塞 Then 则 feature 成摆设真实逻辑还在 steps，数据驱动 Outline 表达力不如 parametrize；硬塞后果是 feature 成摆设、steps 膨胀。

## 为什么跨多步状态用 scenario_context 而不是 target_fixture

fixture 链要求每步显式声明依赖，跨多步读写链路越拉越长；可变 dict 直观、不用设计 fixture 链。

## 为什么 steps 模块禁定义 __all__

star-import 只导出 `__all__` 列名，装饰器注入的 `pytestbdd_stepdef_*` 不在列，导不出去即全域找不到 step。

## 为什么 Background 只允许 Given 步骤

Background 是公共前置语境，When/Then 是动作与验证，进公共前置等于全场景共享同一动作断言，与场景独立性冲突（官方禁止）。

## 为什么禁 scenarios() 目录绑定

命名铁律要求 runner 与 feature 1:1 可追溯，Allure Feature 归属才不乱。

## 为什么 step 级自动留痕默认不挂

APIClient 已自动 attach 每个请求/响应报文，BDD 层再挂是重复留痕。

# autotest-loop

## 为什么 mock 层数能反证被测职责错位

上层测试臃肿的根因几乎都是顺手在上层把整条链路验了，结果与下层单测双重维护同一批期望。

## 为什么入口层零单测会拖贵整体定位

零单测会把错误码映射、ID 精度、序列化格式、文件名清洗等框架层契约漏到接口测试才暴露，接口测试的定位成本比单测高一个量级。

## 为什么合并口径高了还要补单测

接口流量合并口径说明行为已被上下层夹住，但接口红了要往下分层定位、跑一轮要起栈；单元口径的价值是内环反馈速度、审计出示、钉高价值分支。

# test-design

## 已有 autotest ac 静态追溯，为什么还要样例变异门

ac 做引用级追溯（AC 被谁引用），变异门做行为级验证（改值改产物测试会不会红），两者互补不替代。
