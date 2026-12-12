# 证据溯源与引用验证

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

引用应指向可访问来源并支持主张。仅检查存在性不能证明蕴含关系。存储证据 ID 与版本，分离授权和事实验证。本实验检查原文片段，对改写和多跳推理不充分。

图：每个主张都需要证据——有支撑的主张附上引用，无支撑的主张宁可弃答也不编造来源。

![证据溯源与引用验证 — 图表](../../docs/diagrams/mermaid/37-grounding.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Claim"] --> B["Find evidence"]
    B --> C["Evidence supports?"]
    C -->|"yes"| D["Answer with citation"]
    C -->|"no"| E["Abstain"]
    C -->|"unclear"| E
    B --> F["No evidence found"]
    F --> E
```
</details>

## 2. 工程案例

答案引用 A，但引文仅在 B 中存在，应拒绝而非猜测替代来源。

图：引用文档 A、引文却只存在于文档 B 的主张被拒绝，而不是靠猜测修补。

![工程案例：只存在于文档 B 的引文](../../docs/diagrams/mermaid/37-grounding-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
sequenceDiagram
    participant A as Agent
    participant V as verify(claims, evidence)
    A->>V: claim cites doc A, quote Q
    V->>V: Q in evidence[A]?
    Note over V: Q exists only in doc B
    V-->>A: false, reject
    Note over A: do not guess a replacement
    A->>V: claim cites doc B, quote Q
    V-->>A: true
```
</details>

## 3. 动手实验与契约

实现 verify(claims,evidence)，claims 为 (id,quote)，evidence 为已授权 ID 到文本；所有非空引用精确存在才返回 True，空 claims 失败。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 37-grounding --exercise
```

## 4. 进阶研究作业

构建蕴含 rubric，评估幻觉引用、版本冲突与拒答；分离检索和生成错误。

图：来源存在也不一定支撑主张；改写与多跳主张需要比精确引文检查更多的验证。

![存在不等于蕴含](../../docs/diagrams/mermaid/37-grounding-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Evidence exists"] --> B["Does it entail the claim?"]
    B -->|no| C["Unsupported: abstain"]
    B -->|yes| D["Answer with citation"]
    E["Exact quote match"] --> F["Useful but insufficient"]
    F --> G["Paraphrases and multi-hop claims need more"]
    G --> C
    H["Empty claims"] --> I["Fail"]
```
</details>

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://arxiv.org/abs/2005.11401

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Grounding 问事实是否有引用支持非貌似可信。答案拆原子事实，保源 Span/版本/范围。引用可真实却无关、陈旧或矛盾。检索分非蕴含。

### 先预测，再看答案

**问题：** 来源说退货30天，答案30天且免费配送。整答有依据吗？

<details><summary>完整参考解析</summary>

仅首事实支持，第二需证据或删/不确定。单引用不能包无关事实。支持事实/检查事实与必要事实完整度分报。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def verify(claims,evidence):
    return bool(claims) and all(i in evidence and isinstance(q,str) and bool(q.strip()) and q in evidence[i] for i,q in claims)
```

</details>

```bash
python scripts/check.py 37-grounding
python scripts/check.py 37-grounding --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

构造直接支持、缺证据、否定、冲突版本、猜对无支持。每 Claim 映授权 Span。比有引用与逐事实校验，人工校准测拒答/精确/覆盖。冲突按权威版本非仅新鲜。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
