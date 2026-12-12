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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

Saga 协调多本地事务，后步失败用补偿业务动作。补偿未必精确撤销且可失败；确认丢先对账再决定。持久 Saga 事件和稳定 ID。

### 先预测，再看答案

**问题：** 预留座、资金、出票超时，应立即释放资金座位？

<details><summary>完整参考解析</summary>

出票未知前不应。实际出票成功释放可不一致；按 ID 查权威回执，再完成或逆依赖补偿。未知/补偿失败暴露对账。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def saga(steps):
    done=[];trace=[]
    for name,execute,compensate in steps:
        try:execute()
        except Exception as e:
            trace.append((name,"failed",type(e).__name__))
            bad=False
            for n,undo in reversed(done):
                try:undo();trace.append((n,"compensated"))
                except Exception as ce:bad=True;trace.append((n,"compensation_failed",type(ce).__name__))
            return {"status":"reconcile" if bad else "compensated","trace":trace}
        done.append((name,compensate));trace.append((name,"completed"))
    return {"status":"finished","trace":trace}
```

</details>

```bash
python scripts/check.py 96-saga
python scripts/check.py 96-saga --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

假预订服务+持久事件，效果/补偿前后崩溃含不可逆审批。比朴素逆补与对账 Saga，验业务不变量，报重复补偿未知恢复时。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
