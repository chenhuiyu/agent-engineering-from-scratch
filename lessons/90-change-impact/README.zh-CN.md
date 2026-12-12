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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

A 依 B，改 B 可影响 A。反邻接 BFS/DFS 收传递依赖者；SCC 成环组。静态影响仅模型边完整时保守；测试选择信号非行为安全证明。

### 先预测，再看答案

**问题：** A→B、B→C、C→B、D独立，改 C，影响集？

<details><summary>完整参考解析</summary>

{A,B,C}，B/C SCC，D按模型不影响。仅注释改仍选保守过近似；缺动态边可漏。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def impact(dependencies,changed):
    from collections import defaultdict,deque
    reverse=defaultdict(set)
    for module,imports in dependencies.items():
        for target in imports:reverse[target].add(module)
    seen=set(changed);todo=deque(seen)
    while todo:
        for parent in reverse[todo.popleft()]:
            if parent not in seen:seen.add(parent);todo.append(parent)
    return seen
```

</details>

```bash
python scripts/check.py 90-change-impact
python scripts/check.py 90-change-impact --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

实现反可达/SCC，测环、多改、缺模块。种子回归比直接/传递/覆盖辅助，报漏错额外测试；发布保全回归，记未知依赖。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
