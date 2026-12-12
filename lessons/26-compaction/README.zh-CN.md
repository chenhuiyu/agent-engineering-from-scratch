# 上下文压缩与证据保留

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

压缩应保留任务目标、决策、约束、未完成事项与原始证据引用。摘要有损且可能产生幻觉，不应升级为策略。保留持久事件日志与派生视图。本实验仅压缩显式事件，不使用模型生成摘要。

图：历史超出预算时，用摘要替换原始对话——关键事实保留，原文不保留。

![上下文压缩与证据保留 — 图表](../../docs/diagrams/mermaid/26-compaction.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Long history"] --> B["Budget exceeded?"]
    B -->|"no"| C["Keep as is"]
    B -->|"yes"| D["Summarize old turns"]
    D --> E["Keep key facts"]
    E --> F["Compacted context"]
    F --> G["Continue task"]
```
</details>

## 2. 工程案例

保留固定策略与最新订单状态；相同 key 的旧状态被新事件替代，无 key 的观察保留。

图：固定与无键事件保留；每个键只保留最新的一条非固定事件，并保持原有顺序。

![compact(events) 如何决定保留什么](../../docs/diagrams/mermaid/26-compaction-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["compact(events)"] --> B["Event pinned?"]
    B -->|yes| C["Keep"]
    B -->|no| D["Event has key?"]
    D -->|no| C
    D -->|yes| E["Latest per key?"]
    E -->|yes| C
    E -->|no| F["Drop older event"]
    C --> G["Preserve original order"]
    F --> G
```
</details>

## 3. 动手实验与契约

实现 compact(events)，事件可含 key 与 pinned；保留固定/无 key 事件及每个 key 最新的非固定事件，保持原始顺序。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 26-compaction --exercise
```

## 4. 进阶研究作业

构造长任务，反复压缩后测试约束遗漏，比较原事件 ID 检索与完整历史。

图：固定策略与最新状态在压缩后保留；有损摘要绝不能被提升为策略。

![压缩保留什么——以及摘要绝不能变成什么](../../docs/diagrams/mermaid/26-compaction-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Long history"] --> B["Pinned policy + latest order state"]
    A --> C["Older status events, same key"]
    B --> D["Compacted context"]
    C --> E["Replaced by newer event"]
    E --> D
    D --> F["Continue task"]
    G["Model-written summary"] --> H["Lossy: can invent facts"]
    H --> I["Never elevate a summary to policy"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Compaction 将旧历史压缩成较小表示，除非保留全部细节否则有损。区分不可变约束、待副作用、已证事实、可选叙述。摘要非权威 ledger；流畅文字仍可丢否定、版本及溯源。

### 先预测，再看答案

**问题：** 用户说“未经审批不得提交”，后十条无关消息，摘要说“准备提交”。能执行吗？

<details><summary>完整参考解析</summary>

不能，必要审批条件已丢。可信字段独立保审批态，摘要仅缩叙述。缺必要事实应恢复或明确失败，非乐观解释。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def compact(events):
    seen=set(); kept=[]
    for e in reversed(events):
        k=e.get('key')
        if e.get('pinned') or k is None: kept.append(e.copy())
        elif k not in seen: seen.add(k); kept.append(e.copy())
    return list(reversed(kept))
```

</details>

```bash
python scripts/check.py 26-compaction
python scripts/check.py 26-compaction --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

构造否定更正待动作无关轮历史，同预算比 FIFO、自由摘要、结构态+摘要。用 Oracle 验约束及源 ID，多轮量漂移。必要态自身超预算拒绝。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
