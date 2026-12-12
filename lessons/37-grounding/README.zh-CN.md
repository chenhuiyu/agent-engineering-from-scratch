# 证据溯源与引用验证

[English](README.md) · [课程主页](../../README.zh-CN.md)

**L3 · 60–120 min**

## 1. 原理、数学与取舍

引用应指向可访问来源并支持主张。仅检查存在性不能证明蕴含关系。存储证据 ID 与版本，分离授权和事实验证。本实验检查原文片段，对改写和多跳推理不充分。

图：每个主张都需要证据——有支撑的主张附上引用，无支撑的主张宁可弃答也不编造来源。

```mermaid
graph TD
    A["Claim"] --> B["Find evidence"]
    B --> C["Evidence supports?"]
    C -->|"yes"| D["Answer with citation"]
    C -->|"no"| E["Abstain"]
    C -->|"unclear"| E
    B --> F["No evidence found"]
    F --> E
```

## 2. 工程案例

答案引用 A，但引文仅在 B 中存在，应拒绝而非猜测替代来源。

## 3. 动手实验与契约

实现 verify(claims,evidence)，claims 为 (id,quote)，evidence 为已授权 ID 到文本；所有非空引用精确存在才返回 True，空 claims 失败。

先写正常、边界、失败测试，再实现练习；通过后比较参考答案。 [exercise.py](exercise.py) · [test_lab.py](test_lab.py) · [solution.py](solution.py)

```bash
python scripts/check.py 37-grounding --exercise
```

## 4. 进阶研究作业

构建蕴含 rubric，评估幻觉引用、版本冲突与拒答；分离检索和生成错误。

## 5. 验收与阅读

交付：测试通过、一个新增反例、一份设计决策记录（假设、复杂度、失败模式、生产缺口及验证指标）。阅读一手资料并记录版本。

- https://arxiv.org/abs/2005.11401
