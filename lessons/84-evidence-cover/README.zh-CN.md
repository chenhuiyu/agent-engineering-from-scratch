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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

证据覆盖预算内选文档支持必要原子事实。一文多事实，重叠降边际。单位成本增益贪心变成本非必最优；缺必要事实再检索或拒。

### 先预测，再看答案

**问题：** 预算4，X成本3覆盖5，Y/Z各2覆盖3互斥。比率贪心？最优？

<details><summary>完整参考解析</summary>

X比5/3>1.5，剩1覆盖5；Y+Z成本4覆盖6更优。覆盖验源 Span 非标题；必要事实可硬约束。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def cover(required,candidates,budget):
    if type(budget) is not int or budget<0 or any(type(cost) is not int or cost<=0 for cost,_ in candidates.values()):
        raise ValueError("invalid budget")
    left=set(required);remaining=dict(candidates);out=[]
    while left:
        feasible=[d for d,(c,f) in remaining.items() if c<=budget and left&f]
        if not feasible:break
        best=min(feasible,key=lambda d:(-len(left&remaining[d][1])/remaining[d][0],d))
        cost,facts=remaining.pop(best);budget-=cost;left-=facts;out.append(best)
    return out,left
```

</details>

```bash
python scripts/check.py 84-evidence-cover
python scripts/check.py 84-evidence-cover --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

小标事实集枚举子集，比最大增益、单位增益、Oracle。加重叠多跳、必要依赖越权文；报覆盖/成本差、无支持、拒答。可用时真序列化 token。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
