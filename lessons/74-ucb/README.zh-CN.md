# UCB 上置信界探索

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../52-reinforce-bandit/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

UCB1 对 [0,1] 有界奖励最大化经验均值加 sqrt(2 log(t)/n_i)。未访问动作先探索；奖励项随自身样本数减小，促进不确定动作探索。它不是非平稳或相关奖励的通用置信区间。

![Upper confidence bound for exploration](../../docs/diagrams/mermaid/74-ucb-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Reward histories"] -->
    B["Unvisited check"] -->
    C["Exploration bonus"] -->
    D["Choose arm"]
```
</details>

## 2. 手算或故障案例

观察 [[1],[]] 时选动作 1；全部访问后比较均值加 bonus。

## 3. 动手实验

choose(history) 返回动作索引，平局取最小索引，校验有界有限奖励。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 74-ucb --exercise
python scripts/check.py 74-ucb
```

## 4. 消融与研究作业

模拟平稳及漂移 Bandit，与 ε-greedy 比较累计 Regret，而非仅最终奖励。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf
