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

<!-- editorial-v1:start -->
## 补充教材：概念、手算与解题

### 为什么需要这个机制？

ECE 分置信箱，按权绝对均置信与准确差。分箱改变估计，粗箱相反误差抵消；有限样绝对差校准也可正。Brier/NLL 补 Proper Score。

### 先预测，再看答案

**问题：** p=[.4,.4,.6,.6]、y=[1,1,0,0]，一箱与按.5两箱 ECE？

<details><summary>完整参考解析</summary>

一箱均.5、准.5→0；两箱差各.6、ECE=.6。粗箱掩系统高低估，ECE 依样本和分箱。

</details>

### 原始编程练习的完整参考实现

先独立完成 [exercise.py](exercise.py)，再读以下代码。用 [test_lab.py](test_lab.py) 中的正常和失败输入追踪执行路径：每个分支保护什么契约？哪些假设在真实系统中不成立？

<details><summary>展开参考实现（来自 solution.py）</summary>

```python
def ece(rows,bins):
    import math
    rows=list(rows)
    if type(bins) is not int or bins<1 or not rows:raise ValueError("invalid input")
    groups=[[] for _ in range(bins)]
    for p,y in rows:
        if type(y) is not bool or not math.isfinite(p) or not 0<=p<=1:raise ValueError("invalid sample")
        groups[min(int(p*bins),bins-1)].append((p,y))
    summary=[(len(g),sum(p for p,_ in g)/len(g),sum(y for _,y in g)/len(g)) for g in groups if g]
    return sum(n*abs(p-a) for n,p,a in summary)/len(rows),summary
```

</details>

```bash
python scripts/check.py 85-ece
python scripts/check.py 85-ece --exercise
```

### 进阶作业：从反例到验证

**问题：** 如何将这个机制扩展到更复杂的任务，并判断它是否真的有效？

<details><summary>参考设计、实验方案及验收</summary>

模拟校准 Bernoulli 和偏置信，比等宽等频5/10/20箱、可靠性图/Bootstrap/Brier/NLL。Dev 再校准，任务分层；空箱端点处理。

扩展题为开放研究题，上述是参考解题方案而非声称全部扩展代码已实现。提交新增测试、实际结果、反例和局限，区分机制验证与生产性能。

</details>
<!-- editorial-v1:end -->
