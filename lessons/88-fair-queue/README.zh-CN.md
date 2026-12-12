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
