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
