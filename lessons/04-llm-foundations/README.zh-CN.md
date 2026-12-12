# LLM 基础与结构化输出

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

自回归模型按 p(x_t|x_<t) 生成 token。温度 T 改变 softmax 分布而非事实正确率。上下文包括指令、历史、工具定义及输出。Schema 只能保证结构，不能保证语义正确或授权合法。

图：模型只提出结构化输出，解析、校验与授权是应用自己负责的独立步骤。

![LLM 基础与结构化输出 — 图表](../../docs/diagrams/localized/04-llm-foundations.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Prompt"] --> B["Model"]
    B --> C["Structured output"]
    C --> D["Parse"]
    D --> E["Validate schema"]
    E --> F["Authorize action"]
    F -->|"allowed"| G["Execute"]
    F -->|"denied"| H["Refuse"]
```
</details>

## 2. 工程案例与运行机制

客服分类器返回 intent 和 confidence。即使 confidence=0.99，也不能直接批准退款。

图：指令、历史、检索事实和工具 schema 共用一份预算，输出空间要提前预留。

![上下文预算里都算什么 — 图表](../../docs/diagrams/localized/04-llm-foundations-2.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Context budget"] --> B["System instructions"]
    A --> C["Conversation history"]
    A --> D["Retrieved facts"]
    A --> E["Tool schemas"]
    A --> F["Reserved output space"]
    B --> G["One model call"]
    C --> G
    D --> G
    E --> G
    F --> G
```
</details>

## 3. 动手实验

实现 parse_triage(text)，字段只能有 intent 和 confidence；intent 属于 billing/shipping/other；confidence 是 0 到 1 的有限数值，不接受 bool。

先阅读 [exercise.py](exercise.py) 与 [test_lab.py](test_lab.py)，写下输入、输出、不变量和错误路径，再实现练习。不要先复制答案。

```bash
python scripts/check.py 04-llm-foundations --exercise
```

完成后对照 [solution.py](solution.py)，解释每个分支存在的原因。

## 4. 进阶作业

比较不同温度的结构合法率、准确率和校准误差；解释为何模型自报置信度不是概率保证。

## 5. 验收与面试

- 给出正常、边界、失败各一个例子并新增测试。
- 解释这个实现的时间与空间复杂度、适用范围与生产缺口。
- 写一份简短设计决策记录：方案、替代方案、代价、监控指标。

图：intent 只能是 billing、shipping 或 other，confidence 须是 [0,1] 内的有限数且不是布尔值；即使是有效的高置信度输出，也不等于退款许可。

![先校验分诊输出，再单独授权 — 图表](../../docs/diagrams/localized/04-llm-foundations-3.zh-CN.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Model JSON: intent, confidence"] --> B["Parse"]
    B --> C["intent in billing, shipping, other?"]
    C -->|"no"| D["Reject"]
    C -->|"yes"| E["confidence finite in 0 to 1, not bool?"]
    E -->|"no"| D
    E -->|"yes"| F["Valid output"]
    F --> G["Authorization is separate"]
    G --> H["High confidence is NOT permission"]
    F --> I["Refund needs business approval"]
```
</details>

## 6. 延伸学习


- [OpenAI building agents](https://developers.openai.com/tracks/building-agents)
- [JSON Schema](https://json-schema.org/learn/getting-started-step-by-step)
- [Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)

## 运行

两种运行方式：在仓库根目录用 `python scripts/check.py 04-llm-foundations` 本地运行，或点击顶部的 **Open in Colab** 徽章直接在浏览器里运行交互式笔记本，无需配置。笔记本画出同一组 logits 在温度 0.7、1.0、1.5 下的 softmax 概率，以及每 1,000 次分诊调用在不同模型档位的成本。

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Tokenizer 将文字转 ID；模型按前缀给下 token logits。Softmax 转分布，解码算法选 token，反复直到停止。结构化输出约束语法不保证事实或授权；校验执行在模型外。

### 先预测，再看答案

**问题：** logits [2,1] 的 Softmax 概率是多少？合法 JSON 能证明订单状态吗？

<details><summary>完整参考解析</summary>

减2，权重 [1,e^-1]，概率约 [.731,.269]。JSON 仅可解析，值可虚构或越权。独立校验结构、查权威状态及证据。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
import json, math

def parse_triage(text):
    try:
        obj = json.loads(text)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid JSON") from exc
    if not isinstance(obj, dict) or set(obj) != {"intent", "confidence"}:
        raise ValueError("invalid schema")
    v = obj["confidence"]
    if obj["intent"] not in ("billing", "shipping", "other") or type(v) not in (int, float) or not 0 <= v <= 1:
        raise ValueError("invalid values")
    return obj
```

</details>

```bash
python scripts/check.py 04-llm-foundations
python scripts/check.py 04-llm-foundations --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

构造畸形 JSON、结构对值错、重复键及未完成流式参数。解析、Schema 合规、任务正确分报；修复循环有界，不执行半截 JSON 或由模型授权。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
