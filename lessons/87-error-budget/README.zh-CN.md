# SLO 错误预算与燃烧率

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../15-observability/README.zh-CN.md)

**L4 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

请求型 SLO s 允许失败比例 1−s。Burn Rate=观察错误率/允许错误率。固定窗口剩余错误预算基于实际请求数；短窗燃烧率是告警信号而非未来流量预测。空观察的燃烧率未定义。

![SLO error budgets and burn rates](../../docs/diagrams/mermaid/87-error-budget-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["SLO target"] -->
    B["Allowed failure ratio"] -->
    C["Observed failures"] -->
    D["Budget and burn"]
```
</details>

## 2. 手算或故障案例

SLO .99、1000 请求、20 失败，预算 10、剩余 -10、燃烧率 2。

## 3. 动手实验

budget 返回允许、剩余、燃烧率（总数零时 None），校验计数和 0<slo<1。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 87-error-budget --exercise
python scripts/check.py 87-error-budget
```

## 4. 消融与研究作业

在流量轨迹设计多窗口告警，比较不同请求量下事件发现与误报。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://sre.google/workbook/alerting-on-slos/

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

SLO 指可接受质量；请求型错误预算=(1−SLO)×合格请求。Burn=观测错误比例/允许比例。时间窗取舍检测速度与噪声；质量/延迟/可用有各 SLI。

### 先预测，再看答案

**问题：** SLO .999、10000请求100败，预算及 Burn？

<details><summary>完整参考解析</summary>

允许10、实100、剩−90，Burn10倍。请求型非变流量下耗尽时间必十倍；低计数窗噪。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def budget(total,failures,slo):
    if type(total) is not int or type(failures) is not int or not 0<=failures<=total or not 0<slo<1:
        raise ValueError("invalid SLO observation")
    allowed=(1-slo)*total
    return allowed,allowed-failures,failures/allowed if total else None
```

</details>

```bash
python scripts/check.py 87-error-budget
python scripts/check.py 87-error-budget --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

重放短尖峰持续退化零流量，比单多窗，报检测延迟误报消耗。定义分母含拒/取消口径、独立正确 SLI，冻结灰度回滚阈。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
