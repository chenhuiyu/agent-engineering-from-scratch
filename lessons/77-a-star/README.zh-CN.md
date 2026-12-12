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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

A* 按 f=g+h 搜图：已知路成本+估剩。非负边，可采纳 h 不高估；不一致 h 可能需改进重开。一致支持简闭集；忽略陈旧堆项。

### 先预测，再看答案

**问题：** S→A4、S→B1、B→A1、A→G1，最优？h(B)=100、h(A)=0？

<details><summary>完整参考解析</summary>

S-B-A-G 成本3；高估可先弹经 A 的 G 成本5，失最优。h0 为 Dijkstra。弹 Goal 最优依假设及需时重开。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def astar(graph,start,goal,heuristic):
    import heapq,itertools,math
    if any(w<0 or not math.isfinite(w) for edges in graph.values() for _,w in edges):raise ValueError("invalid edge")
    if heuristic.get(goal,0)!=0 or any(not math.isfinite(h) for h in heuristic.values()):raise ValueError("invalid heuristic")
    seq=itertools.count();best={start:0};heap=[(heuristic.get(start,0),next(seq),0,(start,))]
    while heap:
        _,_,g,path=heapq.heappop(heap);u=path[-1]
        if g!=best[u]:continue
        if u==goal:return g,path
        for v,w in graph.get(u,()):
            n=g+w
            if n<best.get(v,math.inf):
                best[v]=n;heapq.heappush(heap,(n+heuristic.get(v,0),next(seq),n,path+(v,)))
    return None
```

</details>

```bash
python scripts/check.py 77-a-star
python scripts/check.py 77-a-star --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

带权格 Dijkstra oracle，比零、可采 Manhattan、高估。报扩展堆峰最优差；测不可达陈旧项改进重开。此实现拒负边。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
