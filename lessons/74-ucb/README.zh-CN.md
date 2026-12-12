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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Bandit 平衡利用已知高奖与探索不确定动作。UCB 均值加探索项 ~sqrt(log总拉/臂拉)；未访问显式初始化。保证依有界平稳独立奖及变体。

### 先预测，再看答案

**问题：** 总100，A均.8,n90；B均.6,n10，bonus sqrt(2ln100/n)。谁大？

<details><summary>完整参考解析</summary>

A≈1.120、B≈1.560，选 B 尽管均低。Bonus 奖不确定，观察后重算；非平稳需窗口/衰减。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def choose(history):
    import math
    if not history or any(not math.isfinite(r) or not 0<=r<=1 for arm in history for r in arm):
        raise ValueError("invalid rewards")
    for i,arm in enumerate(history):
        if not arm:return i
    t=sum(map(len,history))
    return max(range(len(history)),key=lambda i:(sum(history[i])/len(history[i])+math.sqrt(2*math.log(t)/len(history[i])),-i))
```

</details>

```bash
python scripts/check.py 74-ucb
python scripts/check.py 74-ucb --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟已知率 Bernoulli，等 pulls 多种子比随机/ε/UCB，报累 Regret、奖、臂数；测未访和变率。漂移负载不无条件套平稳保证。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
