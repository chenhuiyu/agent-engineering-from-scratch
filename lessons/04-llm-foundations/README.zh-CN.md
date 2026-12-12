# LLM 基础与结构化输出

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/chenhuiyu/agent-engineering-from-scratch/blob/main/lessons/04-llm-foundations/notebook.ipynb)

[English](README.md) · [课程主页](../../README.zh-CN.md)

## 1. 原理与基础知识

自回归模型按 p(x_t|x_<t) 生成 token。温度 T 改变 softmax 分布而非事实正确率。上下文包括指令、历史、工具定义及输出。Schema 只能保证结构，不能保证语义正确或授权合法。

图：模型只提出结构化输出，解析、校验与授权是应用自己负责的独立步骤。

![LLM 基础与结构化输出 — 图表](../../docs/diagrams/mermaid/04-llm-foundations.svg)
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

![上下文预算里都算什么 — 图表](../../docs/diagrams/mermaid/04-llm-foundations-2.svg)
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

![先校验分诊输出，再单独授权 — 图表](../../docs/diagrams/mermaid/04-llm-foundations-3.svg)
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
