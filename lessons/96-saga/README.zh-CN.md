# 部分工作流的 Saga 补偿

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../28-outbox/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

Saga 将本地事务串联并定义补偿动作。后续步骤失败时逆序补偿已完成步骤。补偿是新业务动作而非任意外部副作用回滚，且自身可能失败。记录补偿错误供对账，不能声称跨服务原子执行。

![Saga compensation for partial workflows](../../docs/diagrams/mermaid/96-saga-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Execute local steps"] -->
    B["Detect failure"] -->
    C["Reverse compensations"] -->
    D["Reconcile failures"]
```
</details>

## 2. 手算或故障案例

预留库存、预留付款、配送失败：先补偿付款再补偿库存。

## 3. 动手实验

saga 的每步为 (名称,执行,补偿) 的可信本地函数；返回状态轨迹，某补偿失败仍尝试其余已完成补偿。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 96-saga --exercise
python scripts/check.py 96-saga
```

## 4. 消融与研究作业

持久化 Saga 事件，注入外部操作与补偿前后故障，设计幂等补偿及对账。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://dl.acm.org/doi/10.1145/38713.38742
