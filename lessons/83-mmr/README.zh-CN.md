# MMR 最大边际相关性与上下文多样性

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../23-hybrid/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

MMR 贪心选 λrel(d)−(1−λ)max_{s∈S}sim(d,s)，在有限上下文预算权衡相关性与冗余。相似度与相关性应尺度可比，贪心 MMR 不保证全局最优。首个选择冗余为零。

![Maximal marginal relevance for context diversity](../../docs/diagrams/mermaid/83-mmr-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Relevance scores"] -->
    B["Selected context"] -->
    C["Redundancy penalty"] -->
    D["Greedy next document"]
```
</details>

## 2. 手算或故障案例

A 相关性 1、B .9、C .7；sim(A,B)=1、sim(A,C)=0、λ=.5，A 后选 C。

## 3. 动手实验

mmr 使用 frozenset ID 对相似度映射，缺失默认 0；返回不重复 ID。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 83-mmr --exercise
python scripts/check.py 83-mmr
```

## 4. 消融与研究作业

扫描 λ 测检索召回与重复内容比例；不使用最终测试 qrels 调参。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://aclanthology.org/W98-0205/
