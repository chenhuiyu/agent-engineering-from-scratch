# 预算约束证据覆盖

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../37-grounding/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

多跳答案常需互补证据事实集合。贪心 Set Cover 启发式选单位成本未覆盖事实增益最大项。这是预算最大覆盖变体的启发式，不保证任意成本全局最优。用显式必要事实 ID 验证覆盖，而非流畅引用。

![Budgeted evidence coverage](../../docs/diagrams/mermaid/84-evidence-cover-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Required fact IDs"] -->
    B["Marginal coverage/cost"] -->
    C["Budget check"] -->
    D["Missing evidence"]
```
</details>

## 2. 手算或故障案例

预算 3；A 覆盖 {x,y} 成本 2，B 覆盖 {z} 成本 1，C 覆盖 {x} 成本 2，A+B 全覆盖。

## 3. 动手实验

cover(required,candidates,budget) 候选映射 ID→(成本,事实集)，返回选中 ID 和未覆盖事实。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 84-evidence-cover --exercise
python scripts/check.py 84-evidence-cover
```

## 4. 消融与研究作业

小实例比较贪心与穷举最优覆盖，报告未覆盖约束及成本差距。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://en.wikipedia.org/wiki/Maximum_coverage_problem
