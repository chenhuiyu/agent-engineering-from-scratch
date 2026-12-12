# 变成本工具的亏损轮询调度

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../38-backpressure/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

按请求轮询在任务成本不等时可能不公平。DRR 每轮为租户增加 quantum 信用，按 FIFO 执行信用足够的任务，队列清空后重置信用。成本表示估计工作单位非实际耗时。本有限负载模拟不实现到达或并发资源隔离。

![Deficit round-robin for variable-cost tools](../../docs/diagrams/mermaid/88-fair-queue-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Per-tenant FIFO"] -->
    B["Add quantum"] -->
    C["Spend deficit"] -->
    D["Next tenant"]
```
</details>

## 2. 手算或故障案例

A 任务成本 3、B 三个成本 1 的任务，quantum=1：A 累积信用期间 B 执行小任务。

## 3. 动手实验

schedule 输入租户→正整数任务成本，返回 (租户,成本) 执行顺序；租户按确定顺序。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 88-fair-queue --exercise
python scripts/check.py 88-fair-queue
```

## 4. 消融与研究作业

模拟偏斜租户负载，比较 FIFO、轮询和 DRR 的工作份额、尾延迟及饥饿。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://dl.acm.org/doi/10.1145/217382.217453

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

DRR 每租户配工作信用，FIFO 成本适合才服务，积压余信用保留，空队重置。工作单位公平异于请求数，变长明显；估成本准确影响实际公平。

### 先预测，再看答案

**问题：** A任务成本10、B1、每轮 Q2，A 首服务需几轮？请求 RR 怎样？

<details><summary>完整参考解析</summary>

A积5轮；B积压每轮至2。请求 RR 各一，A 每轮工作十倍。DRR 假设下近长期等工作非等等待。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def schedule(queues,quantum):
    from collections import deque
    if type(quantum) is not int or quantum<1 or any(type(c) is not int or c<1 for q in queues.values() for c in q):raise ValueError("invalid jobs")
    q={k:deque(v) for k,v in queues.items()};credit=dict.fromkeys(q,0);out=[]
    active=sorted(k for k,v in q.items() if v)
    while active:
        # Jump idle rounds when no head can fit after one quantum.
        jump=max(1,min((q[k][0]-credit[k]+quantum-1)//quantum for k in active))
        for k in active:
            credit[k]+=jump*quantum
            while q[k] and q[k][0]<=credit[k]:
                c=q[k].popleft();credit[k]-=c;out.append((k,c))
        active=[k for k in active if q[k]]
    return out
```

</details>

```bash
python scripts/check.py 88-fair-queue
python scripts/check.py 88-fair-queue --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

持续租户混尺寸到达，按实际工作比 FIFO/请求 RR/DRR/加权。报份额 Jain 尾等待饥饿；加估误差 deadline；闲租户不无限积信用。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
