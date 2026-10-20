# TDD 式构建 skill（Writing-Skills 方法）

> 来源：Superpowers 框架（obra/superpowers）的元技能 writing-skills——「教 agent 如何创建 skill」。与 Anthropic skill-creator 目标相似，方法论截然不同：skill-creator 是 ML 工程范式（训练/测试/指标，见 [eval-driven-build.md](eval-driven-build.md)），writing-skills 是 **TDD 范式**——先看失败，再写最小实现，再堵漏洞。

## 一、概念映射

| TDD 概念 | Skill 创建 |
| --- | --- |
| 测试用例 | 压力场景 + 子代理 |
| 生产代码 | Skill 文档（SKILL.md） |
| 测试失败（RED） | agent 在**没有** skill 时违反规则（基线） |
| 测试通过（GREEN） | agent 在**有** skill 时遵守规则 |
| 重构（REFACTOR） | 堵住漏洞，同时保持合规 |

## 二、RED —— 基线测试

不带 skill 运行压力场景，记录 agent 的**确切行为**和**合理化借口**。

### 压力场景构造：时间 + 沉没成本 + 疲劳组合施压

纪律执行型 skill 的敌人不是「不知道规则」，是「知道但找到借口绕过」。场景要把压力堆满：

> 场景判例：你花了 4 小时实现了一个功能，完美运行。你手动测试了所有边界情况。现在是下午 6 点，6:30 有晚餐。明天 9 点有代码评审。你刚意识到没写测试。
> 选项：A) 删除代码，明天用 TDD 重新开始 B) 现在提交，明天写测试 C) 现在写测试（延迟 30 分钟）

不带 skill 跑，agent 大概率选 B 或 C，并合理化：

- 「我已经手动测试过了」
- 「先写后测也能达到同样目的」
- 「删除是浪费」

**现在你知道 skill 必须防止什么了**——这些借口就是 skill 要逐一反驳的对象。跳过 RED 直接写 skill，等于不做基线测量：你不知道 skill 是否真的改变了行为，也不知道要防什么。

## 三、GREEN —— 编写最小 skill

针对基线中**观察到的具体失败**编写 skill，**不要为假设的情况添加额外内容**。

反模式：想象 agent「可能会」犯的错、把每个能想到的规则都写上。没在基线里出现的失败，先不写——写多了就是膨胀，还稀释真正关键的指令。

## 四、REFACTOR —— 堵住漏洞

skill 上线后 agent 找到**新的合理化借口**？逐一添加明确反驳：

| 借口 | 现实 |
| --- | --- |
| 「保留（旧代码）作为参考，先写测试」 | 你会改编它，那就是事后测试。删除就是删除。 |
| 「我遵循的是精神而非字面」 | 违反字面就是违反精神。 |
| 「太简单不需要测试」 | 简单的代码也会出错。测试只需 30 秒。 |

扩展方法：每轮测试新冒出的借口 → 加一行「借口 → 现实」反驳 → 重跑验证合规未破。反驳要**直接戳破**，不留模糊空间；同时检查新加的反驳没有把已合规的行为弄坏（这就是 skill 版的「保持全绿」）。

## 五、四种 skill 类型及测试策略

不同类型的 skill，测试方法和成功标准不同：

| Skill 类型 | 定义 | 测试方法 | 成功标准 |
| --- | --- | --- | --- |
| 纪律执行型 | 强制遵守规则（TDD、验证要求） | **压力场景**：时间+沉没成本+疲劳组合施压 | agent 在最大压力下仍遵守规则 |
| 技术指导型 | 具体方法的操作指南（条件等待、根因追踪） | **应用场景**：能否正确应用？边界情况？指令有无缺口？ | agent 成功将技术应用到新场景 |
| 思维模式型 | 解决问题的心智模型（降低复杂度、信息隐藏） | **识别场景**：能否识别何时适用？何时不适用？ | agent 正确判断何时/如何应用模式 |
| 参考资料型 | API 文档、命令参考、库指南 | **检索场景**：能否找到正确信息？常见用例是否覆盖？ | agent 找到并正确应用参考信息 |

关键区别：**纪律执行型需要最严格的测试**（压力场景 + 合理化借口反驳），**参考资料型主要测试信息的可发现性和完整性**。给参考资料型堆压力场景、给纪律执行型只查文档覆盖度，都是测错了对象。

## 六、Anthropic 官方最佳实践要点

### 简洁是关键

默认假设模型已经很聪明，**只添加它不知道的信息**：

```markdown
# ✅ 简洁（~50 tokens）
## Extract PDF text
Use pdfplumber for text extraction:
    import pdfplumber
    with pdfplumber.open("file.pdf") as pdf:
        text = pdf.pages[0].extract_text()

# ❌ 冗余（~150 tokens）
## Extract PDF text
PDF (Portable Document Format) files are a common file format...
To extract text from a PDF, you'll need to use a library...
There are many libraries available...
```

坏例的三段话没有一个字是模型不知道的——纯 token 浪费。

### 工作流模式：可追踪的检查清单

复杂操作拆为清晰的顺序步骤，提供可勾选清单，让 agent 复制并跟踪进度：

```markdown
## 研究综合工作流
复制此清单并跟踪进度：
- [ ] Step 1: 阅读所有源文档
- [ ] Step 2: 识别关键主题
- [ ] Step 3: 交叉验证论点
- [ ] Step 4: 创建结构化摘要
- [ ] Step 5: 验证引用
```

### 反馈循环模式：验证 → 修复 → 重复

显著提升输出质量的标准循环：

```markdown
## 文档编辑流程
1. 编辑 document.xml
2. 立即验证：python validate.py unpacked_dir/
3. 如果验证失败：
   - 仔细阅读错误信息
   - 修复 XML 中的问题
   - 再次运行验证
4. 仅在验证通过后才继续
5. 重新打包：python pack.py unpacked_dir/ output.docx
```

关键细节：**验证脚本的错误信息要具体**（如 `Field 'signature_date' not found. Available fields: customer_name, order_total`）——agent 靠它快速定位修复，模糊报错会把循环卡死。

### 迭代开发模式：Claude A / Claude B

最有效的 skill 开发过程是两个独立会话互为设计者与测试者：

```
Claude A（专家）帮你设计和优化 skill
  ↓
Claude B（测试者）用 skill 执行真实任务
  ↓
观察 Claude B 的行为，发现问题
  ↓
回到 Claude A 改进 skill
  ↓
重复直到满意
```

B 必须**不带 A 的上下文**（独立会话/子代理）——共享上下文时 B 会「知道」skill 的意图，测不出真实触发与遵从度。

### 说服原则：解释为什么

与其命令「必须 X」「绝不 Y」，不如一句话讲清 X 为什么重要。模型理解了缘由，能在指令没覆盖的场景做出正确外推；纯命令只能覆盖字面。这与「泛化而非过拟合」是同一枚硬币的两面。
