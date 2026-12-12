# A* 图搜索与可采纳启发式

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../53-beam-search/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

A* 按 f=g+h 排序，g 为路径成本，h 估计剩余成本。非负边及满足 h(goal)=0 的可采纳启发式下，允许重开改进状态的图搜索返回最优路径。高估 h 可能牺牲最优性，堆中的陈旧条目需跳过。

![A* graph search and admissible heuristics](../../docs/diagrams/mermaid/77-a-star-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Open heap"] -->
    B["Best g score"] -->
    C["Expand/reopen"] -->
    D["Goal path"]
```
</details>

## 2. 手算或故障案例

S→A 成本 4，S→B 为 1，B→A 为 1，A→G 为 1，最优 S,B,A,G 成本 3。

## 3. 动手实验

astar 返回 (成本,路径) 或 None；图包含非负带权边，启发式映射默认零。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 77-a-star --exercise
python scripts/check.py 77-a-star
```

## 4. 消融与研究作业

比较零启发式（Dijkstra）、可采纳与高估启发式，统计扩展节点数及最优差距。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://en.wikipedia.org/wiki/A*_search_algorithm
