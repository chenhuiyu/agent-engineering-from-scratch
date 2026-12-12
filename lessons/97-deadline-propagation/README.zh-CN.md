# 端到端 Deadline 传播

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../20-retry/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

单 RPC timeout 不等于端到端 Deadline，重试可倍增等待。传一个绝对单调 Deadline 到调用树，以本地上限约束每个子调用。剩余非正不得启动。时钟需同一单调域；分布式服务需要相对预算及传输语义。

![End-to-end deadline propagation](../../docs/diagrams/mermaid/97-deadline-propagation-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Root deadline"] -->
    B["Read monotonic now"] -->
    C["Cap local timeout"] -->
    D["Stop exhausted calls"]
```
</details>

## 2. 手算或故障案例

deadline=10、now=8、本地上限 5，得 2 秒；now=10 得 0。

## 3. 动手实验

remaining 返回上限约束的非负 timeout，拒绝非有限或负本地上限。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 97-deadline-propagation --exercise
python scripts/check.py 97-deadline-propagation
```

## 4. 消融与研究作业

结合重试与假单调时钟，证明在调用遵守 timeout 时总调度不越过根 Deadline。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://grpc.io/docs/guides/deadlines/
