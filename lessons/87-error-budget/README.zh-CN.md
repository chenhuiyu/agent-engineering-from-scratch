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
