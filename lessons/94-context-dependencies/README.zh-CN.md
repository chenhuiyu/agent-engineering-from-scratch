# 依赖感知的上下文打包

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../08-context-engineering/README.zh-CN.md)

**L3 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

上下文片段可能依赖定义或证据。选择高价值片段却遗漏依赖会产生悬空引用。候选视为传递前置闭包，仅计算新加入 token 成本。单位边际成本价值贪心是启发式非精确背包；依赖需事先授权。

![Dependency-aware context packing](../../docs/diagrams/mermaid/94-context-dependencies-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Candidate snippets"] -->
    B["Transitive closure"] -->
    C["Marginal token cost"] -->
    D["Closed context"]
```
</details>

## 2. 手算或故障案例

A 成本 4 依赖 B 成本 3，预算 6 无法含 A；B 可独立放入。

## 3. 动手实验

pack 输入 ID→(成本,效用) 与依赖；在整数预算按正边际效用/成本贪心选依赖闭合集合，拒绝未知依赖。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 94-context-dependencies --exercise
python scripts/check.py 94-context-dependencies
```

## 4. 消融与研究作业

比较仅相关性打包与依赖闭包打包，在等 token 预算测缺定义率与成功率。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://docs.python.org/3/library/graphlib.html

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

某上下文依他项才有用：函数需定义、Claim 需源。可行集对前置边闭合，共享前置只计一次，边际成本依已选；闭包每点授权。

### 先预测，再看答案

**问题：** A/B各4值8，均需 C成本3值0，单 A 与 A+B 成本？预算8/11？

<details><summary>完整参考解析</summary>

单闭包7、双11非14；8一项、11双。C越权两无效。独立比率贪心忽共享；小 oracle 穷闭子集。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def pack(items,deps,budget):
    import math
    if type(budget) is not int or budget<0 or set(deps)-set(items) or any(p not in items for ps in deps.values() for p in ps) or any(type(c) is not int or c<=0 or not math.isfinite(v) or v<0 for c,v in items.values()):
        raise ValueError("invalid items")
    def closure(x):
        seen={x};stack=[x]
        while stack:
            for p in deps.get(stack.pop(),()):
                if p not in seen:seen.add(p);stack.append(p)
        return seen
    selected=set()
    while True:
        choices=[]
        for x in set(items)-selected:
            added=closure(x)-selected;c=sum(items[i][0] for i in added);v=sum(items[i][1] for i in added)
            if c<=budget and v>0:choices.append((-v/c,x,c,added))
        if not choices:break
        _,_,cost,added=min(choices,key=lambda x:(x[0],x[1]));selected|=added;budget-=cost
    return selected
```

</details>

```bash
python scripts/check.py 94-context-dependencies
python scripts/check.py 94-context-dependencies --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

visited 传递闭包/拒缺前置，比边际闭包增益比与小穷举。含环必选共享越权；报效用差及缺定义证据。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
