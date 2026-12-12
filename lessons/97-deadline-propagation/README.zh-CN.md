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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

端到端 deadline 限总耗时非每次独立。子 timeout=min(本地限,剩余减清理预留)。单调时间戳跨进程不可比，传剩余/协议期限计传输。取消非远端效果停止证明。

### 先预测，再看答案

**问题：** 根2s，检索1.4s、清理预留.1s、子本地限1s，timeout？

<details><summary>完整参考解析</summary>

剩 .5s，用.5。重试共享，重置1s 违根；无余先停。写已发后取消需对账。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def remaining(deadline,now,local_limit):
    import math
    if not all(math.isfinite(x) for x in (deadline,now,local_limit)) or local_limit<0:raise ValueError("invalid time")
    return max(0.,min(local_limit,deadline-now))
```

</details>

```bash
python scripts/check.py 97-deadline-propagation
python scripts/check.py 97-deadline-propagation --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

假时钟串并嵌套比本地与共享，报迟启动总耗时过早超时；注入迟返取消清理，分类未知效果。按期望分子预算并预留终态工作。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
