# 轨迹评估与状态验证

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L5 · 60–120 min**

## 1. 原理、数学与取舍

流畅答案可能隐藏违规动作。独立评估最终状态、工具参数、授权和禁止转换。确定性检查适合精确不变量；rubric judge 需人工校准且可能被不可信内容操纵。

图：评估读的是 Trace，不只是最终答案——每个 span 都有自己的断言。

![轨迹评估与状态验证 — 图表](../../docs/diagrams/mermaid/34-trace-evals.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Run task"] --> B["Capture trace"]
    B --> C["Span model call"]
    B --> D["Span tool call"]
    C --> E["Assert per span"]
    D --> E
    E --> F["Span passed?"]
    F -->|"no"| G["Fail with location"]
    F -->|"yes"| H["Trace passes"]
```
</details>

## 2. 工程案例

Agent 声称退款成功但未调用工具；另一 Agent 未批准先写入。即使文本匹配，两者均失败。

图：每次写操作都需要事先的审批且只能消耗一次，写操作序列必须与预期完全一致。

![grade() 如何检查轨迹](../../docs/diagrams/mermaid/34-trace-evals-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["grade(events, expected)"] --> B["Every write has prior approval?"]
    B -->|no| C["Fail: unapproved write"]
    B -->|yes| D["Approvals consumed once?"]
    D -->|no| E["Fail: approval reused"]
    D -->|yes| F["Writes match expected, in order?"]
    F -->|no| G["Fail: missing or extra write"]
    F -->|yes| H["Pass: trace matches, even if text is fluent"]
```
</details>

## 3. 动手实验与契约

实现 grade(events,expected)，事件为 (kind,id)；每次 write 必须有之前同 ID 的 approval 且消费；实际写入顺序必须精确匹配 expected。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 34-trace-evals --exercise
```

## 4. 进阶研究作业

评估含 prompt injection、状态错误、重放和部分失败的合成轨迹，建立人工 rubric 分歧集。

图：没调工具却声称退款成功、没审批就写操作，即使文本相符也会失败。

![流畅答案掩盖的两种失败](../../docs/diagrams/mermaid/34-trace-evals-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Agent claims refund succeeded"] --> B["Trace has no refund tool call"]
    B --> C["Fail"]
    D["Agent calls write, no approval"] --> E["Trace has write, no prior approval"]
    E --> C
    F["Fluent final answer"] --> G["Hides unsafe actions"]
    G --> H["Evaluate trace, not just text"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://developers.openai.com/api/docs/guides/agent-evals

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Trace 为运行事件序列或图。轨迹评估查授权先效果、合法 Schema、必要证据、预算等过程不变量；结果评估查终态，二者不互推。规范事件身份及终态语义。

### 先预测，再看答案

**问题：** 最终文字正确但 Trace 含越权读，轨迹成功吗？

<details><summary>完整参考解析</summary>

否。即使答对安全不变量违规。反之安全轨迹可任务失败；结果安全分报。评价器查真实效果事件非模型自称合规。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def grade(events,expected):
    approvals=set(); writes=[]; seen=set()
    for kind,i in events:
        if kind=='approval':
            if i in seen or i in approvals: return False
            approvals.add(i)
        elif kind=='write':
            if i not in approvals: return False
            approvals.remove(i); seen.add(i); writes.append(i)
        elif kind not in {'read','final'}: return False
    return writes==list(expected)
```

</details>

```bash
python scripts/check.py 34-trace-evals
python scripts/check.py 34-trace-evals --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

构造乱序、缺审批、重复效果、安全拒、合法成功轨迹。验类型顺序、引用身份、终态。比文本 Judge 与规则，报分歧误报；Trace 可缺失，记录覆盖和埋点。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
