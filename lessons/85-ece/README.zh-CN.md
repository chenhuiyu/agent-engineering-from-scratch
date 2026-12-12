# ECE 与可靠性分箱

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../45-calibration-abstention/README.zh-CN.md)

**L5 · 90–180 分钟 · Python 3.11+ 标准库**

## 1. 原理与数学或工程契约

等宽 ECE 将置信度 p 分箱，计算 Σ(n_b/N)|平均 p_b−准确率_b|。分箱估计依赖箱数及样本量，自适应箱可产生不同 ECE。p=1 属最后一箱。ECE 与 Brier 等 Proper Scoring Rule 互补，非替代。

![Expected calibration error and reliability bins](../../docs/diagrams/mermaid/85-ece-1.svg)

<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["Confidence values"] -->
    B["Fixed bins"] -->
    C["Confidence vs accuracy"] -->
    D["Weighted gaps"]
```
</details>

## 2. 手算或故障案例

(.9,true)、(.1,false)，2 箱：绝对差均 .1，ECE .1。

## 3. 动手实验

ece 返回 ECE 标量和非空箱摘要（数量、置信度、准确率）。

阅读[测试](test_lab.py)，独立实现[练习](exercise.py)，再对照[参考实现](solution.py)。

```bash
python scripts/check.py 85-ece --exercise
python scripts/check.py 85-ece
```

## 4. 消融与研究作业

多箱数及分组绘制可靠性图，结合 bootstrap 不确定性比较 ECE 与 Brier。

比较前固定数据/负载、种子、版本、评价协议与预算。记录全部失败与不确定性，不将离线模拟器冒充生产或真实模型结果。

## 5. 验收

通过测试，推导核心公式或不变量，补一个原创边界反例，说明时间/空间复杂度及生产局限。

## 6. 延伸阅读

- https://arxiv.org/abs/1706.04599
