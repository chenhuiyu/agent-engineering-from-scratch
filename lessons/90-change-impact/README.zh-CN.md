# 反向依赖变更影响分析

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../89-import-graph/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

模块 A 导入 B 时，B 变更可能影响 A 及传递导入者。构建反向边并 BFS/DFS，复杂度 O(V+E)。Import 环是合法图结构，不能无限循环。结果是保守候选影响集合，并非行为改变证明。

![Reverse dependency change-impact analysis](../../docs/diagrams/mermaid/90-change-impact-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Import graph"] -->
    B["Reverse edges"] -->
    C["Reachability traversal"] -->
    D["Affected modules"]
```
</details>

## 2. 手算或故障案例

A→B、B→C、D 独立；C 变更影响 {A,B,C}。

## 3. 动手实验

impact 输入模块到导入集合映射及变更模块，返回传递影响集合（含变更）。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 90-change-impact --exercise
python scripts/check.py 90-change-impact
```

## 4. 消融与研究作业

结合静态图及测试覆盖选回归子集，测动态导入导致的漏检。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/collections.html#collections.deque
