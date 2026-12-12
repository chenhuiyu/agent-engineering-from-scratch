# Trace 采样与无偏指标估计

[English](README.md) · [课程首页](../../README.zh-CN.md) · [前置课](../15-observability/README.zh-CN.md)

**L4 · 90–150 分钟 · Python 标准库**

## 1. 原理与工程价值

Head Sampling 在 Trace 完成前决定是否保留；Tail Sampling 在观察结果后可重点保留错误和慢请求。过采样失败会让样本错误率产生偏差。已知非零纳入概率 p_i 时，Horvitz–Thompson 总量估计为 sum(y_i/p_i)，除以已知全量 N 可得到该采样设计下的无偏率估计。分母也用估计值的自归一化比率通常并非严格无偏。低纳入概率会放大方差，关键 SLO 应保留未采样聚合计数。本实验分析采样设计，并非 OpenTelemetry Collector。

图：对失败过采样会使原始比率有偏；按 1/p 加权再除以 N 可恢复无偏估计。

![头部与尾部采样，以及 Horvitz-Thompson 修正](../../docs/diagrams/mermaid/44-trace-sampling-1.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Head sampling: decide before trace ends"] --> B["Tail sampling: keep errors and slow traces"]
    B --> C["Oversampling failures biases raw rate"]
    C --> D["Horvitz-Thompson: sum(y_i / p_i)"]
    D --> E["Divide by known N"]
    E --> F["Unbiased rate under the design"]
    G["Rare p_i"] --> H["Variance inflates"]
    H --> I["Keep unsampled counters for SLOs"]
```
</details>

## 2. 具体案例

1000 个 Trace 中全部保留 20 个错误（p=1），抽取 98 个成功（p=.1）。原始样本错误率约 16.95%，加权估计为 20/1000=2%。随机抽样的单次估计可能超出 [0,1]，截断会改变偏差。

图：保留全部 20 个错误与 980 个成功中的 98 个，样本看起来错误率 16.95%；按设计加权的比率是 2%。

![工程案例：朴素的 16.95% 对比真实的 2%](../../docs/diagrams/mermaid/44-trace-sampling-2.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph LR
    A["1000 traces, 20 errors"] --> B["Keep all 20 errors, p=1"]
    A --> C["Sample 98 successes, p=0.1"]
    B --> D["Naive rate: 20/118 = 16.95 percent"]
    C --> D
    B --> E["HT estimate: 20/1000 = 2 percent"]
    C --> E
    E --> F["Weight by 1/p, divide by N"]
```
</details>

## 3. 动手实验

实现 estimate_error_rate(sample, population)，每项为 (是否错误: bool, 纳入概率)。验证总体规模和纳入概率，返回不截断的 Horvitz–Thompson 估计。

先阅读[测试](test_lab.py)，独立完成[练习代码](exercise.py)，再查看[参考实现](solution.py)。

```bash
python scripts/check.py 44-trace-sampling --exercise
python scripts/check.py 44-trace-sampling
```

## 4. 故障驱动进阶作业

使用固定随机种子比较均匀采样与结果依赖采样的偏差、方差。推导独立伯努利纳入时的方差估计，并解释相关或自适应采样为何改变假设。

图：截断会改变偏差，自归一化比值并不精确无偏，相关采样会破坏设计假设。

![什么会破坏估计器：截断、比值、相关性](../../docs/diagrams/mermaid/44-trace-sampling-3.svg)
<details>
<summary>Diagram source (Mermaid)</summary>

```
graph TD
    A["Variable sampling"] --> B["Realized estimate may fall outside 0-1"]
    B --> C["Clipping changes bias"]
    D["Self-normalized ratio"] --> E["Estimated denominator, not exactly unbiased"]
    F["Correlated or adaptive sampling"] --> G["HT assumptions break"]
    C --> H["Validate design, keep counters"]
    E --> H
    G --> H
```
</details>

## 5. 验收标准

提交通过的测试、至少一个原创反例、实验或故障轨迹，以及一份简短设计评审，说明假设、取舍和局限。区分代码已验证的性质与尚未具备的生产保证。

## 6. 一手参考资料

- https://opentelemetry.io/docs/concepts/sampling/

阅读官方资料并对比生产契约与教学实现，记录版本或访问日期。
