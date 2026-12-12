# 新鲜度、相关性与重要性记忆排序

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../81-memory-ttl/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

简单记忆排序结合归一化相关性、重要性和指数时间衰减 exp(−ln2·age/half_life)，半衰期是新鲜度降至 .5 的年龄。权重体现策略而非通用相关性。授权与过期必须先过滤候选，本实验假设已通过。

![Recency, relevance and importance scoring](../../docs/diagrams/mermaid/82-memory-ranking-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Authorized candidates"] -->
    B["Time decay"] -->
    C["Weighted signals"] -->
    D["Rank memories"]
```
</details>

## 2. 手算或故障案例

相关性与重要性相同，年龄 0 在新鲜度权重大于零时胜过年龄等于半衰期的记忆。

## 3. 动手实验

rank：行=(ID,相关性,重要性,年龄)，按加权分降序及 ID 平局排序。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 82-memory-ranking --exercise
python scripts/check.py 82-memory-ranking
```

## 4. 消融与研究作业

在标注更正及偏好查询中逐项消融新鲜度、相关性和重要性，单独评价陈旧事实。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/2304.03442
